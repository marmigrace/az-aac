# Repository instructions

Public-safe Azure architecture guidance, Terraform examples and policy-as-code
controls. [AGENTS.md](../AGENTS.md) is the full rule set. Follow it.

Before changing a README, diagram, skill, agent, prompt, instruction file or
workflow, read the
[authoring standards](../docs/standards/authoring-standards.md).

## Layout

- `architecture/`: guidance, registers, guardrails and Azure architecture diagrams.
- `infra/`: Terraform modules and examples, and policy-as-code.
- `scripts/`: repository validators and their tests.
- `docs/diagrams/`: README and repository overview diagrams (`.drawio.svg` and `.excalidraw`).

## Conventions

- Plain Australian English. Organisation neutral: region, names, targets and
  approvals are adopter inputs.
- Terraform with pinned Azure Verified Modules where one fits.
- Cite Microsoft Learn for Azure claims. Mark what is unverified.
- Make small changes and run the narrowest relevant check.

## Security boundaries

- Never add credentials, tenant or subscription identifiers, private addresses
  or organisation-specific names.
- Never deploy to Azure or weaken a guardrail to make a check pass.

## Specialists

- [docs-architect](agents/docs-architect.agent.md) writes the README and
  diagrams.
- [docs-reviewer](agents/docs-reviewer.agent.md) reviews pull requests and
  changes nothing.
- [readme-and-diagrams skill](skills/readme-and-diagrams/SKILL.md) holds the
  documentation standard.
