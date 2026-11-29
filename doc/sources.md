# Sources and mappings

`sources/` holds the upstream inputs, in the form they were modified to for MACULA (per `sources/README.md`):

* Every text has `n` attributes added, so that morphemes and words are numbered the same way across all MACULA resources.
* OSHB has been split into individual morphemes, and some of its morphology has been corrected. Pull requests for the corrections were sent upstream.
* The Groves Center trees are kept in their original form, so it is easy to see what MACULA added.

None of these files are read by the current pipelines, apart from `tanach.us/xml` (read by tei-transform) and the SIL gloss mapping (read by apply-sil-glosses). The integration that produced `WLC/nodes` was done in the past. These files are kept so you can trace where the data came from and rebuild it.

## Text and morphology

### `tanach.us/` — Westminster Leningrad Codex

* `xml/*.xml` holds 39 book files (`Genesis.xml`, `Chronicles_1.xml`, …) from tanach.us (WLC 4.20), plus `xsl/Tanach.xsd`.
* The structure is `<book>` › `<c>` › `<v n>` › `<w>`, `<k>` (Kethiv) / `<q>` (Qere), `<samekh>`/`<pe>` paragraph markers, and `<x>` note codes.
* License: the text is public domain. tanach.us says "All biblical Hebrew text, in any format, may be viewed or copied without restriction."
* Used by: `pipelines/tei-transform` (structure and paragraph markers only).

### `OpenScriptures/xml/` — OSHB, MACULA's per-morpheme version

* There is one OSIS file per book (`Gen.xml`, …, `Ps.xml`, `Song.xml`), plus `VerseMap.xml`.
* Unlike upstream [morphhb](https://github.com/openscriptures/morphhb), where each `<w>` holds a slash-joined word, every morpheme here is its own element. Each one already carries MACULA's `n` id, the expanded morphology, and `after`:

  ```xml
  <m n="010010010021" lang="H" after=" " lemma="1254 a" morph="Vqp3ms" id="01Nvk" pos="verb" stem="qal" type="qatal" …>בָּרָ֣א</m>
  ```

  `id` is OSHB's own immutable 5-character word id. It is not carried into `WLC/nodes`.
* This is where `m/@morph`, `pos`, `type`, `stem`, `person`, `gender`, `number`, `state`, `lang`, `after`, and the OSHB lemma number (nodes `oshb-strongs`) come from. See [morphology.md](morphology.md).
* License: lemma and morphology are CC BY 4.0. Credit "the Open Scriptures Hebrew Bible Project".

## Syntax

### `GrovesCenter/nodes/` — Westminster Hebrew Syntax without Morphology 4.20

* Holds 929 chapter files named `whs420nom_1cNNN.xml`, plus a README. These are the original WHS trees, with only `Cat`/`Rule`/`Head` structure and **no morphology** (©1991–2018 The Groves Center, CC BY 4.0).
* The nodes carry `Start`/`End`/`Length` and the older **15-digit** `nodeId` (see [identifiers.md](identifiers.md#nodeid-all-nodes)).

### `Clear/skeleton/nodes/` — tree skeletons

* Holds 929 files with the same `Sentences/Sentence/Trees/Tree/Node` shape as `WLC/nodes`, but without `<m>` elements. Each terminal holds a Westminster-style transliteration code as its text (for example `B.:`), and sentence ids are in an older form (`ID="gn1:1"`).
* Terminal `n` values are unprefixed. These skeletons are the intermediate step between the Groves trees and the merged MACULA nodes.

## Annotations

### `Clear/annotations/annotations.xml`

* A flat list of `<node morphId="…" macula-text OLDmorphId StrongNumberX SenseNumber Frame Ref SubjRef Unicode Greek GreekStrong/>`.
* This is the pre-integration release of Clear's annotations, the ones the PDF calls "soon to be integrated". They now live on the terminal `Node`s. `OLDmorphId` records ids from before the renumbering.

### `Clear/synonyms/Proximity.tsv`

* Columns: `StrongNumberX1`, `StrongNumberX2`, `Distance`. It holds semantic proximity scores between lexemes across Hebrew (`H`), Aramaic (`A`), and Greek (`G`).
* The ids are unpadded and carry a language prefix. The README there explains how they differ from the `strongnumberx` (padded) and `greekstrong` (unpadded) attributes.

### `MARBLE/SDBH/` — Semantic Dictionary of Biblical Hebrew

| File | Content |
|---|---|
| `macula-marble-domains.xml` | `<morph maculaId SDBH LexDomain CoreDomain ContextualDomain marbleId/>`: the source of the SDBH attributes on `m` |
| `sdbh-senses.xml` | `<word id="MARBLE id"><sense>SDBH:lemma:NNNNNN:Label</sense></word>` |
| `domain-label-mapping-1.json` | Lexical domain code → label (`LexDomain`) |
| `domain-label-mapping-2.json` | Contextual domain code → label (`CoreDomain`, `ContextualDomain`) |

License: SDBH, edited by Reinier de Blois with Enio R. Mueller, ©2000–2021 United Bible Societies, **used with permission**. This is not CC BY. See `LICENSE.md`.

### `Cherith/glosses/wlc-gloss.tsv`

* Columns: morphId, Hebrew, English, Chinese. These are the source of `english` and `mandarin`.
* © 2022 Cherith Analytics (Andi Wu), CC BY 4.0.

### `biblicalhumanities/sil-hebrew-annotations/`

* `sil-gloss-mapping.tsv` (`macula_id`, `gloss`) is the input to `pipelines/apply-sil-glosses` and the source of `m/@gloss`. Corrected mappings were applied on 2026-03-17 and 2026-03-18.
* See the `LICENSE.TXT` there.

### `door43/`

* `UTN-figures-of-speech-OT.tsv` holds unfoldingWord Translation Notes rows whose `SupportReference` starts with `figs-` (for example `figs-merism`). Columns: Book, Chapter, Verse, ID, SupportReference, OrigQuote, Occurrence, GLQuote, OccurrenceNote, VerseId.
* `fetch-UTN-data.py` downloads the notes again from git.door43.org.
* This data is not integrated into the trees.

## `mappings/`

| File | Purpose |
|---|---|
| `lowfat-macula-hebrew.xquery` | The nodes → lowfat transform (see [lowfat.md](lowfat.md)). It is pipeline code, not a mapping. |
| `morpheme-mappings.xml` | The older MACULA `n` ↔ MARBLE id map. It is out of date because MARBLE ids have since changed. |
| `tsv/macula_to_marble_map.tsv`, `json/macula_to_marble_map.json` | The corrected 2024 MACULA ↔ MARBLE alignment (Rick Brannan). It handles 1:1, 1:n, n:1, and n:m cases, with space-separated ids in the TSV. The JSON is keyed by `BBCCCVVV` verse. |
| `tsv/marble_unmapped.tsv`, `json/marble_unmapped.json` | MARBLE ids with no MACULA match, each with a reason: `kethiv` (MACULA prefers the Qere), `qere` (WLC replaced a K/Q with the Kethiv text), `subsumed-article` (an article that is implied but not written). `other` is reserved and unused. |
| `add-usfm-refs-to-nodes.xsl`, `add-quotation-depth-to-nodes.xsl` | One-off XSLT enrichment passes over nodes, from the history of the data |
| `OTBookNames.xml` | Book name and abbreviation table |
| `test-lowfat-integrity.ipynb` | Notebook for checking lowfat output |

`mappings/README.md` lists the 29 alignment units where MACULA and MARBLE differ in their consonants (mostly *plene*/defective spelling) and the 2 verses that don't align.
