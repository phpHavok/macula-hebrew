# Morphology (OSHB)

The morphology comes from the [Open Scriptures Hebrew Bible](https://hb.openscriptures.org) (OSHB, CC BY 4.0), and the code tables below are taken from its [Hebrew Morphology Codes](https://hb.openscriptures.org/parsing/HebrewMorphologyCodes.html) page. MACULA stores the morphology twice on each `<m>`:

* `morph`: the raw OSHB code for **this morpheme**.
* `pos`, `type`, `stem`, `person`, `gender`, `number`, `state`: the same information spelled out.

## How MACULA's `morph` differs from OSHB's

In OSHB a whole word gets one code string. The string starts with a language prefix, and its morphemes are separated by `/`. In MACULA the word is split into its morphemes, and each `<m>` carries only its own piece, with no language prefix. The language goes into `lang` instead.

| OSHB word | OSHB `lemma` / `morph` | MACULA `<m>`s (`oshb-strongs`, `morph`) |
|---|---|---|
| בְּ/רֵאשִׁית | `b/7225` / `HR/Ncfsa` | `b` `R`, then `7225` `Ncfsa` |
| בָּרָא | `1254 a` / `HVqp3ms` | `1254a` `Vqp3ms` |
| הַ/שָּׁמַיִם | `d/8064` / `HTd/Ncmpa` | `d` `Td`, then `8064` `Ncmpa` |
| וְ/אֵת | `c/853` / `HC/To` | `c` `C`, then `853` `To` |

Prefix letter codes that appear in lemmas: `b` בְּ, `k` כְּ, `l` לְ, `m` מִן, `c` וְ (conjunction), `d` הַ (article), `i` interrogative הֲ, `s` שֶׁ (relative).

## Code structure

The first letter of a morpheme code is its part of speech, and that letter decides what the positions after it mean:

| POS | Code | Positions after the POS letter |
|---|---|---|
| adjective | `A` | type, gender, number, state |
| conjunction | `C` | — |
| adverb | `D` | — |
| noun | `N` | type, gender, number, state |
| pronoun | `P` | type, person, gender, number |
| preposition | `R` | type (only `d`, when the preposition is pointed for the article) |
| suffix | `S` | type, person, gender, number |
| particle | `T` | type |
| verb | `V` | stem, type, person, gender, number, state |

An `x` placeholder means "unknown/not applicable", and it is used only when a later position needs a value. Finite verbs have person and no state. Participles have state and no person. Infinitives have neither.

## Value tables

**Verb type** (`type`, spelled out in MACULA with the Hebrew grammatical term)

| Code | OSHB | MACULA `type` |
|---|---|---|
| `p` | perfect | `qatal` |
| `q` | sequential perfect | `weqatal` |
| `i` | imperfect | `yiqtol` |
| `w` | sequential imperfect | `wayyiqtol` |
| `h` | cohortative | `cohortative` |
| `j` | jussive | `jussive` |
| `v` | imperative | `imperative` |
| `r` | participle active | `participle active` |
| `s` | participle passive | `participle passive` |
| `a` | infinitive absolute | `infinitive absolute` |
| `c` | infinitive construct | `infinitive construct` |

OSHB tells perfect from sequential perfect (`p`/`q`) by context, not by form alone.

**Hebrew verb stems:** `q` qal, `N` niphal, `p` piel, `P` pual, `h` hiphil, `H` hophal, `t` hithpael, `o` polel, `O` polal, `r` hithpolel, `m` poel, `M` poal, `k` palel, `K` pulal, `Q` qal passive, `l` pilpel, `L` polpal, `f` hithpalpel, `D` nithpael, `j` pealal, `i` pilel, `u` hothpaal, `c` tiphil, `v` hishtaphel, `w` nithpalel, `y` nithpoel, `z` hithpoel.

**Aramaic verb stems** (used when `lang="A"`): `q` peal, `Q` peil, `u` hithpeel, `p` pael, `P` ithpaal, `M` hithpaal, `a` aphel, `h` haphel, `s` saphel, `e` shaphel, `H` hophal, `i` ithpeel, `t` hishtaphel, `v` ishtaphel, `w` hithaphel, `o` polel, `z` ithpoel, `r` hithpolel, `f` hithpalpel, `b` hephal, `c` tiphel, `m` poel, `l` palpel, `L` ithpalpel, `O` ithpolel, `G` ittaphal.

The same letter means different stems in the two languages (`h` is hiphil in Hebrew and haphel in Aramaic). That's why `stem` should be read together with `lang`.

**Other types**

| POS | Code → `type` |
|---|---|
| Adjective | `a` adjective, `c` cardinal number, `g` gentilic, `o` ordinal number |
| Noun | `c` common, `g` gentilic, `p` proper (OSHB "proper name") |
| Pronoun | `d` demonstrative, `f` indefinite, `i` interrogative, `p` personal, `r` relative |
| Suffix | `d` directional he, `h` paragogic he, `n` paragogic nun, `p` pronominal |
| Particle | `a` affirmation, `d` definite article, `e` exhortation, `i` interrogative, `j` interjection, `m` demonstrative, `n` negative, `o` direct object marker, `r` relative |

**Shared features**

| Feature | Codes |
|---|---|
| person | `1` first, `2` second, `3` third |
| gender | `m` masculine, `f` feminine, `c` common (verbs), `b` both (nouns) |
| number | `s` singular, `p` plural, `d` dual |
| state | `a` absolute, `c` construct, `d` determined (Aramaic emphatic) |

## Observed values

The tables below were counted from the current nodes.

| Attribute | Distinct values (most frequent first) |
|---|---|
| `pos` | noun 145,878 · verb 73,688 · preposition 64,316 · particle 60,838 · conjunction 57,408 · suffix 47,442 · adjective 14,351 · pronoun 7,692 · adverb 4,298 |
| `type` | 33 values. The most frequent: common, pronominal, proper, definite article, qatal, wayyiqtol, yiqtol, direct object marker, … |
| `stem` | 38 values, including `unknown: v`/`u`/`c`/`z` where a code couldn't be mapped |
| `person` | third, second, first, `unknown: x` (2,676: the `x` placeholder) |

`unknown: <code>` is a literal value produced when a code letter wasn't in the expansion table. Treat it as missing data.

## Relation to syntactic categories

The terminal `Node/@Cat` (syntax) is derived from, but not identical to, `pos`/`type`:

The table below was counted from the current data. It shows the dominant `Cat` for each OSHB `pos`/`type`, with notable exceptions.

| OSHB `pos` + `type` | Tree `Cat` |
|---|---|
| particle + definite article | `art` |
| particle + direct object marker | `om` (111 as `prep`) |
| particle + relative | `rel` |
| particle + negative | `adv` (6,866 of 6,884) |
| particle + interrogative | `pron` 1,187 (מִי/מָה) · `ptcl` 888 (interrogative הֲ) · some `adv`/`ij` |
| particle + demonstrative (הִנֵּה) | `ij` 1,141 · `adv` 559 |
| particle + exhortation / interjection | `ij` |
| particle + affirmation (mostly כִּי) | `cj` 799 · `adv` 268 |
| pronoun + demonstrative | `adj` (treated as attributive) |
| adjective + cardinal/ordinal number | `num` |
| adjective + adjective | `adj` (466 `noun`, used substantivally) |
| verb + participle active | `verb` (514 `noun`, substantival participles) |
| verb + infinitive absolute | `verb` (promoted to `advp`/`ADV` in the tree) |
| suffix + pronominal | `pron` |
| suffix + directional he / paragogic he / paragogic nun | `x` |
| conjunction | `cj` |
| noun + common | `noun` (612 `adv`, for example יוֹמָם, מְאֹד) |

See [syntax.md](syntax.md#word-level-categories-terminal-cat).
