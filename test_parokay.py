import json
import sys
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from parokay import main


def run_main(*args):
    """Invoke main() with the given CLI arguments."""
    sys.argv = ["parokay", *args]
    main()


# --- Normal cases ---

def test_array_of_objects(tmp_path):
    """An array of objects produces a Parquet file with matching rows."""
    input_file = tmp_path / "data.json"
    input_file.write_text(json.dumps([{"a": 1, "b": "x"}, {"a": 2, "b": "y"}]))

    run_main(str(input_file))

    output_file = input_file.with_suffix(".parquet")
    assert output_file.exists()
    table = pq.read_table(output_file)
    assert table.num_rows == 2
    assert table.column_names == ["a", "b"]
    assert table["a"].to_pylist() == [1, 2]
    assert table["b"].to_pylist() == ["x", "y"]


def test_single_object(tmp_path):
    """A single JSON object is treated as a one-row table."""
    input_file = tmp_path / "single.json"
    input_file.write_text(json.dumps({"name": "alice", "score": 99}))

    run_main(str(input_file))

    table = pq.read_table(input_file.with_suffix(".parquet"))
    assert table.num_rows == 1
    assert table["name"].to_pylist() == ["alice"]


def test_explicit_output_path(tmp_path):
    """The -o flag writes to the specified output path."""
    input_file = tmp_path / "data.json"
    input_file.write_text(json.dumps([{"x": 1}]))
    output_file = tmp_path / "custom.parquet"

    run_main(str(input_file), "-o", str(output_file))

    assert output_file.exists()
    assert not (input_file.with_suffix(".parquet")).exists()


def test_default_output_replaces_extension(tmp_path):
    """Default output path replaces the input extension with .parquet."""
    input_file = tmp_path / "report.json"
    input_file.write_text(json.dumps([{"v": 42}]))

    run_main(str(input_file))

    assert (tmp_path / "report.parquet").exists()


def test_mixed_value_types(tmp_path):
    """Records with int, float, string, bool, and null values round-trip correctly."""
    records = [{"i": 1, "f": 1.5, "s": "hi", "b": True, "n": None}]
    input_file = tmp_path / "types.json"
    input_file.write_text(json.dumps(records))

    run_main(str(input_file))

    table = pq.read_table(input_file.with_suffix(".parquet"))
    row = {col: table[col][0].as_py() for col in table.column_names}
    assert row["i"] == 1
    assert row["f"] == 1.5
    assert row["s"] == "hi"
    assert row["b"] is True
    assert row["n"] is None


def test_output_message(tmp_path, capsys):
    """A success message is printed to stdout."""
    input_file = tmp_path / "data.json"
    input_file.write_text(json.dumps([{"k": "v"}]))

    run_main(str(input_file))

    assert "Written to" in capsys.readouterr().out


# --- Error cases ---

def test_missing_input_file(tmp_path):
    """A missing input file exits with status 1 and prints to stderr."""
    with pytest.raises(SystemExit) as exc:
        run_main(str(tmp_path / "nonexistent.json"))
    assert exc.value.code == 1


def test_missing_input_file_stderr(tmp_path, capsys):
    """The error message for a missing file goes to stderr."""
    with pytest.raises(SystemExit):
        run_main(str(tmp_path / "nonexistent.json"))
    assert "not found" in capsys.readouterr().err


def test_invalid_json(tmp_path):
    """A file containing invalid JSON exits with an error."""
    input_file = tmp_path / "bad.json"
    input_file.write_text("this is not json")

    with pytest.raises((SystemExit, Exception)):
        run_main(str(input_file))


def test_json_not_object_or_array(tmp_path):
    """A JSON scalar (e.g. a bare string) exits with status 1."""
    input_file = tmp_path / "scalar.json"
    input_file.write_text(json.dumps("just a string"))

    with pytest.raises(SystemExit) as exc:
        run_main(str(input_file))
    assert exc.value.code == 1


def test_json_not_object_or_array_stderr(tmp_path, capsys):
    """The error message for an invalid JSON shape goes to stderr."""
    input_file = tmp_path / "scalar.json"
    input_file.write_text(json.dumps(42))

    with pytest.raises(SystemExit):
        run_main(str(input_file))
    assert "JSON must be" in capsys.readouterr().err


# --- Edge cases ---

def test_empty_array(tmp_path):
    """An empty JSON array produces a valid (zero-row) Parquet file."""
    input_file = tmp_path / "empty.json"
    input_file.write_text("[]")

    run_main(str(input_file))

    table = pq.read_table(input_file.with_suffix(".parquet"))
    assert table.num_rows == 0


def test_single_element_array(tmp_path):
    """A one-element array produces a one-row Parquet file."""
    input_file = tmp_path / "one.json"
    input_file.write_text(json.dumps([{"only": "row"}]))

    run_main(str(input_file))

    table = pq.read_table(input_file.with_suffix(".parquet"))
    assert table.num_rows == 1


def test_input_without_json_extension(tmp_path):
    """Files without a .json extension are handled; output defaults to .parquet."""
    input_file = tmp_path / "data.txt"
    input_file.write_text(json.dumps([{"a": 1}]))

    run_main(str(input_file))

    assert (tmp_path / "data.parquet").exists()


def test_unicode_values(tmp_path):
    """Unicode strings in values are preserved correctly."""
    input_file = tmp_path / "unicode.json"
    input_file.write_text(json.dumps([{"greeting": "こんにちは"}, {"greeting": "мир"}]))

    run_main(str(input_file))

    table = pq.read_table(input_file.with_suffix(".parquet"))
    assert table["greeting"].to_pylist() == ["こんにちは", "мир"]


def test_large_number_of_rows(tmp_path):
    """A file with many rows is converted without error."""
    records = [{"id": i, "val": i * 2} for i in range(10_000)]
    input_file = tmp_path / "large.json"
    input_file.write_text(json.dumps(records))

    run_main(str(input_file))

    table = pq.read_table(input_file.with_suffix(".parquet"))
    assert table.num_rows == 10_000
