# Azure Architecture as Code

`azure-aac` is a public collection of Azure architecture guidance, reusable
Terraform examples, and policy-as-code controls. It is being built in phases;
content and validation tooling will be added progressively.

## Principles

- Use Terraform. Prefer pinned Azure Verified Modules (often `azapi`); use
  `azurerm` for resources written here.
- Keep modules flat and grouped by Azure technical domain. Compose modules
  across domains only in the reference landing zone.
- Keep architecture guardrails traceable to shift-left checks and runtime
  Azure Policy.
- Use public-safe examples only. Do not add credentials, tenant or subscription
  identifiers, private addresses, or organisation-specific details.
- Write in plain Australian English and verify Azure product claims against
  primary Microsoft Learn documentation.

New here? Read [Start here](START-HERE.md).

## Repository map

- `architecture/` — foundations, reference architectures, patterns, ADRs,
  selection guidance, capability registers, guardrails, and diagrams.
- [Reusable service patterns](architecture/patterns/README.md) — domain
  catalogue for selecting golden components and tracing guardrails; currently
  a planned scaffold.
- [Pattern template](template/pattern-template.md) and
  [reference architecture template](template/reference-architecture-template.md)
  — service-level pattern and technology-platform reference design guidance.
- [Diagram standard](architecture/diagrams/README.md) and
  [architecture icon catalogue](icons/README.md) — guidance and
  publisher-verified assets for architecture diagrams.
- `infra/terraform/modules/` — reusable service modules grouped by domain.
- `infra/terraform/environments/reference-landing-zone/` — cross-domain
  reference composition.
- `infra/policy-as-code/` — Checkov, OPA, and Azure Policy controls.
- `.claude/` — project agents, skills, and shared Claude Code settings.
- `schemas/`, `scripts/`, and `.github/workflows/` — register and front matter
  schemas, repository validators, pull request checks, and scheduled source
  review and ACR guidance jobs.

## Traceability

Each requirement in `architecture/requirements/` traces through selection guide,
ADR, reference architecture, pattern, Terraform, guardrail, validation and
runbook, or records the gap. `architecture/guardrails/coverage.yaml` states what
each automated control does and does not check. `sources_checked` in a document's
front matter is the date its cited sources were checked; it is not approval.

## Project guidance

Read [AGENTS.md](AGENTS.md) for repository-wide authoring and engineering
requirements. [CLAUDE.md](CLAUDE.md) describes Claude Code project commands and
role-specific delegation.

Install the validator dependencies with `pip install -r scripts/requirements.txt`.
`CLAUDE.md` lists the validation commands. Some need Terraform or OPA; `tflint`
and `conftest` are not part of pull request checks.

## Status

This repository is under active scaffolding. The Azure Container Registry and
networking work is partial and has not been verified end to end. Examples are not a substitute for
service-specific design, security review, operational readiness, or validation
in your own Azure environment.

## Licence

This project's original material is released under the [MIT Licence](LICENSE).
Microsoft icons are subject to their own limited-use terms; see the
[icon catalogue](icons/README.md).
