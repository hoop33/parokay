import argparse
import json
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def main():
    """Convert a JSON file to Parquet format.

    Reads a JSON file containing a single object or array of objects,
    converts it to an Arrow table, and writes it as a Parquet file.
    """
    parser = argparse.ArgumentParser(description="Convert a JSONL file to Parquet format")
    parser.add_argument("input", help="Path to the input JSON file")
    parser.add_argument(
        "-o", "--output", help="Path to the output Parquet file (default: <input>.parquet)"
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output) if args.output else input_path.with_suffix(".parquet")

    with open(input_path) as f:
        data = json.load(f)

    if isinstance(data, dict):
        data = [data]
    elif not isinstance(data, list):
        print("Error: JSON must be an object or array of objects", file=sys.stderr)
        sys.exit(1)

    table = pa.Table.from_pylist(data)
    pq.write_table(table, output_path)
    print(f"Written to {output_path}")


if __name__ == "__main__":
    main()
