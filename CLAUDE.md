# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A **data** repository, not an application: MACULA Hebrew linguistic datasets for the Hebrew Bible (WLC text + OSHB morphology + Clear/Groves syntax trees + MARBLE senses + glosses, semantic roles, referents). Almost all changes are edits to generated XML/TSV data plus the small Python/XQuery pipelines that produce it. See `LICENSE.md` for per-source licensing.

**Detailed reference docs are in `doc/`.** Start at `doc/README.md`. It covers every attribute, the id schemes, syntactic categories and rules, OSHB morphology codes, semantic annotations, each derived format, and each source. Read the relevant page before changing data or queries. `doc/syntax.md` lists where the 2022 treebank PDF in `doc/` no longer matches the data. The data is authoritative.

## Data flow (which files are canonical)

`WLC/nodes/*.xml` is the **source of truth**. Everything else in `WLC/` is derived from it:

```
sources/*  ──(historical merge)──►  WLC/nodes/NN-Bbb-CCC.xml   (canonical; nested <Node>, leaf <m> elements)
                                       │
                                       ├─ pipelines/lowfat-transform  (Saxon + mappings/lowfat-macula-hebrew.xquery)
                                       │     ► WLC/lowfat/NN-Bbb-CCC-lowfat.xml   (<sentence>/<wg>/<w>)
                                       │
                                       ├─ pipelines/json-transform  (Python/lxml)
                                       │     ► WLC/json/NN-Bbb-CCC.json   (verses → words in text order + tree; schema: WLC/json/macula-hebrew.schema.json)
                                       │
                                       └─ BaseX + WLC/tsv/hebrew-nodes-to-tsv.xq  (via WLC/nodes/macula-hebrew.xml XInclude aggregate)
                                             ► WLC/tsv/macula-hebrew.tsv
sources/tanach.us ──(pipelines/tei-transform)──► WLC/tei/*.xml
```

When you change node data, you must regenerate lowfat, TSV, and JSON and commit them too (git history shows this as separate "Apply X to nodes" / "Regenerate Lowfat and TSV" commits). Never hand-edit `WLC/lowfat`, `WLC/json`, or `WLC/tsv` to fix data — fix nodes and regenerate.

Typical sequence after modifying nodes:
1. Modify `WLC/nodes` (by hand, a pipeline such as `apply-sil-glosses`, or a script).
2. `pipelines/nodes-format` — re-pretty-print nodes consistently (also strips CGJ U+034F).
3. `pipelines/lowfat-transform` — regenerate lowfat.
4. Regenerate TSV with BaseX (see below).
5. `pipelines/json-transform` — regenerate JSON.
6. Run tests.

### Identifiers
- Chapter files: `NN-Bbb-CCC.xml` (e.g. `08-Rut-001.xml`); book codes are mostly title-case but note `28-HOS`. The canonical list is `desired_filenames` in `test/__init__.py`.
- Morpheme id `xml:id` / `n` = `o` + BBCCCVVVWWWP (e.g. `o080010010011` = Ruth 1:1 word 1 part 1). `Frame`/`Ref`/`SubjRef` values are terminal `morphId`s, a separate numbering that drifts from `xml:id` around subsumed articles (ids ending in `ה`), so don't just prefix `o` (see `doc/identifiers.md`). `WLC/json` resolves them to `xml:id`s. Tree order ≠ text order; sort by id to get text order. Used as join key across nodes, lowfat, TSV, and `mappings/` (MACULA↔MARBLE in `mappings/tsv|json`, see `mappings/README.md`).
- `ref`/`word` attrs look like `RUT 1:1!1`.

### Text normalization invariants
All Hebrew text in nodes must be Unicode **NFC** and contain **no CGJ (U+034F)**; tests enforce both. `python/normalize_nfc.py [--dry-run]` re-normalizes `WLC/nodes`. Upstream OSHB data reintroduces CGJ in Jerusalem lemmas if nodes are regenerated from source.

## Commands

**Git LFS:** `WLC/tsv/macula-hebrew.tsv` is stored in LFS. Without `git lfs pull` it's a pointer file, and the whole test suite fails at import (`test/__init__.py` reads the TSV). tei-transform fails too.

### Tests (pytest via Poetry, Python ≥3.10)
Tests use relative paths (`../WLC/...`), so **run them from `test/`**:

```shell
cd test
poetry install
poetry run pytest                                   # full suite (what CI runs)
poetry run pytest test_nodes.py                     # one file
poetry run pytest test_nodes.py::test_file_is_nfc   # one test
poetry run pytest -k "Rut-001"                      # filter parametrized cases by file name
poetry run pytest -rP                               # show console output
```

Tests are parametrized over every chapter file using `__nodes_files__`, `__lowfat_files__`, `__json_files__`, `__tsv_files__`, `__macula_hebrew_tsv_rows__`, and the `run_xpath_for_file(xpath, file)` helper from `test/__init__.py`. Tests include word/row count checks, so adding or removing words changes expected counts. CI (`.github/workflows/pr.yml`) runs the full suite on PRs to `main`; it must pass before merge, and fixes/features are expected to add tests. `black` is the formatter in the test dev deps.

### Pipelines
Each pipeline in `pipelines/` is its own Poetry project; run from its directory:

```shell
cd pipelines/nodes-format     && poetry install && poetry run python main.py WLC
cd pipelines/lowfat-transform && poetry install && poetry run python main.py WLC
cd pipelines/json-transform   && poetry install && poetry run python main.py WLC ['08-Rut-*']
cd pipelines/apply-sil-glosses && poetry install && \
  poetry run python main.py ../../sources/biblicalhumanities/sil-hebrew-annotations/sil-gloss-mapping.tsv [--dry-run] [--filter "*Gen*"] [--force] [--debug]
cd pipelines/tei-transform    && poetry install && poetry run python main.py [--fetch]
```

Pipelines process files in parallel (`ProcessPoolExecutor`); `MAX_WORKERS` env var controls worker count, `--debug` (where supported) runs serially.

### TSV regeneration (requires BaseX installed), from repo root

```shell
basex -O xinclude=true -i WLC/nodes/macula-hebrew.xml -o WLC/tsv/macula-hebrew.tsv WLC/tsv/hebrew-nodes-to-tsv.xq
```

`WLC/tsv/README.md` describes diffing old vs. new TSV with `csv-diff --key="xml:id"`.

## Notes
- `WLC/json/macula-hebrew.schema.json` is hand-maintained, not generated. Its enums (`class`, `pos`, `type`, `stem`, `after`, tree `cat`, …) are closed, so a value that is new to the data fails `test_json.py` until the schema is updated. See `doc/json.md`.
- `WLC/nodes/macula-hebrew.xml` is an XInclude aggregate of all chapter files, not a chapter; pipelines skip it.
- Node XML diffs are huge; use `--dry-run` / `--filter` and `git diff --stat` to sanity-check bulk edits.
- `sources/` holds upstream inputs as modified for MACULA (with added `n` numbering); `sources/GrovesCenter` is kept in original form for comparison.
