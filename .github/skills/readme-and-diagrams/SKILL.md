---
name: readme-and-diagrams
description: Use when writing or reviewing README.md, Markdown documentation, Mermaid diagrams or draw.io diagrams in this repository, or when a code or infrastructure change may have made them stale.
---

# README and diagrams

## Steps

1. Find what changed (`git diff main...HEAD`) and which documents and diagrams
   describe it.
2. Edit the README using the [skeleton](templates/README.md) and the
   [README rules](references/standard-readme.md), applying direct prose from the
   [Microsoft Writing Style Guide](https://learn.microsoft.com/style-guide/welcome)
   and [Learn Contributor Guide](https://learn.microsoft.com/contribute).
3. Choose a diagram type: [Mermaid](references/mermaid.md) for sequences,
   states and small flows, or [draw.io](references/drawio.md) for cloud
   topology, paired with numbered workflow steps per
   [Azure Architecture Center](https://github.com/MicrosoftDocs/architecture-center)
   and concise alt text (150 characters or fewer, without "Image of" prefixes)
   per [Microsoft art guidelines](https://learn.microsoft.com/style-guide/art).
4. Check from the repository root:

   ```sh
   python scripts/check_readme.py
   python scripts/check_links.py
   npx --yes markdownlint-cli2@0.24.2 "**/*.md" "!.claude/**" "!CLAUDE.md" "!node_modules/**" "!.venv/**"
   bash .github/skills/readme-and-diagrams/scripts/check_diagrams.sh
   ```

   The diagram script needs `mmdc` (`@mermaid-js/mermaid-cli`) and `xmllint`.
5. Report what you changed and any check you could not run.

Never run `markdownlint-cli2 --fix` without reading the diff: it can delete link
definitions that citations need.
