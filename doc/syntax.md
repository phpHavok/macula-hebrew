# Syntactic analysis

This page condenses sections 2–4 of the [2022 treebank documentation PDF](MACULA%20Hebrew%20Treebank%20for%20Open%20Scriptures%20Hebrew%20Bible.pdf) and checks them against the current data. The PDF has 45 worked examples, all from Genesis, and is still the best place to see each construction drawn as a tree.

## Design principles

* **Eclectic and theory-neutral.** The structures are chosen from the common ground of linguistic theories, not from one framework. They are kept close to MACULA Greek so the two testaments can be compared.
* **Three levels.** Word level (part of speech), phrase level (constituency), and clause level. The clause level uses a dependency-like flat list of functions (`S`, `V`, `O`, …) under a `CL` node.
* **Verse-based.** Each `<Sentence>` is one verse. Clauses are not connected across verses, and direct speech is left unconnected to the clause that introduces it.
* **Promotion chains.** Every word is promoted through non-branching nodes: word → phrase → clause function. For example `verb` → `vp` (`V2VP`) → `V` (`Vp2V`), and `noun` → `np` (`N2NP`) → `S` (`Np2S`). That is why most of the tree is made of non-branching nodes and why `nodeId` needs a level digit.

## Word-level categories (terminal `Cat`)

These are based on OSHB's nine parts of speech, with five extra categories split out of particles and adjectives.

| `Cat` | Meaning | Count | Notes / OSHB mapping |
|---|---|---|---|
| `noun` | noun | 145,408 | |
| `verb` | verb | 73,055 | |
| `prep` | preposition | 64,345 | |
| `cj` | conjunction | 58,223 | The PDF's table says `conj`. The data uses `cj`. |
| `pron` | pronoun | 51,864 | Includes **pronominal suffixes**. OSHB `pos="suffix"` usually appears here. |
| `art` | definite article | 31,186 | OSHB particle type *definite article* |
| `adv` | adverb | 12,661 | Broad definition, including negatives and modal words. See ADV below. |
| `om` | object marker | 10,942 | OSHB particle type *direct object marker* (אֵת) |
| `adj` | adjective | 9,801 | Demonstratives are also treated like adjectives. |
| `num` | numeral | 6,881 | OSHB adjective type *cardinal/ordinal number* |
| `rel` | relative particle | 5,999 | OSHB particle type *relative* (אֲשֶׁר) |
| `ij` | interjection | 1,949 | Also covers OSHB *exhortation* and *demonstrative* particles (הִנֵּה). The PDF says `intj`. |
| `x` | non-syntactic suffix | 1,825 | Directional he, paragogic he, paragogic nun. Not described in the PDF. |
| `ptcl` | other particle | 898 | Mostly interrogative ה. |

OSHB's affirmation, exhortation, interrogative, demonstrative, and negative particle types have no matching tree category yet. The PDF flags this for future revision. Because of this, `Cat` (the syntactic class) and `m/@pos` (the OSHB part of speech) can disagree. Use `Cat`/`class` for syntactic queries and `pos`/`type` for morphological ones.

## Phrase-level categories

| `Cat` | Meaning | Head / notes |
|---|---|---|
| `np` | nominal phrase | noun, or an adjective/pronoun used as a noun. Typically S or O. |
| `pp` | prepositional phrase | **The object of the preposition is the head** (`PrepNp`), not the preposition. See "bridges" below. |
| `vp` | verbal phrase | verb |
| `adjp` | adjectival phrase | Modifier inside an `np`. Often promoted to `np` when the noun is elided. |
| `advp` | adverbial phrase | Usually ADV. Infinitive absolutes are `advp`. |
| `nump` | numeral phrase | Not in the PDF's list. Used for numerals (`Num2Nump`, `NpNump`, `NumpNP`). |
| `relp` | relative phrase | In practice a relative clause (`relCL`, `NpRelp`) |
| `ijp` | interjectional phrase | Conflates exclamations with attention-drawing particles |
| `cjp` | conjunction phrase | **No meaningful content.** The PDF says it is "slated for removal". Read it as the bare `cj`. |
| `omp` | object-marker phrase | Same as `cjp`: read it as the bare `om` (`ObjMarker`, `OmpNP`). |

## Clause level

`CL` is a clause. Its children are clause functions, each wrapping one phrase.

| `Cat` | Function | Count | Notes |
|---|---|---|---|
| `V` | verbal | 68,437 | Head of a verbal clause. Every finite or non-finite verb is `vp` → `V`, except the infinitive absolute, which is `advp` → `ADV`. |
| `S` | subject | 57,531 | Only explicit subjects. Most subjects are implied by verb agreement. See `SubjRef` in [semantics.md](semantics.md). |
| `PP` | prepositional-phrase function | 51,708 | Used for **every** clause-level prepositional phrase, at the Groves Center's request, to keep PPs distinct from adverbs. Covers both adverbial adjuncts and complement-like uses such as indirect objects. MACULA Greek folds these into ADV. |
| `O` | object | 28,877 | Often introduced by `om` (אֵת). Infinitival and כִּי-clauses can be `O`. |
| `ADV` | adverbial | 14,558 | Adverbs, negatives (לֹא), modal words, infinitive absolutes |
| `P` | predicate | 12,247 | Non-verbal predicate of a verbless clause: noun, adjective, interrogative pronoun, or PP. |
| `O2` | second object | 932 | Covers both *person + thing* and *object + object complement*. The two are not distinguished yet. |

The PDF also lists `OC` (object complement), but it is planned only and does not occur in the data. The lowfat query recognizes `IO` and `VC`, which also do not occur.

### Clause types

* **Verbal clause:** has a `V`.
* **Nominal (verbless) clause:** has a `P` and no `V`. Hebrew has no verbal copula, so "X is Y" is `S`+`P`.
* **Verb-elided clause:** the verb is understood from a neighbouring clause. Its other constituents keep their normal labels as if the `V` were there. The PDF says these carry a clause-type attribute (`Type`/`ClType` = *Verb Elided*), but **no such attribute exists in the current nodes**. Elided objects aren't marked either.
* **Vocatives, left-dislocated NPs, and some interjections** are given their own `CL` (classified as nominal clauses for now; MACULA Greek calls these "minor clauses"). Vocative nouns also carry `Vocative="True"`.

### Clause `Rule` names encode constituent order

On a `CL` node, `Rule` is usually the order of its functions as they appear in the tree: `V-S-O`, `PP-V-S-O`, `S-P`, `P-S`, `ADV-V-PP`, and so on. Other common clause rules:

| Rule | Meaning |
|---|---|
| `V2CL`, `Np2CL`, `P2CL`, `S2CL`, `O2CL`, `ADV2CL`, `PP2CL`, `Intj2CL`, `Relp2CL` | single-constituent clause (promotion) |
| `ClCl`, `ClCl2`, `CLaCL`, `ClClCl`, … | clause complexes. `a`/`and` in a rule name means a conjunction sits between the parts. |
| `cjpCLx` | a conjunction "wrapping" a clause (subordinate or coordinate) |
| `relCL` | relative particle + clause → `relp` |
| `PrepCL` | preposition + (usually infinitive) clause, for example בְּ + infinitive construct "when …" |
| `CL2NP`, `CL2Adjp` | nominalized clause, such as a participial clause or one used as a subject or object |

## Phrase-level `Rule`s

The most frequent phrase-level rules:

| Rule | Structure | PDF § |
|---|---|---|
| `N2NP`, `V2VP`, `Adj2Adjp`, `Adv2Advp`, `Pron2NP`, `P2PP`, `Num2Nump`, `Cj2Cjp`, `Ij2Ijp` | word → phrase promotion | |
| `Np2S`, `Np2O`, `Vp2V`, `Pp2PP`, `Advp2ADV`, `Np2P`, `Pp2P`, `Np2ADV` | phrase → clause-function promotion | |
| `PrepNp` | preposition + `np` → `pp` (head = the `np`) | 3.9.2 |
| `NPofNP` | construct chain. The head (qualified) noun comes first, and English often uses "of". | 3.4.8 |
| `DetNP`, `DetAdjp`, `DetNump`, `DetVp` | Hebrew article + phrase | 3.4.3 |
| `NPDet`, `NumpDet`, `AdjpDet` | Aramaic postpositive determination. Lowfat marks these with `articular="true"`. | |
| `ObjMarker`, `OmpNP` | אֵת + `np` | 3.3.2 |
| `NpAdjp`, `NpNump` | noun + attributive adjective or numeral | 3.4.1 |
| `NpPp` (`Np-Pp`) | noun + modifying PP | 3.4.6 |
| `Np-Appos` | apposition | 3.4.7 |
| `NpRelp` | noun + relative clause | 3.4.9 |
| `QuanNP` | quantifier (כֹּל) + `np` | |
| `NpaNp`, `PPandPP`, `PpPp`, `Conj3Np`, `NPaNPaNP…` | coordination. Counting is spelled out in the name, and `a` marks a conjunction. The first conjunct is usually the head. | 3.9.1 |

The PDF notes that phrase-level modifier rules were at first just descriptive names for "these two things combined". They aren't a closed formal grammar. `mappings/lowfat-macula-hebrew.xquery` groups the rules into families: atomic, conjuncted, group, modifier, complex-clause, wrapper, apposition, and so on. That grouping is the most complete classification available.

## Heads

`Head` is the 0-based index of the head child. Conventions:

* **Bridges.** Prepositions and conjunctions, both coordinating and subordinating, are treated as function words that *bridge* their complement to the higher structure. So in `PrepNp` the `np` is the head, and in `cjpCLx` the clause is the head.
* **Coordination.** The first conjunct is arbitrarily chosen as the head.
* **Clauses.** The `V` or `P` is the core. Every other function depends on it.

## Specific constructions (PDF §3–4)

* **Infinitive construct** forms its own `CL` (`V2CL`). It can act as `S`, as `O`, or as the object of a preposition (`PrepCL`).
* **Infinitive absolute** is `advp`/`ADV` that modifies the finite verb, as in "you shall surely die". A paired verb + inf. abs. + inf. abs. is coordinated `advp`s.
* **Participles** are promoted to a clause. Attributive participles become `adjp` and attach like adjectives.
* **Demonstratives** (זֶה, אֵלֶּה) attach like adjectives (`adjp`), often with their own article.
* **Interrogative מִי** as a predicate is analyzed as `pron` in a `P`, even though OSHB parses it as an interrogative particle.
* **Ellipsis:** see "Verb-elided clause" above.
* **Direct speech** is not attached to the speech verb.

## Differences from the 2022 PDF

| PDF says | Data has |
|---|---|
| `nodeId` is 15 digits `BBCCCVVVWWWSSSL` | 16 digits, with the morpheme part digit added (see [identifiers.md](identifiers.md#nodeid-all-nodes)) |
| `n` "identical to morphId" | `n` is the `<m>` `xml:id`. It equals `o` + `morphId` except around subsumed articles (see [identifiers.md](identifiers.md#morphid-is-a-separate-numbering)). |
| Conjunction label `conj`, interjection `intj` | `cj`, `ij` |
| Seven phrase categories | `nump` also occurs, plus the vestigial `cjp`/`omp` (and a handful of `ptcl`/`rel` non-terminals) |
| `OC` function | not present |
| Clause type attribute (*Verb Elided*) | not present |
| `Ref`/`SubjRef` values in `{…}` braces | bare 12-digit ids, space-separated when there are several |
| Greek, SenseNumber, Ref, SubjRef, Frame "soon to be integrated" | integrated on terminal `Node`s |
| `Frame` roles A0, A1, AA | `A2` also occurs (273 times) |
| Multiple `Tree`s per verse possible | always exactly one |
| `Cat="x"` not described | used for directional/paragogic suffixes |
