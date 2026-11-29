import json
import os
import unicodedata
from functools import lru_cache

import pytest
from jsonschema import Draft202012Validator
from lxml import etree

from test import __json_files__, __nodes_files__, json_schema_path

XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
CGJ = "͏"


@lru_cache(maxsize=1)
def validator():
    with open(json_schema_path, encoding="utf-8") as f:
        schema = json.load(f)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def load(json_file):
    with open(json_file, encoding="utf-8") as f:
        return json.load(f)


def iter_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from iter_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from iter_strings(v)


def tree_word_ids(node):
    if "words" in node:
        yield from node["words"]
    else:
        for child in node["children"]:
            yield from tree_word_ids(child)


@lru_cache(maxsize=1)
def all_word_ids():
    ids = set()
    for json_file in __json_files__:
        for verse in load(json_file)["verses"]:
            ids.update(w["id"] for w in verse["words"])
    return ids


def test_schema_is_valid():
    validator()


@pytest.mark.parametrize("json_file", __json_files__)
def test_file_exists(json_file):
    assert os.path.getsize(json_file) > 0


@pytest.mark.parametrize("json_file", __json_files__)
def test_file_matches_schema(json_file):
    errors = list(validator().iter_errors(load(json_file)))
    assert not errors, "\n".join(
        f"{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in errors[:10]
    )


@pytest.mark.parametrize("json_file", __json_files__)
def test_text_is_nfc_without_cgj(json_file):
    for s in iter_strings(load(json_file)):
        assert CGJ not in s
        assert unicodedata.is_normalized("NFC", s), s


@pytest.mark.parametrize(
    "json_file,nodes_file", list(zip(__json_files__, __nodes_files__))
)
def test_matches_nodes(json_file, nodes_file):
    """Same verses, and the same morphemes with the same text, as the nodes file."""
    chapter = load(json_file)
    nodes = etree.parse(nodes_file)

    assert [v["id"] for v in chapter["verses"]] == nodes.xpath("//Sentence/@verse")

    expected = {m.get(XML_ID): m.text or "" for m in nodes.iter("m")}
    actual = {w["id"]: w["text"] for v in chapter["verses"] for w in v["words"]}
    assert actual == expected


@pytest.mark.parametrize("json_file", __json_files__)
def test_words_are_in_text_order_and_match_tree(json_file):
    for verse in load(json_file)["verses"]:
        ids = [w["id"] for w in verse["words"]]
        assert ids == sorted(ids)
        assert sorted(tree_word_ids(verse["tree"])) == ids
        assert verse["text"] == "".join(
            w["text"] + w.get("after", "") for w in verse["words"]
        )


@pytest.mark.parametrize("json_file", __json_files__)
def test_references_resolve(json_file):
    known = all_word_ids()
    for verse in load(json_file)["verses"]:
        for word in verse["words"]:
            targets = list(word.get("participantRef", []))
            targets += word.get("subjRef", [])
            targets += word.get("compound", {}).get("words", [])
            for group in word.get("frame", []):
                targets += group["words"]
            missing = [t for t in targets if t not in known]
            assert not missing, f"{word['id']} -> {missing}"


@pytest.mark.parametrize("json_file", __json_files__)
def test_head_indexes_a_child(json_file):
    def walk(node):
        if "children" in node:
            assert node["head"] < len(node["children"])
            for child in node["children"]:
                walk(child)

    for verse in load(json_file)["verses"]:
        walk(verse["tree"])


def test_number_of_json_words():
    assert len(all_word_ids()) == 475911
