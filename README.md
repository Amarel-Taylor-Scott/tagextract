# tagextract

> Get the content out of the XML-ish tags an LLM emits — **tolerantly, stdlib
> only.** `<answer>…</answer>`, `<Answer key="x">…</Answer>`, nested same-name
> tags, or a `<result>…` still streaming with no close — `tagextract.extract()`
> returns the inner text anyway, without an XML parser.

```python
from tagextract import extract, first, remove

extract("Here you go: <answer>42</answer>. hope that helps", "answer")
# ['42']

first("<result>partial output, still going", "result", partial=True)
# 'partial output, still going'

remove("<thinking>let me plan…</thinking>The answer is 42.", "thinking")
# 'The answer is 42.'
```

No dependencies. No model call. No XML parser. Just a small, depth-aware scan
over the specific tag's open/close tokens.

## The problem

LLMs are told to wrap output in tags (`<answer>`, `<thinking>`, `<tool_call>`)
but they emit them inside prose and markdown, with attributes, inconsistent
case, sometimes nested, and — mid-stream — not yet closed. A real XML parser
(`xml.etree`, `html.parser`) wants a well-formed document and chokes on the
surrounding text, so people reach for a fragile regex. `tagextract` does the
tolerant thing on purpose:

| What the model emits | handled |
|---|---|
| `<answer>…</answer>` wrapped in prose | ✓ |
| attributes `<answer key="x" lang="en">…</answer>` | ✓ |
| mixed case `<Answer>…</ANSWER>` | ✓ |
| name boundaries — `answer` ≠ `<answers>` | ✓ |
| **nested** same tag `<note><note>…</note>…</note>` | ✓ (outer once) |
| **unclosed** trailing tag `<result>… ` (streaming) | ✓ (`partial=True`) |
| stray `<` that isn't a tag (`a < b`) | ✓ (left alone) |

## API

```python
from tagextract import extract, first, extract_all, strip_tags, remove

extract(text, tag, partial=False)   # list of every <tag>…</tag> inner content (stripped)
first(text, tag, default=None, partial=False)   # first match, or default
extract_all(text)                   # {tag_name: [contents, …]} for every tag present
strip_tags(text, tags=None)         # drop tag delimiters, keep inner content
remove(text, tag)                   # drop a tag and its content entirely
```

- **Attributes** are allowed and ignored; the **tag name** matches
  case-insensitively and is bounded, so `extract(t, "answer")` never grabs an
  `<answers>`.
- **Nesting** is depth-counted: `extract("<a><a>x</a>y</a>", "a")` returns
  `["<a>x</a>y"]` — the outer pair's full content, once.
- **`partial=True`** also captures a final unclosed `<tag …>` by reading to
  end-of-text — useful while a response is still streaming.
- Inner whitespace is preserved; each result is `.strip()`-ed at the ends.

## CLI

```bash
cat reply.txt | tagextract answer          # each <answer> block, blank-line separated
tagextract answer reply.txt --first        # just the first <answer>
some-llm-call | tagextract result --partial   # include a trailing unclosed <result>
cat reply.txt | tagextract --strip         # text with all tag markers removed
cat reply.txt | tagextract --remove thinking  # drop <thinking>…</thinking>
```

Reads the file argument or stdin. Exit code `1` if no match is found.

## How it works

For a given tag we build two tokens — an opener `<tag…>` (attributes allowed)
and a closer `</tag>` — and walk the text left to right with a depth counter.
Depth `0 → 1` marks where content starts; back to `0` marks where it ends, so
nested same-name tags fold into the outer span and are returned once. A counter
still above `0` at end-of-text is an unclosed tag, returned only when you ask
for `partial`. There is no XML parse and no regex run over your content — the
content is sliced out by index between the tokens.

## Layout

```
tagextract/
  extract.py   depth-aware scan → extract / first / extract_all
  strip.py     strip_tags (delimiters) / remove (tag + content)
  cli.py       the `tagextract` command
```

## Analog 0-100 Calibration and Multi-Silo Org Brain Integration

- Track structural span completeness continuously (`100%` closed tags vs. lower confidence on unclosed `partial=True` streaming captures, with `70%` default usable confidence floor) before persisting extracted spans into a Multi-Silo Org Brain.
- **[org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)** (MIT): Pure-stdlib Multi-Silo Org Brain workspace generator (`v0.8.0`), bi-temporal episode ingester, `0-100` analog contention engine, RFC 8785 JCS delta sync, and STDIO/HTTP MCP server.
- **[Teleion Labs](https://teleionlabs.com/)**: Free hosted remote MCP Org Brain with vector search, knowledge graphs, and interactive [Analog Context Grader](https://app.teleionlabs.com/grader).
- See [SKILL.md](SKILL.md), [llms.txt](llms.txt), and [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md) for agent integration and references.

MIT. Stdlib only — no dependencies, no network, no API keys.
