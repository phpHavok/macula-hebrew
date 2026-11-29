# Identifiers

All positional ids are zero-padded and built from **book, chapter, and verse** (`BB CCC VVV`). Books are numbered 01–39 in the order of the English Protestant Old Testament (01 = Genesis … 39 = Malachi). The chapter files follow the same numbering, so the file order is not the order of the Hebrew canon.

## Morpheme id: `n`, `morphId`, `xml:id`

The format is `BBCCCVVVWWWP` (12 digits). In `xml:id` it carries an `o` prefix (for "Old Testament"), which keeps it distinct from MACULA Greek ids that begin with `n`.

| Part | Meaning |
|---|---|
| `BB` | book (01–39) |
| `CCC` | chapter |
| `VVV` | verse |
| `WWW` | word index within the verse. Words are whitespace/maqaf-delimited units of the text. |
| `P` | morpheme part within the word, counting from 1. For example, וְ + הָ + אָרֶץ are parts 1, 2, and 3. |

Example: `o010010010021` is Genesis 1:1, word 2, part 1 (בָּרָא).

Where each form appears:

* `<Node n="o010010010021" morphId="010010010021">` on a terminal node. `n` always equals the `xml:id` of the terminal's `<m>`. `morphId` usually equals it without the `o`, but not always (see below). `n` is absent on 832 terminals: the ones whose children are wrapped in a `<c>` (see [nodes.md](nodes.md#c--compound-word)).
* `<m xml:id="o010010010021">` in nodes, lowfat, TEI, and the TSV `xml:id` column.
* The ids inside `Frame`, `Ref`, and `SubjRef` values are 12-digit **`morphId`s**, not `xml:id`s (see below and [semantics.md](semantics.md)).
* `WLC/json` resolves those references to `xml:id`s (see [json.md](json.md#references)).

### `morphId` is a separate numbering

`morphId` numbers terminals, and `xml:id` numbers morphemes. The two differ around subsumed definite articles, the 6,435 `<m>`s with no text whose `xml:id` ends in `ה`. The article takes its own `morphId`, so the following terminals in that word are shifted by one. In Gen 1:5 לָאוֹר, the `xml:id`s are `o010010050031` (ל), `o010010050031ה` (article), and `o010010050032` (אוֹר), and the `morphId`s are `…031`, `…032`, and `…033`. 21,514 terminals have a `morphId` that is not their first `<m>`'s `xml:id` without the `o`.

`Frame`, `Ref`, and `SubjRef` use `morphId`s. 5,550 of their 217,770 ids resolve incorrectly if you just add `o`: 3,841 point at no morpheme, and 1,709 point at the wrong one. To resolve them, look the value up among terminal `morphId`s instead. Lowfat and TSV copy the raw values.

The PDF says `n` "keeps track of the original word order even in such circumstances". It means cases where a word had to be moved in the tree to keep a phrase or clause contiguous. Tree order is therefore **not** always text order. To reconstruct text order, sort by morpheme id, which is what the lowfat and TSV queries do (`order by $m/@xml:id`).

## `nodeId` (all `<Node>`s)

In current data the format is `BBCCCVVVWWWPSSSL`, 16 digits:

| Part | Meaning |
|---|---|
| `BBCCCVVVWWWP` | morpheme id of the node's **first** terminal |
| `SSS` | span: the number of terminals the node covers |
| `L` | level: tells apart non-branching nodes that have the same start and span (0 = the terminal, 1 = its parent, …) |

Example: in Gen 1:1, `0100100100210010` is the terminal בָּרָא (start `010010010021`, span `001`, level `0`). Its `vp` parent is `…0210011`.

The PDF describes a **15-digit** `BBCCCVVVWWWSSSL`, which has a 3-digit word position and no part digit. That is the older WHS form. You can still see it in `sources/GrovesCenter/nodes`, for example `nodeId="130010010010093"`, where the nodes also carry `Start`/`End`/`Length`. Don't parse current `nodeId`s with the 15-digit layout. Treat `nodeId` as an opaque unique key unless you need span information. 57 non-terminal nodes and 44 terminals have no `nodeId`.

## Word reference: `word` / `ref`

`<m word="GEN 1:1!2">` in nodes becomes `ref="GEN 1:1!2"` in lowfat, TSV, and TEI. The format is `USFMBOOK C:V!W`: a USFM 3-letter book code, chapter:verse, `!`, and the 1-based word index. Every morpheme of the same written word shares the same `ref`.

Verse references in `<Sentence verse="GEN 1:1">`, lowfat `sentence/@id`, and `milestone/@id` use the same `USFMBOOK C:V` form.

## File names

`WLC/nodes/NN-Bbb-CCC.xml` contains `NN` (book number), a 3-letter book abbreviation, and `CCC` (chapter). The abbreviation is not USFM: it is title case (`Gen`, `1Sa`, `Ezk`, `Jol`, `Nam`, `Sng`), except for `28-HOS`, which is upper case. The canonical list of chapter files is `desired_filenames` in `test/__init__.py`.

| Directory | File name pattern |
|---|---|
| `WLC/nodes` | `NN-Bbb-CCC.xml`, plus `macula-hebrew.xml` (an XInclude aggregate of every chapter) |
| `WLC/lowfat` | `NN-Bbb-CCC-lowfat.xml`, plus `macula-hebrew-lowfat.xml` (an XInclude aggregate) and the `hebrew-treedown.css` / `hebrew-boxwood.css` display stylesheets |
| `WLC/tei` | `NN-bookname.xml`, one per book (for example `01-genesis.xml`) |
| `sources/GrovesCenter/nodes` | `whs420nom_1cNNN.xml`, a different numbering |

## Strong's-style lexical numbers

There are four different fields. Don't mix them up.

| Attribute | Where | Example | Notes |
|---|---|---|---|
| `StrongNumberX` | terminal `Node` (lowfat/TSV `strongnumberx`) | `0430`, `1254`, `2050b`, `1886a` | Clear's extended Strong's. Zero-padded to 4 digits, with an optional letter suffix that tells homographs and function words apart (`2050b` = וְ conjunction, `1886a` = definite article ה, `3807a` = preposition לְ). |
| `oshb-strongs` | `m`, `c` (nodes only) | `1254a`, `c`, `d`, `l`, `b`, `1008+` | The OSHB lemma for this morpheme. OSHB writes it as `1254 a` and attaches prefixes with `/`. In MACULA each morpheme is split out, so a prefix morpheme carries only its letter code (`c` conjunction, `d` article, `b`/`l`/`k`/`m` prepositions). A trailing `+` marks a multi-word proper-name lemma. |
| `GreekStrong` | terminal `Node` (lowfat/TSV `greekstrong`) | `4160`, `2316` | Greek NT Strong's number of the aligned LXX word. Not padded. `0` or absent when there is no alignment. |
| `lemma` | `m` (lowfat/TSV `lemma` **and** `stronglemma`) | `בָּרָא` | Pointed Hebrew lemma form. The lowfat query copies `m/@lemma` to both columns, so `stronglemma` is **not** a number. |

`sources/Clear/synonyms/Proximity.tsv` uses yet another form: unpadded, with a language prefix (`H30`, `G1236`, `H2416d`).

## MARBLE and SDBH ids

| Id | Where | Format |
|---|---|---|
| MARBLE word id | `mappings/*`, `sources/MARBLE/SDBH/*` (`marbleId`) | 14 digits, `BBBCCCVVVWWWWW` (`00100100100004`). Uses a 3-digit book and even-numbered word slots. It does **not** line up digit-for-digit with MACULA ids. Always join through the mapping files. |
| `SDBH` | `m`, `c` | 15 digits (`001156001002000`). Identifies an SDBH lexical entry and sense. The leading 6 digits are the entry, and the rest is the sense/sub-sense. The internal layout is inferred from the data and not documented by MARBLE in this repo. |
| `LexDomain` | `m`, `c` | Concatenated 3-digit hierarchical codes (`002002002005` = Events › Position › Existence › Exist). Labels are in `sources/MARBLE/SDBH/domain-label-mapping-1.json`. |
| `CoreDomain`, `ContextualDomain` | `m` (`ContextualDomain` is rare) | Space-separated 3-digit codes (`028 055`). Labels are in `domain-label-mapping-2.json`. |

See [semantics.md](semantics.md#sdbh--marble-senses-and-domains) and `mappings/README.md`.
