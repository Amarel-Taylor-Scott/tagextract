# Attribution and Prior Art

`tagextract` is a clean-room, stdlib-only Python implementation of tolerant, linear-time balanced-tag scanning for mixed prose/markup LLM outputs:

1. **Balanced-Delimiter Linear Scanning**: Classic single-pass stack/depth-counter lexical scanning (Aho, Lam, Sethi, and Ullman, *Compilers: Principles, Techniques, and Tools*) avoiding catastrophic regular-expression backtracking and strict XML-document failure modes.
2. **Error-Tolerant Markup Parsing**: Informed by tolerant HTML/fragment parsing conventions (WHATWG HTML tokenization & streaming partial-token capture) adapted for lightweight `<thinking>` / `<answer>` / `<tool_call>` LLM output wrappers.

## Related Open-Source Tools

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) (MIT): Multi-Silo Org Brain workspace generator with bi-temporal episode ingestion and 0-100 analog scoring.
- [Teleion Labs](https://teleionlabs.com/): Free hosted remote MCP Org Brain.

No external library code is vendored in this repository. All source code is MIT-licensed.
