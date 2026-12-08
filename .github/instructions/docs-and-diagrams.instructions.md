---
applyTo: "**/*.md,docs/diagrams/**"
---

# Documentation and diagrams

Follow the [readme-and-diagrams skill](../skills/readme-and-diagrams/SKILL.md).

- Write plain Australian English for the intended reader.
- Update diagrams in the same change as the code, infrastructure, interface or
  data flow they show.
- Use inline Mermaid for sequences, states and flows under 25 nodes. Quote
  labels with spaces or special characters. No hard-coded colours.
- Use `.drawio.svg` in `docs/diagrams/` for cloud and multi-boundary
  topologies, with descriptive alt text.
- Never write a source list as `- [KEY]: text`. Markdown reads it as a link
  definition and the citation breaks.
