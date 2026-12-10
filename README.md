# Azure Architecture as Code

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Azure Architecture as Code: reusable Azure architecture guidance, Terraform examples and policy-as-code controls, MIT licensed. A resource standard leads to a pattern and Terraform, shift-left checks, and Azure Policy at runtime.">
</picture>

[![Validate](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml)
[![Docs lint](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml)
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

Most Azure guidance stops at a diagram. Someone still has to decide what a "good" Key Vault looks like and write the Terraform. Then they hope nobody changes it by hand. This repository joins those steps up. Every resource standard says what must be true and a pattern shows how to build it. A check then tests it, first in the pull request and again at runtime in Azure Policy once your organisation assigns the definitions.

```mermaid
flowchart LR
  subgraph guidance["Guidance: architecture/"]
    ra["Reference architecture"]
    std["Resource standard"]
    pat["Pattern"]
    gr["Guardrails for all resources"]
  end
  subgraph impl["Implementation: infra/"]
    mod["Terraform module and tests"]
    pol["Policy checks: Checkov, OPA, Azure Policy"]
  end
  subgraph ops["Operation and proof"]
    run["Runbook"]
    test["Azure test"]
  end
  ra --> std --> pat
  pat --> mod
  std --> mod
  std --> pol
  gr --> pol
  mod -->|"plan checked by"| pol
  std --> run
  mod --> test
  test -.->|"read back against"| std
```

<!-- coverage-summary:start -->
| Resources mapped | Reference architectures | Patterns | Terraform modules | Resource standards | Runbooks | Tested in Azure |
| :--------------: | :---------------------: | :------: | :---------------: | :----------------: | :------: | :-------------: |
|        74        |            73           |    15    |         9         |         15         |    10    |        0        |

<sub>Counts as of 10 December 2026, generated from [Coverage](COVERAGE.md) by `python scripts/check_resource_coverage.py --write`. Present does not mean complete, reviewed or approved. Only the Tested in Azure column comes from a recorded Azure test run.</sub>
<!-- coverage-summary:end -->

<a href="COVERAGE.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/coverage/summary-dark.svg">
    <img src="assets/coverage/summary-light.svg" width="100%" alt="Bar chart of how many resources have each layer and where the programme topics stand. See the table above for the numbers.">
  </picture>
</a>

New here? Read [How the pieces fit together](#how-the-pieces-fit-together),
then [Start here](START-HERE.md). [Coverage](COVERAGE.md) shows what exists for
each Azure resource.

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

Principles:

- Use Terraform. Prefer pinned Azure Verified Modules (often `azapi`). Use
  `azurerm` for resources written here.
- Keep modules flat and grouped by Azure technical domain. Compose modules
  across domains only in the reference landing zone.
- Keep architecture guardrails traceable to checks that run before deployment
  and to runtime Azure Policy.
- Write in plain Australian English and verify Azure product claims against
  primary Microsoft Learn documentation.

Each [resource standard](architecture/standards/README.md) line says what sets
and checks it, or that nothing does. It may also link the test or runbook behind it. `architecture/standards/all-resources/coverage.yaml` states what
each automated control does and does not check. `sources_checked` in a document's
front matter is the date its cited sources were checked. It is not approval.

The repository is being built in phases. Examples have not been verified end to
end and are not a substitute for service-specific design, security review,
operational readiness or validation in your own Azure environment.

### How the pieces fit together

Each Azure service is meant to follow this chain. Each step feeds the next, and
scripts check some of the links. The aim is that the design, the code and what
runs in Azure all say the same thing. [Coverage](COVERAGE.md) shows how far each
service has got.

Solid arrows mean "feeds into". Dotted arrows mean "is checked against".

```mermaid
flowchart TD
  ms["Microsoft Learn guidance"]
  src["Source register: a person approves each source"]
  ra["Reference architecture: what to use and why"]
  std["Resource standard: numbered requirements"]
  gr["Guardrails for all resources: GR-xxx"]
  pat["Pattern: one configuration to build"]
  mod["Terraform module and its tests"]
  pol["Policy checks: Checkov, OPA, Azure Policy"]
  run["Runbook: how to operate it"]
  test["Azure test: deploy, read back, drift, teardown"]
  ms --> src --> ra
  ra --> std
  ra --> pat
  std --> pat
  std --> mod
  pat --> mod
  std --> pol
  gr --> pol
  mod --> pol
  std --> run
  mod --> test
  test -.->|"read back against"| std
```

Terms used on this page:

| Term | Meaning |
| --- | --- |
| Requirement | One numbered line in a resource standard, such as `EH-STD-004`. It is a **must** or a **should** |
| Guardrail | A rule that applies to every resource, such as `GR-002` |
| Checkov, OPA | Tools that read a Terraform plan or its code and flag a rule break before anything is deployed |
| Azure Policy | The Azure service that checks, and can block, resources after deployment. A definition guards nothing until your organisation assigns it |
| As-built check | A script that reads a deployed resource back from Azure and compares it with the standard |

#### What each piece is for

| Piece | Question it answers | Where it lives |
| --- | --- | --- |
| Source register | Which Microsoft pages do we rely on? | [`sources/`](sources/README.md) |
| [Reference architecture](architecture/reference-architectures/README.md) | What should we use, and why? What is hard to undo? | `architecture/reference-architectures/` |
| [Decision record](architecture/standards/decisions/README.md) | Why did we pick one option where the choice was debatable? | `architecture/standards/decisions/` |
| [Resource standard](architecture/standards/README.md) | What must this resource have? | `architecture/standards/<service>.yaml`, with a generated `.md` page |
| Guardrail | Which rules apply to every resource? | `architecture/standards/all-resources/GR-xxx.md` |
| [Pattern](architecture/pattern-catalogue.md) | Which exact configuration do I build, and how does it treat each requirement? | `architecture/patterns/` |
| Terraform module | What builds it, and which test proves each setting? | `infra/terraform/modules/<domain>/<service>/` |
| Policy checks | Does a plan or a deployed resource break a rule? | `infra/policy-as-code/` |
| [Runbook](architecture/runbooks/README.md) | How does an operator change it, check it and recover it? | `architecture/runbooks/<service>.md` |
| [Azure test](infra/tests/azure/README.md) | Does it work in real Azure, and does it match the design? | `infra/tests/azure/<service>/` |

Four things to know:

- A reference architecture is advice for people. No script checks it against a
  deployed resource. It states data loss and one-way choices before the design
  detail.
- A pattern records each requirement as Inherited, Not applicable, Excepted or
  Not followed, with a reason. It can be stricter than the standard, never
  looser. [Start here](START-HERE.md#how-standards-and-patterns-fit-together)
  explains each word.
- A module builds one service. Modules never call each other. Only the
  [reference landing zone](infra/terraform/environments/reference-landing-zone/README.md)
  composes them.
- Where no code exists yet, a runbook says so and the step is done by hand with
  a change record.

### Follow one requirement through the chain

`EH-STD-004` in the Event Hubs standard says: "Disable shared access signature
(SAS) authentication so clients use Microsoft Entra ID." The row names the
module that sets it (`set_by`), the files that prove it (`proven_by`), a source
page and, where one is allowed, an exception. Other requirements follow the same
path. Not every one has a policy check. The standard row says what, if
anything, checks it.

```mermaid
flowchart LR
  subgraph written["Written in the repository"]
    row["Standard row EH-STD-004"]
    mod["Module turns SAS off. Test run EH_STD_004_sas_off reads the planned value"]
    pat["Pattern records it as Inherited"]
    run["Runbook step checks that no SAS rules exist"]
  end
  subgraph proved["Proved in Azure"]
    live["Azure test reads the deployed namespace back"]
  end
  row --> mod
  row --> pat
  row --> run
  mod --> live
  c1["check_pattern_standards.py"] -.-> pat
  c2["check_traceability.py"] -.-> mod
  c3["check_as_built.py"] -.-> live
```

If someone rewords a requirement, the pattern, module and runbook that cite it
are flagged until a person other than the author reviews them again.

### Checks that keep the pieces in step

Run `python scripts/check.py` to run the offline checks together.
[CLAUDE.md](CLAUDE.md) lists every command. These scripts check the links:

| Check | What it compares |
| --- | --- |
| `scripts/check_pattern_standards.py` | Each pattern records every requirement of its standard. It flags a missing line and a reworded one. It cannot tell that "Inherited" is true, and some patterns are not checked yet |
| `scripts/check_traceability.py` | A requirement a module sets has a test named after it that reads the planned value. Other requirements are cited in the runbook or pattern. Some modules are not enforced yet |
| `scripts/check_guardrail_coverage.py` | Each module states, for each guardrail, whether controls exist. Where it says some do, the Checkov check, the OPA policy with tests and the Azure Policy definition must exist and match the guardrail ID |
| `scripts/check_as_built.py` | A deployed resource against its standard, one pass or fail per requirement. It is not part of the offline checks. The Azure test runs it |

### What an Azure test does

**A run creates real resources, then deletes them and their resource group.**
Use a test subscription only. You pay for the resources until teardown
finishes, so check afterwards that the group is gone. Teardown runs after a
failure and after Ctrl-C, but a forced kill (SIGKILL) cannot run it.

A run deletes only inside a group that carries the kit's `created-by` tag, holds
only the resource types the kit creates, and is in the subscription you named.
Offline tests prove the plan. Only a deployment shows the design works in Azure.

`infra/tests/azure/run.sh <service> <location> <suffix> <subscription> <work-dir>`
takes the suffix (a three-digit instance number) and the work directory (a
folder outside the repository for state, plans and logs). A one-time setup
creates the test groups and the identity's roles. The
[Azure tests README](infra/tests/azure/README.md) covers setup, what each run
deletes and which services have a kit. Each kit's own README says whether it
has run in Azure.

```mermaid
sequenceDiagram
  participant P as Person
  participant K as Test kit run.sh
  participant A as Azure test subscription
  participant C as Policy and as-built checks
  P->>K: run.sh with service, region, suffix, subscription and work dir
  K->>A: 1 Refuse a non-empty group, then create the tagged group and prerequisites
  K->>K: 2 terraform plan: adds resources, changes and destroys nothing
  K->>C: 3 OPA and Checkov read the plan
  C-->>K: Pass, or stop before any apply
  K->>A: 4 terraform apply
  K->>C: 5 As-built check reads each resource back
  C-->>K: Pass or fail per requirement
  K->>A: 6 Service-specific step, for example try to delete a locked resource
  K->>A: 7a Kit changes one setting by hand
  K->>C: 7b Plan and as-built check must both see the change
  K->>A: 7c Apply the fix, then plan and as-built check are clean
  K->>A: 8 Destroy the resources, then the group
  K-->>P: One line per step: PASS, FAIL, FINDING or SKIP
```

### Drift: keeping the code and the cloud true

**Drift is when two links in the chain stop agreeing.** The design says one
thing and something else is true. It starts at either end:

- **Below the chain.** A deployed resource changes, for example someone edits a
  setting in the portal. Azure no longer matches the Terraform or the standard.
- **Above the chain.** The guidance changes. Microsoft retires a feature or
  changes a default, or someone rewords a requirement. The pattern, module,
  policy and runbook no longer match it.

The code and the standard are the source of truth. Drift is a defect in
whichever side is wrong, and a person decides which side that is.

#### How we detect it

| Drift | Signal | Detector | Status |
| --- | --- | --- | --- |
| Azure differs from the code | `terraform plan` shows a change | The operator, or the Azure test | Proven in the Azure test (step 7). Not scheduled for a long-lived deployment |
| Azure differs from the standard | A requirement fails | `scripts/check_as_built.py` | Run by hand, or by the Azure test. Not scheduled |
| A resource breaks a rule at runtime | Resource is non-compliant | [Azure Policy compliance](https://learn.microsoft.com/azure/governance/policy/how-to/get-compliance-data) | Definitions exist. This repository does not assign them and has not proved they flag drift |
| A requirement is reworded | A check fails until someone reviews again | `check_pattern_standards.py`, `check_traceability.py` | Built, in the offline checks |
| A Microsoft page changes | The cited page no longer supports the claim | A source review, and `check_claims.py` | By hand. `sources_checked` gives the date. Nothing alerts us when a page changes |
| The Azure proof is out of date | Evidence is older than the change | Nothing | Not built. No check compares the proof date with later changes |

Reading live state is possible but only partly built. `check_as_built.py` reads
resources a Terraform run just created. For a long-lived deployment, the
options are Azure Resource Graph or the Azure MCP Server run in read-only mode
with the Reader role. A scheduled job should use a script under a read-only
identity, because it should not depend on an agent session.

#### The drift lifecycle

Drift is an operations matter, but the outcome is for the repository: the code,
the standard and Azure end up agreeing again, with a record of why.

```mermaid
flowchart TD
  d["1 Detect: a check fails or a person notices"]
  c["2 Classify: did Azure move, or did the guidance move?"]
  w{"3 Which side is right?"}
  r["4a Restore: apply the code again"]
  u["4b Update top down: standard, pattern, module and tests, policy, runbook"]
  p["5 Prove: plan is clean, as-built check passes, offline checks pass"]
  l["6 Record: pull request, review, new dates and evidence"]
  d --> c --> w
  w -->|"The code and standard are right"| r
  w -->|"The change is right or the guidance moved"| u
  r --> p
  u --> p
  p -->|"still failing"| c
  p --> l
```

1. **Detect.** Use the table above. Today a person runs most detectors.
2. **Classify.** Decide the direction. A resource that differs from the code is
   below the chain. A reworded requirement or a changed Microsoft page is above.
3. **Decide.** The default is that the code and the standard are right. If a
   manual change was right, change the standard first, with a review, then the
   code. If the choice is debatable, write a decision record. If a requirement
   cannot be met, record an exception that your organisation approves.
4. **Act.** Below the chain, restore with the code. Above it, change each piece
   in order from the standard down. The failing check lists what is stale.
5. **Prove.** The plan is clean, the as-built check passes and the offline
   checks pass. For a service change, run the Azure test again.
6. **Record.** Use a pull request. Update `sources_checked` and the date of the
   Azure evidence.

What is not built yet: scheduled drift checks on long-lived deployments, alerts
when a Microsoft page changes, and a check that flags stale Azure proof. Until
they exist, the owner of each deployed service runs steps 1 and 2 on a schedule
that your organisation sets.

### How a service matures

Each document states a maturity. [Start here](START-HERE.md#adopting-this-in-your-organisation)
describes each level.

```mermaid
stateDiagram-v2
  [*] --> Planned
  Planned --> Guidance: document written from Microsoft guidance
  Guidance --> Buildable: Terraform and automated controls exist
  Buildable --> Verified: tested in Azure with date and evidence
```

One resource is done when all of these exist:

- A reference architecture, a standard and a pattern.
- A module with tests named per requirement.
- Policy checks.
- A runbook.
- One real Azure run that passed the as-built check, the drift check and
  teardown.
- A cost figure for the SKUs the test uses.

### How a change gets in

```mermaid
flowchart LR
  t["Issue"]
  b["Branch with one small change"]
  o["Offline checks: python scripts/check.py"]
  r["Review by someone other than the author"]
  a["Reviewer runs --accept, recorded in scripts/requirements_reviewed.json"]
  p["Pull request that closes the issue"]
  m["A person merges"]
  t --> b --> o --> r --> a --> p --> m
  o -->|"fails: fix and rerun"| b
  r -->|"findings: fix and review again"| b
```

The scripts cannot tell who reviewed, so the rule rests on people. Only a
person approves a source or merges a pull request. Read
[CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) before you write
or change a document.

## Prerequisites

- Git and Python 3.12.
- Terraform and OPA for infrastructure and policy checks.
- Your own Azure subscription only if you deploy an example.

## Install

```sh
git clone https://github.com/marmigrace/az-aac.git
cd az-aac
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
