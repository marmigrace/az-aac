# Azure Architecture as Code

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Azure Architecture as Code: reusable Azure architecture guidance, Terraform examples and policy-as-code controls, MIT licensed. A resource standard leads to a pattern and Terraform, shift-left checks, and Azure Policy at runtime.">
</picture>

[![Validate](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml)
[![Docs lint](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

**Azure Architecture as Code helps architects and platform engineers trace a design decision to the code and tests that put it into practice.**

**Status:** Active. [Coverage](COVERAGE.md) lists the guidance, modules, controls and recorded Azure tests available for each service.

A team decides that Event Hubs clients must use Microsoft Entra ID. Months later, someone turns local authentication back on. Which decision did that break?

In the [recorded Azure test](infra/tests/azure/event-hubs/evidence-2026-12-11.md#drift-check-result), Terraform detected one change. The check against the live namespace named the requirement, `EH-STD-004`. After the fix, both checks passed.

- [Follow the requirement](#follow-one-requirement-through-the-chain) from the standard to the test.
- [Check a hub-spoke design offline](#usage) without an Azure subscription.
- [Start with your role](docs/architecture/why-architecture-as-code.md#start-by-role) to design, build or review a service.

[Marmi Richardson](https://github.com/marmigrace) maintains this independent open-source project in her own time. It has no employer or client affiliation, Microsoft endorsement or production certification.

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

Architecture as Code keeps design decisions, constraints and relationships in version control. A reviewer can see what changed, why it matters and which checks cover it.

Infrastructure as Code describes what to deploy. Here, Terraform implements a design choice. Policy as Code tests selected rules against a plan or resource. A person decides whether the design fits the workload and whether to accept an exception.

The diagram shows how the parts fit. A service may have a reference architecture before it has a module, runbook or test. Your organisation must assign an Azure Policy definition before it can evaluate resources at the chosen scope.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/overview-dark.excalidraw.svg">
  <img alt="Three groups. Guidance (architecture/): reference architecture, resource standard, pattern, and guardrails for all resources. Implementation (infra/): the Terraform module and tests, and policy checks (Checkov, OPA, Azure Policy). Operation and proof: the runbook and the Azure test. The reference architecture leads to the standard, then the pattern. The pattern and the standard feed the module. The standard and the guardrails feed the policy checks, which check the module's plan. The standard feeds the runbook. The module is deployed by the Azure test, which reads the result back against the standard." src="./docs/diagrams/overview-light.excalidraw.svg">
</picture>

<!-- coverage-summary:start -->
| Resources mapped | Reference architectures | Patterns | Terraform modules | Resource standards | Runbooks | Tested in Azure |
| :--------------: | :---------------------: | :------: | :---------------: | :----------------: | :------: | :-------------: |
|        74        |            73           |    15    |         11        |         15         |    10    |        9        |

<sub>Counts as of 12 December 2026, generated from [Coverage](COVERAGE.md) by `python scripts/check_resource_coverage.py --write`. Present does not mean complete, reviewed or approved. Only the Tested in Azure column comes from a recorded Azure test run.</sub>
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

Examples have not been verified end to
end and are not a substitute for service-specific design, security review,
operational readiness or validation in your own Azure environment.

### How the pieces fit together

Each Azure service is meant to follow this chain. Each step feeds the next, and
scripts check some of the links. The aim is that the design, the code and what
runs in Azure all say the same thing. [Coverage](COVERAGE.md) shows how far each
service has got.

Solid arrows mean "feeds into". Dashed arrows mean "is checked against".

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-the-pieces-fit-together-dark.excalidraw.svg">
  <img alt="Top to bottom: Microsoft Learn guidance goes into the source register, where a person approves each source. Approved sources feed the reference architecture (what to use and why), which leads to the resource standard (numbered requirements) and the pattern (one configuration to build). The standard also shapes the pattern. The standard and the pattern feed the Terraform module and its tests. The standard, the guardrails (GR-xxx) and the module feed the policy checks (Checkov, OPA, Azure Policy). The standard feeds the runbook. The module goes to the Azure test (deploy, read back, drift, teardown), which reads back against the standard." src="./docs/diagrams/how-the-pieces-fit-together-light.excalidraw.svg">
</picture>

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

Four things to know.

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

The [Event Hubs standard](architecture/standards/event-hubs.yaml) gives this rule a stable ID, `EH-STD-004`. Disable shared access signature (SAS) authentication so clients use Microsoft Entra ID. A client that cannot use Entra ID needs an approved exception.

| Question | Where to check | What to look for |
| --- | --- | --- |
| Which configuration follows the rule? | [Private Event Hubs pattern](architecture/patterns/integration/private-event-hubs.md) | The pattern inherits the requirement. The module has no switch to allow SAS. |
| What will Terraform configure? | [Module](infra/terraform/modules/integration/event-hubs/main.tf) and [module test](infra/terraform/modules/integration/event-hubs/tests/baseline.tftest.hcl) | `local_authentication_enabled = false`. The test is `EH_STD_004_sas_off`. |
| What would a plan check reject? | [Open Policy Agent rule GR-002](infra/policy-as-code/opa/event-hubs/GR_002.rego) | The plan must explicitly disable local authentication. |
| What is running? | [Deployed resource check](infra/tests/azure/event-hubs/as-built.yaml) | Azure reports the inverse setting. `properties.disableLocalAuth` must be `true`. |
| What happened when the setting changed? | [Drift test](infra/tests/azure/event-hubs/evidence-2026-12-11.md#drift-check-result) | The check failed on this ID and passed after the fix. |

That test covered one namespace. It did not test an [Azure Policy assignment](infra/policy-as-code/azure-policy/event-hubs/GR-002-event-hubs-tls.json) or client traffic.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/follow-one-requirement-through-the-chain-dark.excalidraw.svg">
  <img alt="Standard row EH-STD-004 is written into three places in the repository: the module turns SAS off and test EH_STD_004_sas_off reads the planned value, the pattern records the row as Inherited, and a runbook step checks that no SAS rules exist. The module is then proved in Azure, where the Azure test reads the deployed namespace back. Dashed lines show the checks: check_pattern_standards.py checks the pattern, check_traceability.py checks the module and check_as_built.py checks the deployed namespace." src="./docs/diagrams/follow-one-requirement-through-the-chain-light.excalidraw.svg">
</picture>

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/what-an-azure-test-does-dark.excalidraw.svg">
  <img alt="Top to bottom. A person runs run.sh with service, location, suffix, subscription and work directory. 1, refuse a non-empty group, then create the tagged group and prerequisites. 2, terraform plan adds resources and changes or destroys nothing. 3, do OPA and Checkov pass the plan? No: stop before any apply. Yes: 4, terraform apply. 5, the as-built check reads each resource back, pass or fail per requirement. 6, a service-specific step, for example trying to delete a locked resource. 7, change one setting by hand, the plan and as-built check must both see it, then apply the fix and both are clean. 8, destroy the resources, then the group. The report has one line per step: PASS, FAIL, FINDING or SKIP." src="./docs/diagrams/what-an-azure-test-does-light.excalidraw.svg">
</picture>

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
| A Microsoft page changes | The cited page no longer supports the claim | A source review, and `check_claims.py` | A weekly workflow runs `check_claims.py` and opens one issue for each document whose page changed. A person updates the document. `sources_checked` gives the date |
| The Azure proof is out of date | A standard, module or kit changed after the proof date | `check_stale_proof.py` | Built, in the offline checks. It warns and does not fail yet, because the Azure proof work in issues 39 and 40 is not finished. A change on the proof day does not count |

Reading live state is possible but only partly built. `check_as_built.py` reads
resources a Terraform run just created. For a long-lived deployment, the
options are Azure Resource Graph or the Azure MCP Server run in read-only mode
with the Reader role. A scheduled job should use a script under a read-only
identity, because it should not depend on an agent session.

#### The drift lifecycle

Drift is an operations matter. The outcome is that the code, the standard and
Azure agree again, with a record of why.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/the-drift-lifecycle-dark.excalidraw.svg">
  <img alt="Top to bottom. 1 Detect: a check fails or a person notices. 2 Classify: did Azure move, or did the guidance move? 3 Decide which side is right. If the code and standard are right, 4a Restore: apply the code again. If the change is right or the guidance moved, 4b Update top down: standard, pattern, module and tests, policy, runbook. Both lead to 5 Prove: plan clean, as-built check passes, offline checks pass. If still failing, back to 2. Then 6 Record: pull request, review, new dates and evidence." src="./docs/diagrams/the-drift-lifecycle-light.excalidraw.svg">
</picture>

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

What is not built yet: scheduled drift checks on long-lived deployments and a
check that flags stale Azure proof. Until they exist, the owner of each deployed service runs steps 1 and 2 on a schedule
that your organisation sets.

### How a service matures

Each document states one of four maturity levels, in this order: Planned,
Guidance, Buildable and Verified. [Start here](START-HERE.md#adopting-this-in-your-organisation)
describes each level. In the drawing, Verified is green because it is the only
level with proof from a real Azure run. The other three are grey.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-a-service-matures-dark.excalidraw.svg">
  <img alt="Four states from top to bottom: Planned. Guidance, once a document is written from Microsoft guidance. Buildable, once Terraform and automated controls exist. Verified, once it is tested in Azure with a date and evidence. Verified is green and the other three are grey." src="./docs/diagrams/how-a-service-matures-light.excalidraw.svg">
</picture>

One resource is done when all of these exist:

- A reference architecture, a standard and a pattern.
- A module with tests named per requirement.
- Policy checks.
- A runbook.
- One real Azure run that passed the as-built check, the drift check and
  teardown.
- A cost figure for the SKUs the test uses.

### How a change gets in

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-a-change-gets-in-dark.excalidraw.svg">
  <img alt="Flow from left to right: an issue, then a branch with one small change, then offline checks (python scripts/check.py), then review by someone other than the author, then the reviewer runs --accept, recorded in scripts/requirements_reviewed.json, then a pull request that closes the issue, then a person merges. If the checks fail, fix and rerun. If the review has findings, fix and review again. Both loops return to the branch." src="./docs/diagrams/how-a-change-gets-in-light.excalidraw.svg">
</picture>

The scripts can't tell who reviewed, so the rule rests on people. Only a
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

<p align="center"><a href="https://github.com/marmigrace"><img src="assets/readme/avatar.png" height="120" alt="Marmi's avatar, a marker caricature"></a> <img src="assets/readme/obie-and-yuki.jpg" height="120" alt="Watercolour of Yuki, a cream long-haired dachshund with red speckles, and Obie, a black and tan long-haired dachshund, beside a code review with a pawprint stamp. AI-generated with Gemini."><br><sub>Built by <a href="https://github.com/marmigrace">Marmi</a>. Reviewed by Yuki and Obie, mostly for snacks. Dog illustration AI-generated with Gemini.</sub></p>
