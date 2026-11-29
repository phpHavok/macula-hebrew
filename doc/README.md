# MACULA Hebrew — Technical Documentation

This folder documents how the MACULA Hebrew datasets are put together. It covers each data format, every attribute, the identifier schemes, the syntactic analysis, and the upstream sources and pipelines.

The primary linguistic reference is [`MACULA Hebrew Treebank for Open Scriptures Hebrew Bible.pdf`](MACULA%20Hebrew%20Treebank%20for%20Open%20Scriptures%20Hebrew%20Bible.pdf), written by Randall Tan and Andi Wu (initial release documentation, 2022-03-31). The pages here condense it and bring it up to date with the data as it now stands. **Where the PDF and the data disagree, the data wins.** Known differences are listed in [syntax.md § Differences from the 2022 PDF](syntax.md#differences-from-the-2022-pdf).

## Contents

| Document | What it covers |
|---|---|
| [identifiers.md](identifiers.md) | Every ID scheme: morpheme ids, `nodeId`, word refs, file names, Strong's variants, MARBLE/SDBH ids |
| [nodes.md](nodes.md) | The canonical `WLC/nodes` tree format: elements, and every attribute with coverage counts |
| [syntax.md](syntax.md) | Syntactic categories (word, phrase, clause), `Rule` and `Head`, annotation conventions |
| [morphology.md](morphology.md) | OSHB morphology codes and how they expand into the `pos`/`type`/`stem`/… attributes |
| [semantics.md](semantics.md) | Glosses, SDBH senses and domains, `SenseNumber`, LXX alignment, `Frame`, `Ref`, `SubjRef` |
| [lowfat.md](lowfat.md) | `WLC/lowfat`: how nodes are flattened into `<wg>`/`<w>`, attribute renames, roles |
| [json.md](json.md) | `WLC/json`: per-chapter JSON with a JSON Schema, words in text order, and resolved references |
| [tsv.md](tsv.md) | `WLC/tsv/macula-hebrew.tsv`: columns, generation, Git LFS |
| [tei.md](tei.md) | `WLC/tei`: the plain-text TEI edition built from Tanach.us |
| [sources.md](sources.md) | Each directory in `sources/` and `mappings/`: what it is, its format, and its license |
| [pipelines.md](pipelines.md) | The rebuild workflow and each pipeline in `pipelines/` and `python/` |

## The dataset at a glance

The figures below were counted from the current `WLC/nodes`.

| Unit | Count |
|---|---|
| Chapter files | 929 (Genesis–Malachi, in English Protestant OT book order) |
| Verses (`<Sentence>`, one tree each) | 23,213 |
| Terminal nodes (syntactic words) | 475,037 |
| Morphemes (`<m>`) | 475,911 (468,362 Hebrew `H`, 7,549 Aramaic `A`) |
| Compound groupings (`<c>`) | 832 |
| Non-terminal nodes | 998,295 |

## How the parts fit together

```
 Upstream (sources/)                                 Canonical                       Derived (regenerated, never hand-edited)
 ───────────────────                                 ─────────                       ───────────────────────────────────────
 tanach.us WLC 4.20 text ──┐
 OpenScriptures OSHB ──────┤  (historical merge,
   (lemma + morph)         │   done by Clear)
 GrovesCenter WHS trees ───┤                     ┌──► WLC/nodes/*.xml ──┬─ lowfat-transform (Saxon/XQuery) ─► WLC/lowfat/*-lowfat.xml
 Clear annotations ────────┤                     │   nested <Node>,    ├─ json-transform (Python/lxml) ────► WLC/json/*.json
   (Greek, Sense, Frame,   ├─────────────────────┘   leaf <m>          └─ BaseX hebrew-nodes-to-tsv.xq ───► WLC/tsv/macula-hebrew.tsv
    Ref, SubjRef)          │                         ▲                                                        │
 MARBLE/SDBH domains ──────┤                         │ apply-sil-glosses, nodes-format,                       ▼
 Cherith glosses ──────────┘                         │ normalize_nfc.py (in-place edits)       tanach.us XML + TSV ─► tei-transform ─► WLC/tei/*.xml
 SIL gloss mapping ──────────────────────────────────┘
```

* **`WLC/nodes` is the source of truth.** It holds one verse-based syntax tree per `<Sentence>`. Every leaf is an OSHB morpheme `<m>`, and annotations are attached to the leaf `<Node>`s and the `<m>`s.
* **`WLC/lowfat`** has the same data restructured for querying and display. Phrases become `<wg>` (word group), clause functions become `role` attributes, and attribute names are lower-cased.
* **`WLC/json`** has the nodes data as typed JSON with a JSON Schema. Each verse has its words in text order plus its tree, and `Frame`/`Ref`/`SubjRef` are resolved to word ids.
* **`WLC/tsv`** has one row per morpheme with no tree structure.
* **`WLC/tei`** is a plain reading text, one file per book. Its words and morphemes come from the TSV, keyed to MACULA ids. Its book, chapter, and verse structure and its setumah/petuchah paragraph markers come from Tanach.us.

Every format shares the morpheme id `o` + `BBCCCVVVWWWP` (for example `o010010010021`), so you can join any of them on it. See [identifiers.md](identifiers.md).

## Provenance in brief

The provenance and licensing below are from the PDF, the top-level README, and `LICENSE.md`.

* **Text:** the Westminster Leningrad Codex (WLC) 4.20, public domain, via tanach.us and OSHB.
* **Morphology and lemmas:** the Open Scriptures Hebrew Bible (OSHB), CC BY 4.0.
* **Trees:** the Westminster Hebrew Syntax (WHS) was produced by Clear's automatic parser over WLC with Westminster morphology, then checked by hand by Clear. The Groves Center released it as "WHS without Morphology" under CC BY 4.0. MACULA keeps the WHS tree structure but replaces the Westminster morphology with OSHB. The PDF warns that this switch left discrepancies between the trees and the morphology, and not all of them have been reviewed by hand yet.
* **Semantic annotations:** these are Clear datasets. Their reliability varies (see [semantics.md](semantics.md)).
  * Greek alignment and `SenseNumber` were never checked by hand.
  * `Frame` is partially checked.
  * `Ref` and `SubjRef` were checked by hand.
* **Senses and domains:** UBS MARBLE (SDBH).
* **Glosses:** Cherith (English and Mandarin, CC BY 4.0) and SIL/biblicalhumanities.

The Hebrew trees are **verse-based**, which differs from MACULA Greek, whose trees are sentence-based and frequently cross verse boundaries.
