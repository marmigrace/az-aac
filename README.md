# Azure Architecture as Code

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Azure Architecture as Code: reusable Azure architecture guidance, Terraform examples and policy-as-code controls, MIT licensed. A resource standard leads to a pattern and Terraform, shift-left checks, and Azure Policy at runtime.">
</picture>

[![Validate](https://github.com/marmigrace/azure-aac/actions/workflows/validate.yml/badge.svg)](https://github.com/marmigrace/azure-aac/actions/workflows/validate.yml)
[![Docs lint](https://github.com/marmigrace/azure-aac/actions/workflows/docs-lint.yml/badge.svg)](https://github.com/marmigrace/azure-aac/actions/workflows/docs-lint.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

**Turn architecture standards into code, so every Azure deployment is guarded by default.**

**Status:** Active. The repository is being built in phases.

*Where it's heading:* a reusable library where every Azure resource has a cited standard, a pattern, Terraform and a policy that enforces it at runtime.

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

Most Azure guidance stops at a diagram. Someone still has to decide what a "good" Key Vault looks like and write the Terraform. Then they hope nobody changes it by hand. This repository joins those steps up. Every resource standard says what must be true and a pattern shows how to build it. A check then proves it, first in the pull request and again at runtime in Azure Policy.

```mermaid
flowchart LR
    A["Resource<br/>standard"] --> B["Reference architecture<br/>and pattern"]
    B --> C["Terraform<br/>module"]
    C --> D["Shift-left checks<br/>(Checkov, OPA)"]
    D --> E(["Azure Policy<br/>at runtime"])
    classDef step fill:#E3EEF5,stroke:#2B6A8F,color:#14202B
    classDef ok fill:#E2F2EA,stroke:#2E7D5B,color:#14202B
    class A,B,C,D step
    class E ok
```

| Resources mapped | Reference architectures | Patterns | Terraform modules | Resource standards | Runbooks | Tested in Azure |
| :--------------: | :---------------------: | :------: | :---------------: | :----------------: | :------: | :-------------: |
|        73        |            73           |    12    |         6         |         11         |    6     |        0        |

<sub>Counts from the generated [Coverage](COVERAGE.md) page on 9 December 2026. Present does not mean complete, reviewed or approved.</sub>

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

- Use Terraform. Prefer pinned Azure Verified Modules (often `azapi`). Use
  `azurerm` for resources written here.
- Keep modules flat and grouped by Azure technical domain. Compose modules
  across domains only in the reference landing zone.
- Keep architecture guardrails traceable to shift-left checks and runtime
  Azure Policy.
- Write in plain Australian English and verify Azure product claims against
  primary Microsoft Learn documentation.

Each [resource standard](architecture/standards/README.md) line says what sets
and checks it, or that nothing does. It may also link the test or runbook behind it. `architecture/standards/all-resources/coverage.yaml` states what
each automated control does and does not check. `sources_checked` in a document's
front matter is the date its cited sources were checked. It is not approval.

The repository is being built in phases. Examples have not been verified end to
end and are not a substitute for service-specific design, security review,
operational readiness or validation in your own Azure environment.

### Under the hood

|  **305**   |      **43**     |     **46**    |    **8**     |
| :--------: | :-------------: | :-----------: | :----------: |
| test cases | Terraform files | Rego policies | CI workflows |

**Built with:** Terraform (AVM, azapi, azurerm), Checkov, OPA/Rego, Azure Policy, Python validators and draw.io

- Each standard line says what sets it and what checks it, in the pull request and at runtime.
- Validators for links, ADRs, plain writing, traceability, names and README structure run on every change.
- `COVERAGE.md` is built from a register by script, including an honest 0 for tested in Azure.

<sub>Counted from the repository on 9 December 2026: test cases are `def test_` functions, and other numbers are tracked files.</sub>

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

- `architecture/`: foundations,
  [resource standards](architecture/standards/README.md) (`standards/`),
  reference architectures, [patterns](architecture/patterns/README.md), ADRs, selection guidance,
  registers, guardrails, runbooks and
  [diagrams](architecture/diagrams/README.md).
- `docs/`: [authoring standards](docs/standards/authoring-standards.md) and
  editable draw.io diagrams.
- `infra/terraform/`: modules by domain, examples and the reference landing
  zone.
- `infra/policy-as-code/`: Checkov, OPA and Azure Policy controls.
- `template/` and [`icons/`](icons/README.md): document templates and diagram
  icons.
- `schemas/`, `scripts/` and `.github/`: register schemas, validators,
  workflows and assistant guidance.
- `.claude/`: project agents, skills and shared Claude Code settings.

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

Pull requests are welcome. One maintainer looks after this repository, so raise an issue first and open a pull request that closes it. Run `python scripts/check.py` before pushing. Read [CONTRIBUTING.md](CONTRIBUTING.md) and
[AGENTS.md](AGENTS.md) first.

## Security

Report a vulnerability as described in [SECURITY.md](SECURITY.md). Never add
credentials, tenant or subscription identifiers, private addresses or
organisation-specific details.

## Licence

This project's original material is released under the [MIT Licence](LICENSE).
Microsoft icons are subject to their own limited-use terms. See the
[icon catalogue](icons/README.md).

---

<p align="center"><a href="https://github.com/marmigrace"><img src="assets/readme/avatar.png" height="120" alt="Marmi's avatar, a marker caricature"></a><br><sub>Built by <a href="https://github.com/marmigrace">Marmi</a>.</sub></p>
