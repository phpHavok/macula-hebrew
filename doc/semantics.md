# Lexical and semantic annotations

The 2022 PDF says these annotations differ a lot in how reliable they are. Check the **Status** column before you build on one.

| Annotation | Attribute(s) | On | Status (per PDF) |
|---|---|---|---|
| Contextual English/Chinese glosses | `english`, `mandarin` | `m`, `c` | Cherith "majority gloss" |
| SIL English glosses | `gloss` | `m`, `c` | SIL mapping, corrected 2026-03 |
| Transliteration | `transliteration` | `m` | — |
| SDBH sense and domains | `SDBH`, `LexDomain`, `CoreDomain`, `ContextualDomain` | `m`, `c` | UBS MARBLE |
| Token-level sense clusters | `SenseNumber` | terminal `Node` | *never checked by hand* |
| LXX alignment | `Greek`, `GreekStrong` | terminal `Node` | *never checked by hand* |
| Semantic roles | `Frame` | terminal `Node` (verbs) | *partially checked, tentative* |
| Pronoun antecedents | `Ref` (lowfat/TSV `participantref`) | terminal `Node` | checked by hand |
| Implied verb subjects | `SubjRef` | terminal `Node` | checked by hand |

The PDF calls the last five "soon to be integrated". All of them are now in the trees. Before integration they were published separately, and that version is kept in `sources/Clear/annotations/annotations.xml`.

## Glosses

* **`english` / `mandarin`:** *Cherith Glosses for the Hebrew Old Testament* (Andi Wu, Cherith Analytics, CC BY 4.0). They are contextual glosses built by checking the major English and Chinese translations and choosing the most common rendering. Alternative meanings are not included. The source is `sources/Cherith/glosses/wlc-gloss.tsv` (columns: morphId, Hebrew, English, Chinese).
* **`gloss`:** applied from `sources/biblicalhumanities/sil-hebrew-annotations/sil-gloss-mapping.tsv` (`macula_id`, `gloss`) by `pipelines/apply-sil-glosses`. Multi-word glosses are joined with dots (`he.created`). It is present on every `<m>`.

## SDBH / MARBLE: senses and domains

The [Semantic Dictionary of Biblical Hebrew](https://semanticdictionary.org/) (UBS, now presented as MARBLE at marble.bible) sorts each sense of a word into **lexical** domains, which describe what the word is, and **contextual** domains, which describe the setting it is used in.

* **`SDBH`:** a 15-digit id for the SDBH entry and sense (`001156001002000` for בָּרָא in Gen 1:1).
* **`LexDomain`:** a hierarchical lexical domain path made of 3-digit segments. `002002002005` reads `002` Events › `002002` Position › `002002002` Existence › `002002002005` Exist. The labels (412 codes) are in `sources/MARBLE/SDBH/domain-label-mapping-1.json`.
* **`CoreDomain` / `ContextualDomain`:** space-separated 3-digit contextual-domain codes (`028 055` = Childbirth, Exile). The labels (235 codes) are in `domain-label-mapping-2.json`. That file also defines 6-digit subdomain codes such as `006001` Agriculture › Authority, but the current nodes use only 3-digit codes.
* `sources/MARBLE/SDBH/macula-marble-domains.xml` maps each MACULA `maculaId` to its `SDBH`, `LexDomain`, `CoreDomain`, `ContextualDomain`, and `marbleId` (214,988 rows). This file is where those attributes come from.
* `sources/MARBLE/SDBH/sdbh-senses.xml` holds MARBLE's own word-to-sense list in readable form, keyed by MARBLE id: `<sense>SDBH:בָּרָא:000001:Exist</sense>`, which is lemma, sense index, and domain label.
* `mappings/` holds the corrected 2024 MACULA ↔ MARBLE alignment, along with the MARBLE ids that have no MACULA counterpart (Kethiv/Qere, subsumed articles). See `mappings/README.md`.

About 245k of the 476k morphemes have SDBH data. Function words and prefixes generally don't.

## `SenseNumber`

This is a tentative, data-driven clustering of the occurrences of each word into senses. It is **token-based**: every occurrence gets a sense index. A dictionary, by contrast, only lists the senses each word has. A word with three senses has occurrences numbered 1, 2, and 3. The PDF says `0` marks function words and some high-frequency words, such as היה "to be", where no clustering was tried. In the current data those words simply have no `SenseNumber` attribute: no `0` values occur. The granularity is adjustable and was never checked by hand. The PDF suggests using it alongside a sense dictionary such as SDBH.

## LXX alignment: `Greek`, `GreekStrong`

This is a tentative automatic alignment to the Septuagint. `Greek` holds the aligned Greek word form, and `GreekStrong` holds its NT Strong's number. Both are blank or `0` in any of these cases:

1. the Hebrew word is not translated in the LXX,
2. the alignment failed, or
3. for `GreekStrong` only, the Greek word doesn't occur in the NT, so it has no Strong's number.

It has never been checked by hand.

## `Frame`: semantic roles

These are PropBank-inspired predicate-argument annotations, placed on verbs. The value is a list of `ROLE:ids;` groups, and each group lists one or more 12-digit ids in the terminal **`morphId`** numbering, which is not always `xml:id` without the `o` (see [identifiers.md](identifiers.md#morphid-is-a-separate-numbering)):

```
Frame="A0:010010010031; A1:010010010052;010010010072;"
```

In Gen 1:1, בָּרָא *created* has A0 (agent) = אֱלֹהִים *God*, and A1 (patient) = שָּׁמַיִם *heavens* and אָרֶץ *earth*.

| Role | Meaning | Count of role groups |
|---|---|---|
| `A0` | Argument with prototypical **Agent** features | 64,264 |
| `A1` | Argument with prototypical **Patient** features | 27,924 |
| `AA` | Agent of an induced action, meaning the causer that makes A0 act (causatives) | 6,755 |
| `A2` | Further argument. It occurs in the data but the PDF doesn't define it. In PropBank, Arg2 is a verb-specific role such as recipient, instrument, or end state. | 273 |

Each id points at a morpheme inside the argument phrase, typically its nominal head. `A0:;` with no id (557 cases) is an empty agent slot. Its meaning is not documented. In lowfat and TSV the attribute is called `frame`.

## `Ref` and `SubjRef`: participant reference

* **`Ref`** (lowfat/TSV `participantref`) is set on pronouns and pronominal suffixes. Its value is the morpheme id of the nearest **nominal antecedent**. In Gen 1:27, "his" (`010010270053`) gets `Ref="010010270021"` (God). When the antecedent is a group, several space-separated ids are given (8,554 cases), for example `Ref="010020010022 010020010033"`.
* **`SubjRef`** is set on verbs whose subject is implied rather than explicit. Its value is the morpheme id of the implied subject. In Gen 1:5, וַיִּקְרָא "he called" (`010010050061`) gets `SubjRef="010010050021"` (God).

Both use ids in the terminal **`morphId`** numbering, which is not always `xml:id` without the `o` (see [identifiers.md](identifiers.md#morphid-is-a-separate-numbering)). Adding `o` gives the right `xml:id` for most of them, but not near subsumed articles. `WLC/json` has them already resolved. The PDF shows the ids in `{…}` braces, but the current data has no braces.

## Related data that is not in the trees

* `sources/Clear/synonyms/Proximity.tsv`: pairwise semantic distance between Hebrew and Greek lexemes, keyed by `StrongNumberX`-style numbers with `H`/`G`/`A` prefixes.
* `sources/door43/UTN-figures-of-speech-OT.tsv`: unfoldingWord Translation Notes rows tagged `figs-*` (figures of speech), keyed by verse and quote. They are not aligned to morpheme ids.
