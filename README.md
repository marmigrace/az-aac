# Azure Architecture as Code

`azure-aac` is a public collection of Azure architecture guidance, reusable
Terraform examples, and policy-as-code controls. It is being built in phases;
content and validation tooling will be added progressively.

## Principles

- Use Terraform with the `azurerm` provider for infrastructure examples.
- Keep modules flat and grouped by Azure technical domain. Compose modules
  across domains only in the reference landing zone.
- Keep architecture guardrails traceable to shift-left checks and runtime
  Azure Policy.
- Use public-safe examples only. Do not add credentials, tenant or subscription
  identifiers, private addresses, or organisation-specific details.
- Write in plain Australian English and verify Azure product claims against
  primary Microsoft Learn documentation.

## Repository map

- `architecture/` — foundations, reference architectures, patterns, ADRs,
  selection guidance, capability registers, guardrails, and diagrams.
- `infra/terraform/modules/` — reusable service modules grouped by domain.
- `infra/terraform/environments/reference-landing-zone/` — cross-domain
  reference composition.
- `infra/policy-as-code/` — Checkov, OPA, and Azure Policy controls.
- `.claude/` — project agents, skills, and shared Claude Code settings.
- `schemas/`, `scripts/`, and `.github/workflows/` — validation and automation,
  to be added in later phases.

## Project guidance

Read [AGENTS.md](AGENTS.md) for repository-wide authoring and engineering
requirements. [CLAUDE.md](CLAUDE.md) describes Claude Code project commands and
role-specific delegation.

The validation commands in `CLAUDE.md` become available as their scripts,
workflows, and infrastructure are added. Check each command's dependencies and
scope before running it.

## Status

This repository is under active scaffolding. Examples are not a substitute for
service-specific design, security review, operational readiness, or validation
in your own Azure environment.

## Licence

This project is released under the [MIT Licence](LICENSE).
