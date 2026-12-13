# draw.io rules

Sources: [diagrams on GitHub](https://www.drawio.com/blog/diagrams-github) and
the [VS Code extension](https://github.com/hediet/vscode-drawio). Icons:
[icon catalogue](../../../../icons/README.md).

- Use for cloud architecture, vendor stencils and multi-boundary topology.
- Keep editable `.drawio.svg` files for README and repository overview figures
  in `docs/diagrams/` (both source and image in one file). For Azure reference
  architecture and pattern diagrams, keep editable `.drawio` and rendered
  `.drawio.svg` files in `architecture/diagrams/` per
  [the diagram standard](../../../../architecture/diagrams/README.md).
- Embed it with alt text that says what the diagram shows.
- `.gitattributes` hides its XML in diffs, so describe the change in the pull
  request.
