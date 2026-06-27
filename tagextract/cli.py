"""``tagextract`` CLI — pull tag content out of LLM output from the shell.

    cat reply.txt | tagextract answer        # → each <answer> block, blank-separated
    tagextract answer reply.txt --first      # → just the first <answer>
    some-llm | tagextract result --partial   # → include a trailing unclosed <result>
    cat reply.txt | tagextract --strip       # → text with all tag markers removed
    cat reply.txt | tagextract --remove thinking   # → drop <thinking>...</thinking>
"""

from __future__ import annotations

import argparse
import sys

from .extract import extract, first
from .strip import remove, strip_tags


def _read(path) -> str:
    return open(path, encoding="utf-8").read() if path else sys.stdin.read()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="tagextract",
        description="Extract content from the XML-ish tags LLMs emit (stdlib only).",
    )
    p.add_argument("tag", nargs="?", help="tag name to extract")
    p.add_argument("file", nargs="?", help="input file (default: stdin)")
    p.add_argument("--first", action="store_true",
                   help="print only the first match")
    p.add_argument("--partial", action="store_true",
                   help="also capture a trailing unclosed tag (mid-stream)")
    p.add_argument("--strip", action="store_true",
                   help="print the text with all tag delimiters removed")
    p.add_argument("--remove", metavar="TAG",
                   help="print the text with this tag and its content removed")
    a = p.parse_args(argv)

    try:
        # --strip / --remove operate on the whole text; the lone positional, if
        # any, is then the input file rather than a tag to extract.
        if a.strip:
            print(strip_tags(_read(a.file or a.tag)))
            return 0
        if a.remove:
            print(remove(_read(a.file or a.tag), a.remove))
            return 0

        if not a.tag:
            p.error("a TAG is required (or use --strip / --remove)")
        text = _read(a.file)

        if a.first:
            val = first(text, a.tag, partial=a.partial)
            if val is None:
                sys.stderr.write("tagextract: no <%s> found\n" % a.tag)
                return 1
            print(val)
        else:
            vals = extract(text, a.tag, partial=a.partial)
            if not vals:
                sys.stderr.write("tagextract: no <%s> found\n" % a.tag)
                return 1
            print("\n\n".join(vals))
    except OSError as e:  # CLI boundary — file not found etc.
        sys.stderr.write("tagextract: %s\n" % e)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
