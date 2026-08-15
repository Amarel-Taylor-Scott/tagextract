"""UNG node adapters for tagextract — pure, JSON-in/JSON-out wrappers.

Each function wraps a documented tagextract API with JSON-serializable inputs
and outputs only (dict/list/str/int/float/bool/None). Single-output nodes
return the output value directly. No I/O, no network, no filesystem access.
"""

from __future__ import annotations

from typing import Any, Optional

from .extract import extract as _extract, extract_all as _extract_all, first as _first
from .strip import remove as _remove, strip_tags as _strip_tags


def extract_tag(text: str, tag: str, partial: bool = False) -> list:
    """Return every <tag>...</tag> inner content (stripped) found in the text."""
    return _extract(text, tag, partial=partial)


def first_tag(text: str, tag: str, default: Any = None,
              partial: bool = False) -> Any:
    """Return the first <tag>...</tag> inner content, or the default value."""
    return _first(text, tag, default=default, partial=partial)


def extract_all_tags(text: str) -> dict:
    """Return {tag_name: [contents, ...]} for every tag present in the text."""
    return _extract_all(text)


def strip_tag_markers(text: str, tags: Optional[list] = None) -> str:
    """Drop tag delimiters (all tags, or only the listed ones), keep content."""
    return _strip_tags(text, tags=tags)


def remove_tag(text: str, tag: str) -> str:
    """Drop a tag and its entire content from the text."""
    return _remove(text, tag)


_TAGS = ["license.mit", "runtime.python", "dependency-free"]

NODES = [
    {
        "fn": extract_tag,
        "id": "amarel.tagextract.extract",
        "capabilities": ["text.extract-tag"],
        "summary": "Extract every <tag>...</tag> inner content from LLM output, "
                   "tolerating attributes, case, nesting, and prose around it.",
        "inputs": [
            {"name": "text", "type_id": "amarel.types.text",
             "description": "Raw LLM output containing XML-ish tags."},
        ],
        "outputs": [
            {"name": "contents", "type_id": "amarel.types.text-list",
             "description": "Each matched tag's inner content, stripped."},
        ],
        "parameters": [
            {"name": "tag", "value_type": "string", "default": None,
             "required": True},
            {"name": "partial", "value_type": "boolean", "default": False,
             "required": False, "choices": [True, False]},
        ],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": first_tag,
        "id": "amarel.tagextract.first",
        "capabilities": ["text.extract-tag"],
        "summary": "Extract the first <tag>...</tag> inner content, or return "
                   "a fallback value when the tag is absent.",
        "inputs": [
            {"name": "text", "type_id": "amarel.types.text",
             "description": "Raw LLM output containing XML-ish tags."},
            {"name": "default", "type_id": "amarel.types.json-value",
             "description": "Fallback returned when the tag is not found."},
        ],
        "outputs": [
            {"name": "content", "type_id": "amarel.types.json-value",
             "description": "First matched inner content, or the fallback."},
        ],
        "parameters": [
            {"name": "tag", "value_type": "string", "default": None,
             "required": True},
            {"name": "partial", "value_type": "boolean", "default": False,
             "required": False, "choices": [True, False]},
        ],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": extract_all_tags,
        "id": "amarel.tagextract.extract-all",
        "capabilities": ["text.extract-tag"],
        "summary": "Map every tag present in the text to the list of its inner "
                   "contents.",
        "inputs": [
            {"name": "text", "type_id": "amarel.types.text",
             "description": "Raw LLM output containing XML-ish tags."},
        ],
        "outputs": [
            {"name": "by_tag", "type_id": "amarel.types.json-value",
             "description": "{tag_name: [contents, ...]} for every tag found."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": strip_tag_markers,
        "id": "amarel.tagextract.strip-tags",
        "capabilities": ["text.strip-tags"],
        "summary": "Remove tag delimiters (all tags, or only the listed ones) "
                   "while keeping the inner content.",
        "inputs": [
            {"name": "text", "type_id": "amarel.types.text",
             "description": "Text with XML-ish tag markers."},
            {"name": "tags", "type_id": "amarel.types.text-list",
             "description": "Tag names to strip, or null for every tag."},
        ],
        "outputs": [
            {"name": "stripped", "type_id": "amarel.types.text",
             "description": "The text with tag delimiters removed."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": remove_tag,
        "id": "amarel.tagextract.remove",
        "capabilities": ["text.remove-tag"],
        "summary": "Drop a tag and its entire content (e.g. strip <thinking> "
                   "blocks before showing an answer).",
        "inputs": [
            {"name": "text", "type_id": "amarel.types.text",
             "description": "Text containing the tag to remove."},
        ],
        "outputs": [
            {"name": "cleaned", "type_id": "amarel.types.text",
             "description": "The text with the tag and its content removed."},
        ],
        "parameters": [
            {"name": "tag", "value_type": "string", "default": None,
             "required": True},
        ],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
]
