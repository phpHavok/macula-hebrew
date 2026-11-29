# json-transform pipeline

This pipeline transforms the nodes trees in `WLC/nodes` into one JSON file per chapter in `WLC/json`.
The format is documented in [`doc/json.md`](../../doc/json.md) and described by the JSON Schema
[`WLC/json/macula-hebrew.schema.json`](../../WLC/json/macula-hebrew.schema.json).

## Requirements
- Python 3.10 or later
- [Poetry](https://python-poetry.org/docs/#installation) to manage dependencies

## Usage
```
cd pipelines/json-transform
poetry install
poetry run python main.py WLC              # all chapters
poetry run python main.py WLC '08-Rut-*'   # only matching chapters (the whole corpus is still indexed)
```

`MAX_WORKERS` sets the number of worker processes.
