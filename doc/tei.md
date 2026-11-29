# `WLC/tei` — reading-text edition

`WLC/tei` holds one file per book (`01-genesis.xml` … `39-malachi.xml`): a plain running text with no syntax or annotations. Its words and morphemes are tied to MACULA ids, so annotations can be joined back on. It was built for Clear's "Symphony" front end, which processes the `m` elements separately (per a comment in `pipelines/tei-transform/main.py`).

```xml
<?xml-stylesheet type="text/css" href="wlc-tei.css"?>
<div type="book" ref="GEN" canonical="true">
  <title type="main">בראשית</title>
  <chapter ref="GEN 1" n="1">
    <verse ref="GEN 1:1"><milestone unit="verse" ref="GEN 1:1" n="1"/>
      <w ref="GEN 1:1!1"><m xml:id="o010010010011" ref="GEN 1:1!1">בְּ</m><m xml:id="o010010010012" ref="GEN 1:1!1">רֵאשִׁ֖ית</m></w> …
    </verse>
    …
    <samekh>ס</samekh>   <!-- setumah (closed paragraph) -->
    <pe>פ</pe>           <!-- petuchah (open paragraph) -->
```

## How it is built

`pipelines/tei-transform/main.py`:

1. reads book structure from `sources/tanach.us/xml/*.xml`: book name, chapters, verses, and where the paragraph markers fall. `--fetch` downloads these files again from `https://tanach.us/Books/` first.
2. reads the morphemes from **`WLC/tsv/macula-hebrew.tsv`** and groups them by verse and then by word (`ref`).
3. writes `<w ref>` with child `<m xml:id ref>`. The `m` text is `text` + `after`, with outer whitespace trimmed. A space between words becomes the `w` tail. Paseq `׀` is surrounded by spaces.
4. moves a final ס/פ found in `after` into a separate `<samekh>`/`<pe>` element, after asserting that Tanach.us has the marker at that point.

The text therefore comes from MACULA (NFC, Qere preferred where MACULA follows the Qere), not from Tanach.us. Kethiv/Qere pairs (`<k>`/`<q>`) and Tanach.us notes are **not** carried into the output.

Because the build depends on the TSV, regenerate the TSV first, and make sure Git LFS has pulled the real file (see [tsv.md](tsv.md#git-lfs)).
