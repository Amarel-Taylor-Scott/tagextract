"""Pull content out of the XML-ish tags an LLM emits — depth-aware, no parser.

The model writes ``<answer>...</answer>``, ``<thinking>...</thinking>`` or a
half-finished ``<result>...`` in the middle of prose and markup that a real XML
parser would choke on. So we don't parse XML: we scan for the specific tag's
open/close tokens and walk them with a depth counter, so a *nested* same-name
pair is folded into its outer content and an *unclosed* final tag can be read
to end-of-text mid-stream.
"""

from __future__ import annotations

import re

# Discover the distinct tag names present anywhere in the text (open, close, or
# self-closing). Used by ``extract_all``.
_NAME_RE = re.compile(r"</?([A-Za-z_][\w:.-]*)(?:\s[^>]*)?/?>")


def _token_re(tag: str) -> re.Pattern:
    """Match an opening ``<tag ...>`` or closing ``</tag>`` for one tag name.

    Attributes are allowed and ignored; matching is case-insensitive. The tag
    name is bounded so ``answer`` never matches ``<answers>`` — an opener ends
    in either ``>`` or whitespace, never another name char.
    """
    esc = re.escape(tag)
    return re.compile(
        r"(?P<open><" + esc + r"(?:\s[^>]*)?>)|(?P<close></" + esc + r"\s*>)",
        re.IGNORECASE,
    )


def _scan(text: str, tag: str, *, partial: bool = False):
    """Yield ``(outer_start, inner_start, inner_end, outer_end)`` per tag pair.

    ``outer_*`` bound the whole ``<tag>...</tag>`` span; ``inner_*`` bound just
    the content. Nested same-name tags are absorbed into the outer pair via
    depth counting, so each top-level pair is yielded exactly once. With
    ``partial`` a trailing unclosed tag is yielded with its content running to
    end-of-text; without it, an unclosed tag is ignored.
    """
    depth = 0
    outer_start = inner_start = 0
    for m in _token_re(tag).finditer(text):
        if m.group("open") is not None:
            if depth == 0:
                outer_start = m.start()
                inner_start = m.end()
            depth += 1
        else:  # a closing tag
            if depth > 0:
                depth -= 1
                if depth == 0:
                    yield (outer_start, inner_start, m.start(), m.end())
    if depth > 0 and partial:
        n = len(text)
        yield (outer_start, inner_start, n, n)


def extract(text: str, tag: str, *, partial: bool = False) -> list[str]:
    """Return the (stripped) inner content of every ``<tag ...>...</tag>``.

    Attributes are ignored and the tag name matches case-insensitively. Inner
    whitespace is preserved; only the leading/trailing whitespace of each result
    is stripped. Nested same-name tags yield the outer content once, including
    the nested markup. With ``partial=True`` a final unclosed ``<tag ...>`` is
    captured up to end-of-text (handy on a streaming reply).
    """
    return [text[a:b].strip() for _, a, b, _ in _scan(text, tag, partial=partial)]


def first(text: str, tag: str, default=None, *, partial: bool = False):
    """Return the first ``<tag>`` content, or ``default`` if there is none."""
    for _, a, b, _ in _scan(text, tag, partial=partial):
        return text[a:b].strip()
    return default


def extract_all(text: str) -> dict[str, list[str]]:
    """Map every tag name present to the list of its extracted contents.

    Names are matched case-insensitively and keyed in lowercase, in order of
    first appearance. Names with no complete ``<tag>...</tag>`` pair are omitted.
    """
    out: dict[str, list[str]] = {}
    seen: set[str] = set()
    for m in _NAME_RE.finditer(text):
        name = m.group(1).lower()
        if name in seen:
            continue
        seen.add(name)
        vals = extract(text, name)
        if vals:
            out[name] = vals
    return out
