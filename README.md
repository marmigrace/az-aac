# Azure Architecture as Code

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Azure Architecture as Code. Trace a resource standard through a pattern and Terraform to a check against the deployed setting.">
</picture>

[![Validate](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml)
[![Docs lint](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

**Trace an Azure design decision from the written requirement to the code, the checks and the running service.**

**Status:** Active. [Coverage](COVERAGE.md) shows which services have guidance, Terraform, policy checks and recorded Azure tests.

In a [recorded Azure test](infra/tests/azure/event-hubs/evidence-2026-12-11.md#drift-check-result), the tester turned local authentication back on for an Event Hubs namespace. Terraform reported one changed setting. The check against the deployed namespace identified the broken rule, `EH-STD-004`. After the repair, both checks passed.

That ID is one line in the Event Hubs [resource standard](architecture/standards/event-hubs.md), the list of what the service must have. The line requires clients to use Microsoft Entra ID unless they have an approved exception. Azure Architecture as Code (AAC) gives every requirement an ID like this. Architects, engineers and operators use the same ID to trace a decision from the design to the running service.

The test covered one namespace. It did not test client traffic, an Azure Policy assignment or recovery. Your team still needs to verify the complete design in its own environment.

**Try it first:** [check a hub-spoke design offline](#usage), without an Azure subscription. You can also [follow `EH-STD-004`](#follow-one-requirement-through-the-chain) from Microsoft guidance to the checks after a rebuild. Or [start with your role](docs/architecture/why-architecture-as-code.md#start-by-role) to design, build or review a service.

## Table of Contents

- [Overview](#overview)
  - [How the pieces fit together](#how-the-pieces-fit-together)
  - [Follow one requirement](#follow-one-requirement-through-the-chain)
  - [How the chain is checked](#how-the-chain-is-checked)
  - [How a service matures](#how-a-service-matures)
  - [What you still need to verify](#what-you-still-need-to-verify)
- [Prerequisites](#prerequisites)
- [Install](#install)
- [Usage](#usage)
- [Repository Structure](#repository-structure)
- [Testing](#testing)
- [Contributing](#contributing)
- [Security](#security)
- [Licence](#licence)

## Overview

The design and the code live in Git. A requirement can name the code that sets it, the check that tests it and the evidence behind it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/overview-dark.drawio.svg">
  <img src="./docs/diagrams/overview-light.drawio.svg" width="100%" alt="A design requirement links the architecture, the code and the checks. Reviewers can trace which requirements have evidence and where work remains.">
</picture>

*Figure 1. The requirement ID tells the reviewer which rule failed. [Coverage](COVERAGE.md) shows which services have code and recorded tests.*

[Download the editable draw.io diagrams](docs/diagrams/readme-figures.drawio) for the seven numbered figures.

<!-- coverage-summary:start -->
| Resources mapped | Reference architectures | Patterns | Terraform modules | Resource standards | Runbooks | Tested in Azure |
| :--------------: | :---------------------: | :------: | :---------------: | :----------------: | :------: | :-------------: |
|        74        |            74           |    75    |         61        |         74         |    74    |        28       |

<sub>Counts as of 25 December 2026, generated from [Coverage](COVERAGE.md) by `python scripts/check_resource_coverage.py --write`. Present does not mean complete, reviewed or approved. Only the Tested in Azure column comes from a recorded Azure test run.</sub>
<!-- coverage-summary:end -->

<a href="COVERAGE.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/coverage/summary-dark.svg">
    <img src="assets/coverage/summary-light.svg" width="100%" alt="Bar chart of how many resources have each layer and where the programme topics stand. See the table above for the numbers.">
  </picture>
</a>

[Start here](START-HERE.md) to choose a service. Read its [reference architecture](architecture/reference-architectures/README.md) for the options and the [resource standard](architecture/standards/README.md) for the minimum requirements.

The [network handover](docs/architecture/network-foundations/README.md) links six offline examples for inspection and private registry access.
The hub still blocks forwarding, and neither end-to-end path has Azure evidence.
Use the [delivery briefs](docs/architecture/pattern-delivery/README.md) to prepare related patterns and modules in parallel.

### How the pieces fit together

Microsoft guidance and the Azure Well-Architected Framework (WAF) inform the reference architecture.
Architecture decision records (ADRs) explain the trade-offs behind specific choices.
The resource standard turns those choices into requirements. It also records which defaults to use and what evidence to look for.

One standard can support several [patterns](architecture/pattern-catalogue.md). Each pattern shows how to meet the standard for one configuration, with choices such as tier, size and availability zones.
Where a module exists, Terraform builds that configuration.
The [inheritance check](scripts/check_pattern_standards.py) compares the pattern with its standard. The service owner still needs to verify the deployed settings.

Teams review the standard in Git alongside the code and tests. When a requirement changes, reviewers can see which patterns, checks and runbooks need another look.
Shared guardrails apply across services. Policy as code checks selected requirements against the code or a deployment plan.
Operators use the runbook to check the service after a change or recovery.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-the-pieces-fit-together-dark.drawio.svg">
  <img src="./docs/diagrams/how-the-pieces-fit-together-light.drawio.svg" width="100%" alt="Reviewed Microsoft Learn sources inform the reference architecture and standards. Patterns, Terraform and operations use these requirements. Guardrails apply across services.">
</picture>

*Figure 2. Service requirements and shared guardrails can both lead to policy checks. This repository provides Azure Policy definitions. Your organisation chooses the assignments.*

| Term | Meaning |
| --- | --- |
| Requirement | One numbered line in a resource standard, such as `EH-STD-004`. It is a **must** or a **should** |
| Guardrail | A rule that teams assess across resources, such as `GR-002` |
| Checkov and Open Policy Agent (OPA) | Tools that check code or a Terraform plan for rule violations before deployment |
| Azure Policy | Your organisation [assigns a policy](https://learn.microsoft.com/azure/governance/policy/concepts/assignment-structure) at a scope. Depending on the effect, it can audit resources or [deny a create or update request](https://learn.microsoft.com/azure/governance/policy/concepts/effect-deny) |
| As-built check | A script that reads a deployed resource back from Azure and compares it with the standard |

#### What each piece is for

| Piece | Question it answers | Where it lives |
| --- | --- | --- |
| Source register | Which Microsoft Learn pages support the design? | [`sources/`](sources/README.md) |
| [Reference architecture](architecture/reference-architectures/README.md) | What should we use, and why? What is hard to undo? | `architecture/reference-architectures/` |
| [Decision record](architecture/standards/decisions/README.md) | Why did we pick one option where the choice was debatable? | `architecture/standards/decisions/` |
| [Resource standard](architecture/standards/README.md) | Which requirements, defaults and exceptions apply? | `architecture/standards/<service>.yaml`, with a generated `.md` page |
| [Guardrail](architecture/standards/README.md#for-every-resource) | Which shared rules apply and what do their checks cover? | [Control coverage](architecture/standards/all-resources/coverage.yaml) |
| [Pattern](architecture/pattern-catalogue.md) | Which exact configuration do I build, and how does it treat each requirement? | `architecture/patterns/` |
| Terraform module | What builds it, and which test proves each setting? | `infra/terraform/modules/<domain>/<service>/` |
| [Policy as code](infra/policy-as-code/README.md) | Which settings can we check in code, in a plan or in Azure? | `infra/policy-as-code/` |
| [Azure test](infra/tests/azure/README.md) | Which deployed settings did this run check, and what passed? | `infra/tests/azure/<service>/` |
| [Runbook](architecture/runbooks/README.md) | How does an operator change it, check it and recover it? | `architecture/runbooks/<service>.md` |

Each requirement can name the code that sets it, the check that tests it and the evidence or runbook to consult.
Use the [guardrail register](architecture/standards/all-resources/coverage.yaml) to find gaps in automation. A document's `sources_checked` date records a source review. Only a person can approve a source.

- A reference architecture is advice for people. No script checks it against a
  deployed resource. It states data loss and one-way choices before the design
  detail.
- A pattern records each requirement as Inherited, Not applicable, Excepted or
  Not followed, with a reason. It can be stricter than the standard, never
  looser. [Start here](START-HERE.md#how-standards-and-patterns-fit-together)
  explains each word.
- Keep Terraform modules flat and grouped by technical domain. Prefer pinned Azure Verified Modules, which often use `azapi`. Use `azurerm` for resources written here.
  Only the
  [reference landing zone](infra/terraform/environments/reference-landing-zone/README.md)
  composes repository modules across domains. Modules never call sibling modules.
- Where no code exists yet, a runbook says so and the step is done by hand with
  a change record.

### Follow one requirement through the chain

Should Event Hubs clients be able to connect with a shared key? Each row follows `EH-STD-004` one step further, from that question to the running service.

| Question | Where to check | What to look for |
| --- | --- | --- |
| What does Microsoft recommend? | [Microsoft Learn](https://learn.microsoft.com/en-us/azure/event-hubs/authenticate-shared-access-signature) | Use Microsoft Entra credentials where possible. |
| What did the architects propose? | [Event Hubs reference architecture](architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md#technical-design-and-decisions) | `EH-DEC-002` recommends narrowly scoped Entra roles and records the need to handle clients that only support shared keys. |
| What does this project require? | [Event Hubs standard](architecture/standards/event-hubs.yaml) | Under `EH-STD-004`, disable shared access signature (SAS) authentication. A client that cannot use Entra ID needs an approved exception. |
| Which configuration follows the rule? | [Private Event Hubs pattern](architecture/patterns/integration/private-event-hubs.md) | The pattern inherits the requirement. The module has no switch to allow SAS. |
| What will Terraform configure? | [Module](infra/terraform/modules/integration/event-hubs/main.tf) and [module test](infra/terraform/modules/integration/event-hubs/tests/baseline.tftest.hcl) | `local_authentication_enabled = false`. The test is `EH_STD_004_sas_off`. |
| What would a plan check reject? | [Open Policy Agent rule GR-004](infra/policy-as-code/opa/event-hubs/GR_004.rego) | The plan must disable local authentication. The [older GR-002 rule](infra/policy-as-code/opa/event-hubs/GR_002.rego) checks the same flag alongside transport encryption. Count it once under GR-004. |
| What is running? | [Deployed resource check](infra/tests/azure/event-hubs/as-built.yaml) | Azure reports the inverse setting. `properties.disableLocalAuth` must be `true`. |
| What happened when the setting changed? | [Drift test](infra/tests/azure/event-hubs/evidence-2026-12-11.md#drift-check-result) | The check identified `EH-STD-004` and passed after the repair. |
| What happens after a rebuild? | [Event Hubs runbook](architecture/runbooks/event-hubs.md#deleted-namespace) | Check for unexpected SAS rules. Test that authorised clients can send and receive events and that unauthorised requests fail. |

The same rule looks reversed in the two tools. Terraform names what it enables. Azure names what it disables.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/follow-one-requirement-through-the-chain-dark.drawio.svg">
  <img src="./docs/diagrams/follow-one-requirement-through-the-chain-light.drawio.svg" width="100%" alt="EH-STD-004 disables local authentication. Terraform sets local_authentication_enabled to false. Azure reports properties.disableLocalAuth as true. The recorded test detected drift and passed after repair.">
</picture>

*Figure 3. The [recorded drift test](infra/tests/azure/event-hubs/evidence-2026-12-11.md#drift-check-result) verified detection and repair on one namespace on 11 December 2026. It did not test an [Azure Policy assignment](infra/policy-as-code/azure-policy/event-hubs/GR-004-event-hubs-local-auth.json), client traffic or the recovery procedure.*

Where traceability checks apply, a wording change flags the affected pattern, module or runbook for independent review.

### How the chain is checked

Run `python3 scripts/check.py` and the offline checks look for breaks in the chain. They flag a pattern that misses a requirement, a module setting with no test named after its requirement and a guardrail whose stated checks are missing.

An Azure test deploys the service, reads specific settings back and compares them with the standard. **A run creates real resources, then deletes them and their resource group.** Use a test subscription only. You pay for the resources until teardown finishes, so check afterwards that the group is gone. A forced kill skips teardown.

Drift is when two links in the chain stop agreeing, such as when someone edits a setting in the portal. For a deployed resource, a person or the Azure test runs the check. The offline checks flag a reworded requirement. The weekly [drift workflow](.github/workflows/drift.yml) is off here and has not run against Azure.

[Checks, Azure tests and drift](docs/architecture/checks-tests-and-drift.md) explains the main checks and what a test run deletes, and sets out what to do about drift. It holds Figures 4 and 5.

### How a service matures

Use the [maturity levels](START-HERE.md#adopting-this-in-your-organisation) to tell a documented design from one with recorded Azure test results.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-a-service-matures-dark.drawio.svg">
  <img src="./docs/diagrams/how-a-service-matures-light.drawio.svg" width="100%" alt="Planned means listed. Guidance has a written design. Buildable adds Terraform and controls. Verified requires dated evidence from Azure, limited to the scope tested.">
</picture>

*Figure 6. Verified applies to the recorded test. Check its date, configuration and scope before relying on it.*

One resource is done when all of these exist:

- A reference architecture, a standard and a pattern.
- A module with tests named per requirement.
- Policy checks.
- A runbook.
- One real Azure run that passed the as-built check, the drift check and
  teardown.
- A cost figure for the SKUs the test uses.

### What you still need to verify

The examples have not been verified end to end. Your organisation assesses the design, reviews security and operational readiness, and approves any exceptions.

[Marmi Richardson](https://github.com/marmigrace) maintains this independent open-source project in her own time. It has no employer or client affiliation, Microsoft endorsement or production certification.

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

### Check a design before deployment

After [installation](#install), run these commands from the repository root. They check the [hub-spoke architecture model](architecture/models/README.md) against two sets of organisation inputs, called overlays.

```sh
python3 scripts/check_overlay.py overlay/synthetic
python3 scripts/check_overlay.py overlay/example
```

The synthetic example returns `VALID` while its exceptions are current. The incomplete example returns `BLOCKED` and exits with code 2. Look for a pending decision or a missing address allocation. Neither command deploys anything.

Open the [synthetic evidence table](overlay/synthetic/generated/evidence.md) and find `HUB-STD-001`. It shows which check covers the address plan. The example uses invented values and approvals.

### Try a Terraform example

Pick a service in [Coverage](COVERAGE.md), then read its reference architecture
and pattern. Check its [resource standard](architecture/standards/README.md). To
try a Terraform example without touching Azure:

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
- `docs/`: [authoring standards](docs/standards/authoring-standards.md),
  repository [decision records](docs/adr/README.md), architecture review records
  and editable draw.io diagrams.
- `overlay/`: organisation-specific inputs and the synthetic offline example
  ([overlay guide](overlay/README.md)).
- `sources/`: [source register](sources/README.md), source notes and claim
  files linked to primary Microsoft Learn pages.
- `infra/terraform/`: modules by domain, examples and the reference landing
  zone.
- `infra/policy-as-code/`: Checkov, OPA and Azure Policy controls.
- `template/` and [`icons/`](icons/README.md): document templates and diagram
  icons.
- `schemas/`, `scripts/` and `.github/`: register schemas, validators,
  workflows and assistant guidance.
- `.claude/`: project agents, skills and shared Claude Code settings.

## Testing

Run `python3 scripts/check.py` to execute the offline repository suite together,
or run individual checks as needed:

```sh
python3 scripts/check.py
python3 scripts/validate_docs.py
python3 scripts/check_links.py
python3 scripts/check_readme.py
python3 -m pytest -q scripts/tests infra/policy-as-code
```

[CLAUDE.md](CLAUDE.md) lists every validation command. `tflint` and `conftest`
are not part of pull request checks.

## Contributing

Pull requests are welcome. One maintainer looks after this repository, so raise an issue first and open a pull request that closes it.
Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) before you write or change a document. Run `python scripts/check.py` before pushing.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-a-change-gets-in-dark.drawio.svg">
  <img src="./docs/diagrams/how-a-change-gets-in-light.drawio.svg" width="100%" alt="Link a branch to an issue. Run the offline checks and open a draft pull request. A second person reviews the change. Resolve findings and repeat the checks before a person merges.">
</picture>

*Figure 7. A reviewer assesses the change. A passing check alone cannot approve or merge it.*

When a requirement changes, [record the review](docs/standards/record-a-review-from-your-phone.md) for affected items. Only a person approves a source or merges a pull request.

## Security

Report a vulnerability as described in [SECURITY.md](SECURITY.md). Never add
credentials, tenant or subscription identifiers, private addresses or
organisation-specific details.

## Licence

This project's original material is released under the [MIT Licence](LICENSE).
Microsoft icons are subject to their own limited-use terms. See the
[icon catalogue](icons/README.md).

---

<p align="center"><a href="https://github.com/marmigrace"><img src="assets/readme/avatar.png" height="120" alt="Marmi's avatar, a marker caricature"></a> <img src="assets/readme/obie-and-yuki.jpg" height="120" alt="Watercolour of Yuki, a cream long-haired dachshund with red speckles, and Obie, a black and tan long-haired dachshund, beside a code review with a pawprint stamp. AI-generated with Gemini."><br><sub>Built by <a href="https://github.com/marmigrace">Marmi</a>. Reviewed by Yuki and Obie, mostly for snacks. Dog illustration AI-generated with Gemini.</sub></p>
