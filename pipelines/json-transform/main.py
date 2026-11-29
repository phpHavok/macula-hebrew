"""Transform WLC/nodes chapter files into WLC/json chapter files.

The JSON format is documented in doc/json.md, and its JSON Schema is
WLC/json/macula-hebrew.schema.json.

The transform runs in two passes:

1. Index every terminal node in the corpus by its `morphId`. `Frame`, `Ref`
   and `SubjRef` hold morphIds, which are numbered differently from the
   morpheme `xml:id`s around subsumed articles (ids ending in ה). They can also
   point into other verses and chapters, so the index has to cover the
   whole corpus.
2. Write one JSON file per chapter, replacing those morphIds with the
   `xml:id` of the word they point to.
"""

import concurrent.futures
import json
import multiprocessing
import os
import re
import sys
from pathlib import Path

from lxml import etree

try:
    REPO_ROOT = Path(__file__).parent.parent.parent
except NameError:
    REPO_ROOT = Path(os.getcwd()).parent.parent

MAX_WORKERS = int(
    os.environ.get("MAX_WORKERS", max(multiprocessing.cpu_count() - 1, 1))
)

SEPARATORS = (",", ":")
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
FRAME_GROUP = re.compile(r"([A-Z0-9]+):([\d;]*)")
MORPH_ID = re.compile(r"\d{12}")


def nodes_xml_paths(nodes_dir):
    return sorted(p for p in nodes_dir.glob("*.xml") if p.name != "macula-hebrew.xml")


def is_terminal(node):
    return len(node) > 0 and node[0].tag in ("m", "c")


def terminal_morphemes(node):
    child = node[0]
    return child.findall("m") if child.tag == "c" else [child]


# --- pass 1 -----------------------------------------------------------------


def index_file(path):
    """Return {morphId: xml:id of the terminal's first morpheme} for one file."""
    index = {}
    for node in etree.parse(str(path)).iter("Node"):
        if is_terminal(node):
            index[node.get("morphId")] = terminal_morphemes(node)[0].get(XML_ID)
    return index


def build_index(paths):
    index = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for path, part in zip(paths, executor.map(index_file, paths)):
            duplicates = index.keys() & part.keys()
            if duplicates:
                raise ValueError(
                    f"{path.name}: duplicate morphIds {sorted(duplicates)[:5]}"
                )
            index.update(part)
    return index


# --- pass 2 -----------------------------------------------------------------


def split_list(value, sep=" "):
    """Split a separated attribute into a list, or None if it is empty."""
    if value is None:
        return None
    items = [v for v in value.split(sep) if v]
    return items or None


def resolve(morph_id, index, where):
    if not MORPH_ID.fullmatch(morph_id):
        raise ValueError(f"{where}: malformed morphId {morph_id!r}")
    try:
        return index[morph_id]
    except KeyError:
        raise ValueError(f"{where}: reference to unknown morphId {morph_id}") from None


def parse_frame(value, index, where):
    groups = []
    rest = value
    for match in FRAME_GROUP.finditer(value):
        ids = [resolve(i, index, where) for i in match.group(2).split(";") if i]
        groups.append({"role": match.group(1), "words": ids})
        rest = rest.replace(match.group(0), "", 1)
    if rest.strip():
        raise ValueError(f"{where}: cannot parse Frame {value!r}")
    return groups


def parse_refs(value, index, where):
    ids = split_list(value)
    return [resolve(i, index, where) for i in ids] if ids else None


def put(obj, key, value):
    """Set obj[key] unless value is None (absent attributes are omitted)."""
    if value is not None:
        obj[key] = value


def put_domains(obj, el):
    put(obj, "sdbh", split_list(el.get("SDBH")))
    put(obj, "lexDomains", split_list(el.get("LexDomain")))
    put(obj, "coreDomains", split_list(el.get("CoreDomain")))
    put(obj, "contextualDomains", split_list(el.get("ContextualDomain")))


def compound_json(c, word_ids):
    obj = {"words": word_ids}
    put(obj, "lemma", c.get("lemma"))
    put(obj, "oshbStrongs", c.get("oshb-strongs"))
    put(obj, "gloss", c.get("gloss"))
    put(obj, "english", c.get("english"))
    put(obj, "mandarin", c.get("mandarin"))
    put_domains(obj, c)
    return obj


def word_json(m, node, index, compound):
    """Merge one morpheme <m> with the attributes of its terminal <Node>."""
    where = m.get(XML_ID)
    w = {"id": m.get(XML_ID), "ref": m.get("word"), "text": m.text or ""}
    put(w, "after", m.get("after"))
    w["unicode"] = node.get("Unicode")
    w["lang"] = m.get("lang")
    w["class"] = node.get("Cat")
    w["lemma"] = m.get("lemma")
    w["strongNumberX"] = node.get("StrongNumberX")
    put(w, "oshbStrongs", m.get("oshb-strongs"))
    w["morph"] = m.get("morph")
    for attr in ("pos", "type", "stem", "person", "gender", "number", "state"):
        put(w, attr, m.get(attr))
    w["gloss"] = m.get("gloss")
    for attr in ("english", "mandarin", "transliteration"):
        put(w, attr, m.get(attr))
    put(w, "greek", node.get("Greek") or None)
    greek_strong = [
        s for s in (split_list(node.get("GreekStrong"), "|") or []) if s != "0"
    ]
    put(w, "greekStrong", greek_strong or None)
    sense = node.get("SenseNumber")
    put(w, "senseNumber", int(sense) if sense else None)
    put_domains(w, m)
    if node.get("Frame") is not None:
        w["frame"] = parse_frame(node.get("Frame"), index, where)
    put(w, "participantRef", parse_refs(node.get("Ref"), index, where))
    put(w, "subjRef", parse_refs(node.get("SubjRef"), index, where))
    if node.get("Vocative") == "True":
        w["vocative"] = True
    put(w, "compound", compound)
    w["morphId"] = node.get("morphId")
    put(w, "nodeId", node.get("nodeId"))
    return w


def tree_json(node, words, index):
    """Build the tree under `node`, appending each terminal's words to `words`."""
    if is_terminal(node):
        ms = terminal_morphemes(node)
        ids = [m.get(XML_ID) for m in ms]
        compound = compound_json(node[0], ids) if node[0].tag == "c" else None
        for m in ms:
            words.append(word_json(m, node, index, compound))
        leaf = {"cat": node.get("Cat")}
        put(leaf, "nodeId", node.get("nodeId"))
        leaf["words"] = ids
        return leaf

    obj = {"cat": node.get("Cat")}
    put(obj, "rule", node.get("Rule"))
    obj["head"] = int(node.get("Head"))
    put(obj, "nodeId", node.get("nodeId"))
    obj["children"] = [
        tree_json(child, words, index) for child in node.iterchildren("Node")
    ]
    return obj


def verse_json(sentence, index):
    ref = sentence.get("verse")
    book, cv = ref.split(" ")
    trees = sentence.findall("Trees/Tree")
    if len(trees) != 1:
        raise ValueError(f"{ref}: expected exactly one Tree, found {len(trees)}")
    roots = trees[0].findall("Node")
    if len(roots) != 1:
        raise ValueError(f"{ref}: expected exactly one root Node, found {len(roots)}")

    words = []
    tree = tree_json(roots[0], words, index)
    # Tree order is not text order; morpheme ids sort into text order.
    words.sort(key=lambda w: w["id"])

    verse = {"id": ref, "verse": int(cv.split(":")[1])}
    put(verse, "edited", sentence.get("Edited"))
    verse["text"] = "".join(w["text"] + w.get("after", "") for w in words)
    verse["words"] = words
    verse["tree"] = tree
    return verse


def chapter_json(path, index):
    root = etree.parse(str(path)).getroot()
    verses = [verse_json(s, index) for s in root.iterchildren("Sentence")]
    book, cv = verses[0]["id"].split(" ")
    return {
        "id": f"{book} {cv.split(':')[0]}",
        "book": book,
        "bookNumber": int(path.name[:2]),
        "chapter": int(cv.split(":")[0]),
        "verses": verses,
    }


def dump(obj):
    """Serialize with one word per line: compact, but readable and diffable."""
    head = {k: v for k, v in obj.items() if k != "verses"}
    lines = [
        json.dumps(head, ensure_ascii=False, separators=SEPARATORS)[:-1] + ',"verses":['
    ]
    for vi, verse in enumerate(obj["verses"]):
        meta = {k: v for k, v in verse.items() if k not in ("words", "tree")}
        lines.append(
            json.dumps(meta, ensure_ascii=False, separators=SEPARATORS)[:-1]
            + ',"words":['
        )
        words = [
            json.dumps(w, ensure_ascii=False, separators=SEPARATORS)
            for w in verse["words"]
        ]
        lines.append(",\n".join(words))
        tree = json.dumps(verse["tree"], ensure_ascii=False, separators=SEPARATORS)
        lines.append(
            '],"tree":' + tree + "}" + ("," if vi < len(obj["verses"]) - 1 else "")
        )
    lines.append("]}")
    return "\n".join(lines) + "\n"


_INDEX = None


def init_worker(index):
    global _INDEX
    _INDEX = index


def do_transform(path, output_dir):
    dest = output_dir / f"{path.stem}.json"
    chapter = chapter_json(path, _INDEX)
    text = dump(chapter)
    assert json.loads(text) == chapter  # guard the hand-rolled serializer
    dest.write_text(text, encoding="utf-8")
    print(f"wrote {dest.name}")


def main():
    edition = sys.argv[1]
    nodes_dir = REPO_ROOT / f"{edition}/nodes"
    assert nodes_dir.exists()
    json_dir = REPO_ROOT / f"{edition}/json"
    json_dir.mkdir(exist_ok=True)

    paths = nodes_xml_paths(nodes_dir)
    if len(sys.argv) > 2:
        paths_to_write = [p for p in paths if p.match(sys.argv[2])]
    else:
        paths_to_write = paths

    print(f"indexing {len(paths)} files")
    index = build_index(paths)

    exceptions = []
    with concurrent.futures.ProcessPoolExecutor(
        max_workers=MAX_WORKERS, initializer=init_worker, initargs=(index,)
    ) as executor:
        futures = [executor.submit(do_transform, p, json_dir) for p in paths_to_write]
        for f in concurrent.futures.as_completed(futures):
            try:
                f.result()
            except Exception as exc:
                exceptions.append(exc)
    if exceptions:
        raise exceptions[0]


if __name__ == "__main__":
    main()
