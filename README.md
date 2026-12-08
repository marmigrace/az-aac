# Azure Architecture as Code

[![Validate](https://github.com/marmigrace/azure-aac/actions/workflows/validate.yml/badge.svg)](https://github.com/marmigrace/azure-aac/actions/workflows/validate.yml)
[![Docs lint](https://github.com/marmigrace/azure-aac/actions/workflows/docs-lint.yml/badge.svg)](https://github.com/marmigrace/azure-aac/actions/workflows/docs-lint.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

Azure architecture guidance, Terraform examples and policy-as-code controls that any organisation can reuse.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Install](#install)
- [Usage](#usage)
- [Repository Structure](#repository-structure)
- [Testing](#testing)
- [Contributing](#contributing)
- [Security](#security)
- [Licence](#licence)

## Overview

New here? Read [Start here](START-HERE.md). [Coverage](COVERAGE.md) shows what
exists for each Azure resource.

- A [resource standard](architecture/standards/README.md) says what a resource
  must have.
- A [reference architecture](architecture/reference-architectures/README.md)
  explains how the platform works.
- A [pattern](architecture/pattern-catalogue.md) is one configuration to build,
  with Terraform where it exists.
- A [decision record](architecture/standards/decisions/README.md) explains why a debatable
  choice was made.

A standard is the minimum. A pattern adds design choices to it, so one resource
can have several patterns.
[How they fit together](START-HERE.md#how-standards-and-patterns-fit-together).
A script finds missing lines, but not yet in every pattern.

![Repository overview: requirements lead through decisions, reference architectures and patterns to Terraform modules, which guardrail policies check and runbooks operate](docs/diagrams/repository-overview.drawio.svg)

Principles:

- Use Terraform. Prefer pinned Azure Verified Modules (often `azapi`); use
  `azurerm` for resources written here.
- Keep modules flat and grouped by Azure technical domain. Compose modules
  across domains only in the reference landing zone.
- Keep architecture guardrails traceable to shift-left checks and runtime
  Azure Policy.
- Write in plain Australian English and verify Azure product claims against
  primary Microsoft Learn documentation.

Each [resource standard](architecture/standards/README.md) line says what sets
and checks it, or that nothing does, and may link the test or runbook behind it. `architecture/standards/all-resources/coverage.yaml` states what
each automated control does and does not check. `sources_checked` in a document's
front matter is the date its cited sources were checked; it is not approval.

The repository is being built in phases. Examples have not been verified end to
end and are not a substitute for service-specific design, security review,
operational readiness or validation in your own Azure environment.

## Prerequisites

- Git and Python 3.12.
- Terraform and OPA for infrastructure and policy checks.
- Your own Azure subscription only if you deploy an example.

## Install

```sh
git clone https://github.com/marmigrace/azure-aac.git
cd azure-aac
pip install -r scripts/requirements.txt
```

## Usage

Pick a service in [Coverage](COVERAGE.md), then read its reference architecture
and pattern. Check the [resource standard](architecture/standards/README.md),
where one is written. To try a Terraform example without touching Azure:

```sh
cd infra/terraform/examples/key-vault
terraform init -backend=false
terraform test
```

## Repository Structure

- `architecture/` — foundations,
  [resource standards](architecture/standards/README.md) (`standards/`),
  reference architectures, [patterns](architecture/patterns/README.md), ADRs, selection guidance,
  registers, guardrails, runbooks and
  [diagrams](architecture/diagrams/README.md).
- `docs/` — [authoring standards](docs/standards/authoring-standards.md) and
  editable draw.io diagrams.
- `infra/terraform/` — modules by domain, examples and the reference landing
  zone.
- `infra/policy-as-code/` — Checkov, OPA and Azure Policy controls.
- `template/` and [`icons/`](icons/README.md) — document templates and diagram
  icons.
- `schemas/`, `scripts/` and `.github/` — register schemas, validators,
  workflows and assistant guidance.
- `.claude/` — project agents, skills and shared Claude Code settings.

## Testing

```sh
python scripts/validate_docs.py
python scripts/check_links.py
python scripts/check_readme.py
python -m pytest -q scripts/tests infra/policy-as-code
```

[CLAUDE.md](CLAUDE.md) lists every validation command. `tflint` and `conftest`
are not part of pull request checks.

## Contributing

Pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and
[AGENTS.md](AGENTS.md) first.

## Security

Report a vulnerability as described in [SECURITY.md](SECURITY.md). Never add
credentials, tenant or subscription identifiers, private addresses or
organisation-specific details.

## Licence

This project's original material is released under the [MIT Licence](LICENSE).
Microsoft icons are subject to their own limited-use terms; see the
[icon catalogue](icons/README.md).
