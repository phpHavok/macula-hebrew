# Pipelines and rebuild workflow

Each tool in `pipelines/` is its own Poetry project and needs Python ≥ 3.10. Run each one from its own directory. They find the repo root as `Path(__file__).parent.parent.parent`. The tools that run in parallel use `ProcessPoolExecutor`, and the `MAX_WORKERS` environment variable sets the worker count (the default is CPU count − 1).

## Standard workflow after changing node data

```shell
# 1. change WLC/nodes (by hand, with a script, or with a pipeline such as apply-sil-glosses)

# 2. normalize formatting (also strips CGJ U+034F)
cd pipelines/nodes-format && poetry install && poetry run python main.py WLC

# 3. if text was touched: enforce NFC
python python/normalize_nfc.py            # --dry-run to preview

# 4. regenerate lowfat
cd pipelines/lowfat-transform && poetry install && poetry run python main.py WLC

# 5. regenerate TSV (needs BaseX; run from repo root)
basex -O xinclude=true -i WLC/nodes/macula-hebrew.xml -o WLC/tsv/macula-hebrew.tsv WLC/tsv/hebrew-nodes-to-tsv.xq

# 6. regenerate JSON
cd pipelines/json-transform && poetry install && poetry run python main.py WLC

# 7. (optional) regenerate TEI, which reads the TSV
cd pipelines/tei-transform && poetry install && poetry run python main.py

# 8. test
cd test && poetry install && poetry run pytest
```

By convention the node change and the regenerated derived files go in **separate commits**, for example "Apply corrected glosses to nodes" followed by "Regenerate Lowfat, TSV, and JSON".

## `nodes-format`

`nodes-format` pretty-prints `WLC/nodes/*.xml` in place. It parses and serializes each file with Saxon (`saxonche`), puts the XML declaration back, and removes every U+034F COMBINING GRAPHEME JOINER. The CGJ occurs in OSHB lemmas of יְרוּשָׁלִַ͏ם and would otherwise come back whenever nodes are regenerated from the source.

## `lowfat-transform`

For each chapter file in nodes (skipping `macula-hebrew.xml`), `lowfat-transform` runs `mappings/lowfat-macula-hebrew.xquery` with Saxon to produce `WLC/lowfat/<name>-lowfat.xml`. It then serializes the result again so the formatting is consistent, and restores the newlines between the two `xml-stylesheet` PIs. See [lowfat.md](lowfat.md).

## `json-transform`

`json-transform` writes `WLC/json/<name>.json` for each nodes chapter file, using lxml, with no Saxon. It runs in two passes. First it indexes every terminal in the corpus by `morphId`, because `Frame`/`Ref`/`SubjRef` hold `morphId`s that can point into other chapters. Then it writes the chapters, resolving those references to `xml:id`s. A second argument limits which chapters are written (`main.py WLC '08-Rut-*'`), but the index always covers the whole corpus. The pipeline fails on a reference it can't resolve, an unparsable `Frame`, or a duplicate `morphId`. The schema, `WLC/json/macula-hebrew.schema.json`, is maintained by hand next to the output. See [json.md](json.md).

## `apply-sil-glosses`

```shell
poetry run python main.py ../../sources/biblicalhumanities/sil-hebrew-annotations/sil-gloss-mapping.tsv \
    [--edition WLC] [--filter "*Gen*"] [--dry-run] [--verbose] [--workers N] [--debug] [--force]
```

This tool sets `m/@gloss` from a `macula_id`→`gloss` TSV. It reports how many morphs it updated, how many already had a gloss, and how many existing glosses didn't match. `--force` also applies rows whose gloss is **empty**, which sets `gloss=""`. Run `nodes-format` afterwards.

## `tei-transform`

`tei-transform` builds `WLC/tei/*.xml` from `sources/tanach.us/xml` and the TSV. `--fetch` downloads the Tanach.us book XML again first. It depends on `biblelib`, `lxml`, and `requests`. See [tei.md](tei.md).

## `python/normalize_nfc.py`

This script runs Unicode NFC over the raw text of every `WLC/nodes/*.xml` file, which is safe because XML markup is all ASCII. Use `--dry-run` to list files without changing them. NFC places vowel points before dagesh and shin/sin dot. That is the order browsers and input methods produce, and it is what `test_file_is_nfc` checks.

## Tests

The tests live in `test/` (pytest, lxml) and are configured in its own `pyproject.toml`. They use paths relative to `test/` (`../WLC/...`), so run them from there:

```shell
cd test
poetry run pytest                                  # everything (CI)
poetry run pytest test_nodes.py::test_file_is_nfc  # one test
poetry run pytest -k "Rut-001"                     # one chapter across parametrized tests
```

`test/__init__.py` provides `__nodes_files__`, `__lowfat_files__`, `__json_files__` (and `json_schema_path`), `__tsv_files__`, `__macula_hebrew_tsv_rows__`, and `run_xpath_for_file()`. It loads the TSV when it is imported, so a Git LFS pointer in place of the TSV breaks collection for every test. `__tei_files__` points at a non-existent `../WLC/Nestle1904/tei/`, left over from the Greek repository, and nothing uses it.

CI (`.github/workflows/pr.yml`) runs the full suite with Python 3.10 and Poetry 1.4.2, with `lfs: true`, on every push and PR to `main`.

## External tools

| Tool | Needed for |
|---|---|
| Poetry | every pipeline and the tests |
| lxml (installed by Poetry) | json-transform, tei-transform, the tests |
| `jsonschema` (installed by Poetry) | the tests (`test_json.py`) |
| Saxon HE (`saxonche`, installed by Poetry) | nodes-format, lowfat-transform |
| BaseX | TSV generation |
| Git LFS | the real `macula-hebrew.tsv` |
| `csv-diff` (optional) | comparing TSV versions |
