"""Offline tests — messy real-world LLM tag output, deterministic, no network."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tagextract import extract, first, extract_all, strip_tags, remove  # noqa: E402


def test_extract_single():
    assert extract("<answer>  42  </answer>", "answer") == ["42"]


def test_extract_multiple():
    text = "<answer>one</answer> noise <answer>two</answer>"
    assert extract(text, "answer") == ["one", "two"]


def test_attributes_ignored():
    assert extract('<answer key="x" n="3">hi</answer>', "answer") == ["hi"]


def test_case_insensitive():
    assert extract("<Answer>hi</answer>", "answer") == ["hi"]
    assert extract("<ANSWER>hi</ANSWER>", "answer") == ["hi"]


def test_name_boundary_not_a_prefix():
    # searching for "answer" must not match "<answers>"
    assert extract("<answers>nope</answers><answer>yes</answer>", "answer") == ["yes"]


def test_inner_whitespace_preserved():
    assert extract("<a>\n  one  two  \n</a>", "a") == ["one  two"]


def test_nested_same_tag_returns_outer_once():
    text = "<note><note>inner</note>outer</note>"
    assert extract(text, "note") == ["<note>inner</note>outer"]


def test_unclosed_partial_reads_to_eof():
    text = "prefix <result>streaming answer here"
    assert extract(text, "result", partial=True) == ["streaming answer here"]


def test_unclosed_ignored_without_partial():
    assert extract("prefix <result>streaming answer here", "result") == []


def test_partial_mixes_closed_and_trailing():
    text = "<answer>done</answer> <answer>still going"
    assert extract(text, "answer", partial=True) == ["done", "still going"]


def test_first_and_default():
    text = "<answer>one</answer><answer>two</answer>"
    assert first(text, "answer") == "one"
    assert first("no tags here", "answer") is None
    assert first("no tags here", "answer", "fallback") == "fallback"


def test_remove_drops_tag_and_content():
    assert remove("<thinking>plan</thinking>final", "thinking") == "final"


def test_remove_multiple_and_nested():
    assert remove("a<x>1</x>b<x>2</x>c", "x") == "abc"
    assert remove("<x>out<x>in</x></x>tail", "x") == "tail"


def test_strip_tags_keeps_inner_content():
    assert strip_tags("<b>hi</b> there") == "hi there"
    assert strip_tags('<answer key="x">content</answer>') == "content"


def test_strip_tags_specific_only():
    assert strip_tags("<b>hi</b> <i>x</i>", tags=["b"]) == "hi <i>x</i>"


def test_strip_tags_leaves_bare_lt_alone():
    assert strip_tags("a < b and c <d>x</d>") == "a < b and c x"


def test_extract_all_maps_names():
    text = "<a>1</a><b>2</b><a>3</a>"
    assert extract_all(text) == {"a": ["1", "3"], "b": ["2"]}


def test_extract_all_case_and_attrs():
    text = '<Answer key="1">x</answer> mid <thinking>y</thinking>'
    assert extract_all(text) == {"answer": ["x"], "thinking": ["y"]}


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("ok", fn.__name__)
    print("\n%d passed" % len(fns))
