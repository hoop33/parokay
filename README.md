# parokay

An OK solution to convert a JSON file to Parquet format.

## Getting Started

These instructions will get parokay installed and running on your local machine.

### Prerequisites

* Python 3.12+
* [uv](https://docs.astral.sh/uv/) (recommended) or pip

### Installation

```
$ git clone https://github.com/rwarner/parokay
$ cd parokay
$ uv sync
```

## Usage

```
$ uv run parokay data.json
$ uv run parokay data.json -o output.parquet
```

The input JSON file must contain either a single object or an array of objects. The output Parquet file defaults to the same path as the input with a `.parquet` extension.

```
$ parokay records.json              # writes records.parquet
$ parokay records.json -o out.parquet  # writes out.parquet
```

## Testing

Install dev dependencies and run the test suite:

```
$ uv sync --extra dev
$ uv run pytest
```

## Additional Documentation and Acknowledgments

* Built with [PyArrow](https://arrow.apache.org/docs/python/)

## License

Copyright © 2026 Rob Warner

Licensed under the [MIT License](https://hoop33.mit-license.org/)

