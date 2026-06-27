"""Drop tags from text — either the delimiters only, or a tag with its content.

``strip_tags`` peels off the ``<...>`` markers but keeps what's between them
(turn ``<b>hi</b>`` into ``hi``). ``remove`` deletes a whole ``<tag>...</tag>``
span — content and all — so you can scrub a ``<thinking>...</thinking>`` block
out of a model reply before showing it. Both are stdlib-only and tolerant of
malformed / nested tags.
"""

from __future__ import annotations

import re

from .extract import _scan

# Any tag-like token: opening, closing, or self-closing. A bare ``<`` (as in
# ``a < b``) is left alone — a real tag needs a name char right after ``<``.
_ANY_TAG_RE = re.compile(r"</?[A-Za-z_][\w:.-]*(?:\s[^>]*)?/?>")


def strip_tags(text: str, tags=None) -> str:
    """Remove tag delimiters but keep the inner content.

    With ``tags`` (a name or iterable of names) only those tags' delimiters are
    removed; otherwise every tag-like ``<...>`` token is removed.
    """
    if tags is None:
        return _ANY_TAG_RE.sub("", text)
    if isinstance(tags, str):
        tags = [tags]
    names = [re.escape(t) for t in tags]
    if not names:
        return text
    pattern = re.compile(
        r"</?(?:" + "|".join(names) + r")(?:\s[^>]*)?/?>", re.IGNORECASE
    )
    return pattern.sub("", text)


def remove(text: str, tag: str) -> str:
    """Remove every ``<tag>...</tag>`` span — content included.

    Multiple occurrences and nested same-name tags are handled: a nested pair is
    removed together with its enclosing pair. Unclosed tags are left untouched.
    """
    out: list[str] = []
    last = 0
    for outer_start, _, _, outer_end in _scan(text, tag):
        out.append(text[last:outer_start])
        last = outer_end
    out.append(text[last:])
    return "".join(out)
