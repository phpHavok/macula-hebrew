# `WLC/tsv/macula-hebrew.tsv` — word-level table

The TSV has one row per morpheme (475,911 rows plus a header), sorted by `xml:id`, and no tree structure. Use it when you need the morphology, glosses, and annotations without the syntax.

## Git LFS

`macula-hebrew.tsv` (about 84 MB) is stored with **Git LFS**. A checkout made without `git lfs` contains a 3-line pointer file (`version https://git-lfs.github.com/spec/v1 …`) in place of the data. That breaks:

* `test/__init__.py`, which reads the TSV at import time, so the whole test suite fails.
* `pipelines/tei-transform`, which builds TEI from the TSV.

Run `git lfs install && git lfs pull` before using it. CI checks out with `lfs: true`.

## Generation

The table is generated from **nodes** (not lowfat) with BaseX, from the repo root:

```shell
basex -O xinclude=true -i WLC/nodes/macula-hebrew.xml -o WLC/tsv/macula-hebrew.tsv WLC/tsv/hebrew-nodes-to-tsv.xq
```

`hebrew-lowfat-to-tsv.xq` is the intended replacement, but it waits on [issue #65](https://github.com/Clear-Bible/macula-hebrew/issues/65). `WLC/tsv/README.md` explains how to diff two versions with `csv-diff --key="xml:id"`.

## Columns

The columns are built with the same attribute mapping as lowfat (see [lowfat.md](lowfat.md#attribute-mapping)), applied to each `m` and its nearest ancestor `Node`. Any column with no value is an empty string.

| # | Column | Source | Description |
|---|---|---|---|
| 1 | `xml:id` | `m/@xml:id` | Morpheme id `o…` |
| 2 | `ref` | `m/@word` | `BOOK C:V!W` |
| 3 | `class` | terminal `Node/@Cat` | Syntactic word class (`noun`, `cj`, `x`, …) |
| 4 | `text` | `m/text()` | Surface form |
| 5 | `transliteration` | `m` | |
| 6 | `after` | `m` | Following text (space, maqaf, sof pasuq, paragraph ס/פ) |
| 7 | `strongnumberx` | `Node/@StrongNumberX` | |
| 8 | `stronglemma` | `m/@lemma` | Pointed lemma. Despite the name, not a number. |
| 9 | `sensenumber` | `Node/@SenseNumber` | |
| 10 | `greek` | `Node/@Greek` | |
| 11 | `greekstrong` | `Node/@GreekStrong` | |
| 12 | `gloss` | `m` | SIL gloss |
| 13 | `english` | `m` | Cherith English |
| 14 | `mandarin` | `m` | Cherith Chinese |
| 15 | `stem` | `m` | |
| 16 | `morph` | `m` | OSHB code for this morpheme |
| 17 | `lang` | `m` | `H` / `A` |
| 18 | `lemma` | `m/@lemma` | Same value as `stronglemma` |
| 19–24 | `pos`, `person`, `gender`, `number`, `state`, `type` | `m` | Spelled-out morphology |
| 25 | `lexdomain` | `m/@LexDomain` | |
| 26 | `contextualdomain` | `m/@ContextualDomain` | |
| 27 | `coredomain` | `m/@CoreDomain` | |
| 28 | `sdbh` | `m/@SDBH` | |
| 29 | `extends` | — | Never filled in. A placeholder carried over from the MACULA Greek schema. |
| 30 | `frame` | `Node/@Frame` | `morphId`s (see [identifiers.md](identifiers.md#morphid-is-a-separate-numbering)) |
| 31 | `subjref` | `Node/@SubjRef` | `morphId`s (see [identifiers.md](identifiers.md#morphid-is-a-separate-numbering)) |
| 32 | `participantref` | `Node/@Ref` | `morphId`s (see [identifiers.md](identifiers.md#morphid-is-a-separate-numbering)) |

The meanings of the values are in [morphology.md](morphology.md) and [semantics.md](semantics.md).

## Tests

`test/test_tsv.py` checks that the file exists, that it is valid UTF-8, that every row has an `xml:id`, and that the row count is right.
