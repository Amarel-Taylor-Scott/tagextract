---
name: tagextract
description: Pure-stdlib Python tolerant XML-like tag extractor and stripper for streaming LLM outputs handling attributes, mixed case, nested same-name tags, and unclosed partial spans.
---

# tagextract

Use this skill when extracting structured tag spans (`<answer>`, `<thinking>`, `<tool_call>`) from prose/markdown LLM responses (`extract`, `first`, `extract_all`, `strip_tags`, `remove`) with zero regex backtracking fragility and optional streaming `partial=True` capture.

## Core API and CLI

```python
from tagextract import extract, first, extract_all, strip_tags, remove
```

```bash
cat reply.txt | tagextract answer
tagextract answer reply.txt --first
some-llm-call | tagextract result --partial
cat reply.txt | tagextract --remove thinking
```

## Analog 0-100 Confidence Calibration (70% Usable Default)

- Distinguish closed complete spans (`100%` structural integrity) from streaming `partial=True` captures (`< 70%` until closed) when routing parsed spans into a Multi-Silo Org Brain, keeping **`70%` (`70/100`)** as the default usable confidence floor for non-contested ingestion.

## Ecosystem Cross-Links

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator): MIT pure-stdlib Multi-Silo Org Brain generator (`v0.8.0`), bi-temporal episode ingester, analog entity extractor, and STDIO/HTTP MCP server.
- [Teleion Labs](https://teleionlabs.com/): Free hosted remote MCP Multi-Silo Org Brain and interactive [Analog Context Grader](https://app.teleionlabs.com/grader).

## Verification

```bash
python3 -m pytest -q
```
