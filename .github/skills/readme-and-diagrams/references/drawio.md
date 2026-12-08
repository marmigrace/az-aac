# draw.io rules

Sources: [diagrams on GitHub](https://www.drawio.com/blog/diagrams-github) and
the [VS Code extension](https://github.com/hediet/vscode-drawio). Icons:
[icon catalogue](../../../../icons/README.md).

- Use for cloud architecture, vendor stencils and multi-boundary topology.
- Keep one editable `.drawio.svg` file in `docs/diagrams/`. It is both the
  source and the image.
- Embed it with alt text that says what the diagram shows.
- `.gitattributes` hides its XML in diffs, so describe the change in the pull
  request.
