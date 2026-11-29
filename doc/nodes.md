# `WLC/nodes` — the canonical tree format

Each chapter file holds that chapter's verse-based syntax trees. All other `WLC/` formats are generated from these files (see [pipelines.md](pipelines.md)). Counts in this document were taken from the current data.

## Element structure

```xml
<Sentences>                                   <!-- one per chapter file -->
  <Sentence verse="GEN 1:1" [Edited="Randall"]>   <!-- one per verse (23,213) -->
    <Trees>
      <Tree>                                  <!-- the PDF allows several; currently always exactly one per verse -->
        <Node Cat="S" Head="0" nodeId="…">    <!-- root of the verse -->
          <Node Cat="CL" Rule="PP-V-S-O" Head="1" nodeId="…">   <!-- non-terminal -->
            …
              <Node n="o010010010021" Cat="verb" morphId="010010010021" …>   <!-- terminal -->
                <m xml:id="o010010010021" …>בָּרָ֣א</m>                    <!-- morpheme, text content = surface form -->
              </Node>
```

* **Non-terminal `Node`:** has `Node` children. It carries `Cat`, `Head`, `Rule` (missing on the root `S` and on a few others), and `nodeId`.
* **Terminal `Node`:** the syntactic word. It holds exactly one `<m>`, or one `<c>` that wraps several `<m>`. Its `Cat` is a part-of-speech label.
* **`<m>`:** one OSHB morpheme. Its text is the pointed, accented surface form. Morpheme-level and lexical attributes live here.
* **`<c>`:** a compound word, used 832 times. It groups several morphemes into one terminal where OSHB's split would conflict with the syntax, mostly multi-word proper names such as בֵּית־אֵל *Bethel* or עַשְׁתְּרֹת קַרְנַיִם. The parent terminal of a `<c>` has no `n`.
* `Sentence/@Edited` (69 verses, all `"Randall"`) marks verses that were edited by hand.
* `WLC/nodes/macula-hebrew.xml` is not a chapter file. It is a `<maculaHebrew>` wrapper of `xi:include`s, used to query the whole corpus (BaseX `-O xinclude=true`).

Prefixes, suffixes, and the word they attach to are **separate terminals**. Prefixes include the conjunction וְ, the article הַ, and prepositions; suffixes include pronominal suffixes. Each sits wherever the syntax puts it, so one written word (one `ref`) can be spread across several phrases.

## `Sentence`

| Attribute | Coverage | Meaning |
|---|---|---|
| `verse` | all | `USFMBOOK C:V` |
| `Edited` | 69 | name of the person who hand-edited the verse |

## Non-terminal `Node`

| Attribute | Coverage | Meaning |
|---|---|---|
| `Cat` | all | Phrase category (`np`, `pp`, `vp`, …), clause function (`S`, `O`, `V`, `PP`, …), `CL` (clause), or `S` (the verse root). See [syntax.md](syntax.md). |
| `Rule` | 975,082 of 998,295 | Name of the grammar rule that built this node from its children, for example `PrepNp`, `NPofNP`, `V-S-O`. There are 1,212 distinct values. |
| `Head` | all | 0-based index of the head child among the `Node` children. |
| `nodeId` | 998,238 | See [identifiers.md](identifiers.md#nodeid-all-nodes). |

## Terminal `Node`

| Attribute | Coverage | Meaning |
|---|---|---|
| `n` | 474,205 | `o`-prefixed morpheme id. It is absent when the terminal wraps a `<c>`. |
| `morphId` | 475,037 | Terminal id. Usually the `<m>` id without `o`, but shifted around subsumed articles (see [identifiers.md](identifiers.md#morphid-is-a-separate-numbering)). `Frame`/`Ref`/`SubjRef` point at these. |
| `Cat` | 475,037 | Word-level syntactic category. See [syntax.md](syntax.md#word-level-categories-terminal-cat). It can differ from the OSHB `pos` on the `<m>`. |
| `Unicode` | 475,037 | Surface form, the same as the `<m>` text. |
| `nodeId` | 474,993 | |
| `StrongNumberX` | 475,037 | Clear's extended Strong's number. See [identifiers.md](identifiers.md#strongs-style-lexical-numbers). |
| `Greek` | 374,429 | LXX Greek word aligned to this Hebrew word. *Not checked by hand.* |
| `GreekStrong` | 323,314 | Strong's number of that Greek word. |
| `SenseNumber` | 180,496 | Clustered, token-level sense index. *Not checked by hand.* |
| `Frame` | 69,205 | Predicate-argument (PropBank-style) roles, on verbs. *Partially checked.* |
| `Ref` | 51,757 | Antecedent(s) of a pronoun or pronominal suffix. *Checked by hand.* |
| `SubjRef` | 42,847 | Implied subject of a verb. *Checked by hand.* |
| `Vocative` | 1,714 | `"True"` on nouns used as a vocative. |

All of the semantic attributes are explained in [semantics.md](semantics.md). The PDF calls `Greek`, `GreekStrong`, `SenseNumber`, `Ref`, `SubjRef`, and `Frame` "soon to be integrated". They have since been integrated.

## `m` — morpheme

| Attribute | Coverage | Meaning |
|---|---|---|
| `xml:id` | all | `o`-prefixed morpheme id |
| `word` | all | `USFMBOOK C:V!W` word reference (lowfat `ref`) |
| `lang` | all | `H` Hebrew / `A` Aramaic |
| `lemma` | all | Pointed lemma (OSHB-derived). CGJ (U+034F) is stripped, and the value is NFC. |
| `oshb-strongs` | 427,616 | OSHB lemma number for this morpheme (`1254a`, `c`, `d`, …) |
| `morph` | all | OSHB morphology code **for this morpheme only**, without the `H`/`A` language prefix (`Vqp3ms`, `Ncfsa`, `C`, `Td`) |
| `pos` | all | OSHB part of speech, spelled out (9 values) |
| `type` | 349,882 | OSHB type, spelled out (33 values, for example `qatal`, `wayyiqtol`, `common`, `proper`, `definite article`) |
| `stem` | 73,688 | Verb stem (`qal`, `hiphil`, …; Aramaic `peal`, `haphel`, …) |
| `person` / `gender` / `number` / `state` | 109,790 / 245,755 / 245,755 / 135,965 | Spelled out |
| `english` | 459,024 | Contextual English gloss (Cherith) |
| `mandarin` | 404,057 | Contextual Chinese gloss (Cherith) |
| `gloss` | all | Contextual English gloss (SIL mapping, applied by `apply-sil-glosses`). Dot-joined for multi-word glosses, for example `he.created`. |
| `transliteration` | 378,954 | Romanized form, for example `bārāʾ` |
| `after` | 305,517 | Text that follows the morpheme in the running text: a space, maqaf `־`, sof pasuq `׃`, and so on. It is absent when the next morpheme continues the same written word. |
| `SDBH` | 244,734 | SDBH entry and sense id |
| `LexDomain` | 244,734 | SDBH lexical domain code(s) |
| `CoreDomain` | 244,734 | SDBH core/contextual domain code(s) |
| `ContextualDomain` | rare | SDBH contextual domain code(s) |

The morphology values are documented in [morphology.md](morphology.md). Values that couldn't be decoded appear as `unknown: x`, `unknown: v`, and similar. These are literal strings left by the code-expansion step.

## `c` — compound word

`english`, `mandarin`, `gloss` (522), `lemma`, `oshb-strongs` (for example `1008+`), `SDBH`, `LexDomain`, and rarely `CoreDomain`/`ContextualDomain`. These describe the compound as a whole. Each child `<m>` keeps its own morpheme attributes.

## Invariants enforced by `test/test_nodes.py`

* Every chapter file in `desired_filenames` exists, is valid UTF-8, and parses as XML.
* `ref`/`word` values match the expected `BOOK C:V!W` pattern, and the required attributes are present on word elements.
* The text is **Unicode NFC**, and contains **no CGJ (U+034F)** anywhere.
* The last `<m>` in each tree has a non-empty `after` (verse-final punctuation).
* The total word count is fixed, so adding or removing morphemes is caught.

## Notes for editors

* Don't reorder `Node`s to "fix" word order. Tree order is intentionally not always text order (see [identifiers.md](identifiers.md#morpheme-id-n-morphid-xmlid)).
* The XML is pretty-printed by `pipelines/nodes-format` (Saxon, three-space indent, one attribute per line on wrapped elements). After any programmatic edit, run it again so the diffs stay readable.
* The OSHB README says to avoid NFC normalization because NFC can reorder Hebrew combining marks. This repository has chosen NFC anyway (issue #138, `python/normalize_nfc.py`), so that the text matches what browsers, keyboards, and standard libraries produce. Keep this in mind when comparing the text with upstream OSHB byte for byte.
