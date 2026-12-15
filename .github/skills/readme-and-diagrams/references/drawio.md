# draw.io rules

Sources: [diagrams on GitHub](https://www.drawio.com/blog/diagrams-github),
the [VS Code extension](https://github.com/hediet/vscode-drawio) and
[Azure Well-Architected design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams).
Icons: [icon catalogue](../../../../icons/README.md),
[Azure](https://learn.microsoft.com/azure/architecture/icons),
[Microsoft Entra](https://learn.microsoft.com/entra/architecture/architecture-icons),
[Microsoft 365](https://learn.microsoft.com/microsoft-365/solutions/architecture-icons-templates),
[Microsoft Fabric](https://learn.microsoft.com/fabric/fundamentals/icons),
[Power Platform](https://learn.microsoft.com/power-platform/guidance/icons) and
[Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons).

- Use for cloud architecture, vendor stencils and multi-boundary topology.
- Draw single-headed arrows from initiator to dependency and place PaaS
  services outside subnets when reached via a private endpoint.
- Keep editable `.drawio.svg` files for README and repository overview figures
  in `docs/diagrams/` (both source and image in one file). For Azure reference
  architecture and pattern diagrams, keep editable `.drawio` and rendered
  `.drawio.svg` files in `architecture/diagrams/` per
  [the diagram standard](../../../../architecture/diagrams/README.md).
- Embed it with concise alt text (150 characters or fewer, without "Image of"
  prefixes) per
  [Microsoft art guidelines](https://learn.microsoft.com/style-guide/art) and
  pair architecture diagrams with numbered workflow steps per
  [Azure Architecture Center](https://github.com/MicrosoftDocs/architecture-center).
- `.gitattributes` hides its XML in diffs, so describe the change in the pull
  request.
