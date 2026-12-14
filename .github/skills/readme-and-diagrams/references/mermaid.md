# Mermaid rules

Examples: [mermaid-templates](https://github.com/zebbern/mermaid-templates) and
[Microsoft HVE Core](https://github.com/microsoft/hve-core) syntax safety rules.
Repository diagram standard:
[architecture/diagrams](../../../../architecture/diagrams/README.md).

- Use for `sequenceDiagram`, state diagrams and component flows under 25 nodes.
- Keep node and subgraph identifiers strictly alphanumeric with underscores
  (`[A-Za-z][A-Za-z0-9_]*`), quote labels with spaces or special characters
  (`A["Key Vault (private)"]`) and avoid literal `\n` escapes in labels.
- No hex colours or custom themes, so light and dark modes both render.
- Each diagram answers one question and uses `accTitle` and `accDescr`.
