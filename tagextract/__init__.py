"""tagextract — tolerantly pull content out of the XML-ish tags LLMs emit.

Stdlib only. Robust to attributes, case, malformed / unclosed tags, and nested
same-name tags — without an XML parser (which chokes on the surrounding prose
and markup). ``extract()`` gets you the ``<answer>`` content anyway.
"""

from __future__ import annotations

from .extract import extract, extract_all, first
from .strip import remove, strip_tags

__all__ = ["extract", "first", "extract_all", "strip_tags", "remove"]
__version__ = "0.1.0"
