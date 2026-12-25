# Azure Architecture as Code

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Azure Architecture as Code. Trace a resource standard through a pattern and Terraform to a check against the deployed setting.">
</picture>

[![Validate](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/validate.yml)
[![Docs lint](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml/badge.svg)](https://github.com/marmigrace/az-aac/actions/workflows/docs-lint.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

**Azure Architecture as Code (AAC) helps teams turn design decisions into code, checks and operating procedures.**

**Status:** Active. [Coverage](COVERAGE.md) shows which services have guidance, Terraform, policy checks and recorded Azure tests.

The **[resource standard](architecture/standards/README.md)** records what a service must do, which defaults to use and what evidence to look for.
Architects, engineers and operators use the same requirement ID to trace a decision from the design to the running service.

Teams review the standard in Git alongside the code and tests. When a requirement changes, reviewers can see which patterns, checks and runbooks need another look.

Microsoft guidance and the Azure Well-Architected Framework (WAF) inform the reference architecture.
Architecture decision records (ADRs) explain the trade-offs behind specific choices. The standard turns those choices into requirements.

```mermaid
flowchart TD
    accTitle: How a resource standard connects design to operations
    accDescr: Guidance and design decisions inform the standard. Terraform and policy checks follow it in parallel. Their test evidence guides operators using the runbook.
    Guidance["`Microsoft guidance
and the WAF`"] --> Design["`Reference architecture
and ADRs`"]
    Design --> Standard["`**Resource standard**
Requirements
Defaults
Evidence`"]
    Standard --> Build["Patterns and Terraform"]
    Standard --> Policy["Policy as code"]
    Build --> Evidence["`Validation and
test evidence`"]
    Policy --> Evidence
    Evidence --> Operate["Operational runbooks"]
    style Standard stroke-width:3px
```

A pattern shows how to meet the standard for one configuration. Where a module exists, Terraform builds that configuration.
Policy as code checks selected requirements against the code or a deployment plan.

The test results show which settings passed. Operators use the runbook to check the service after a change or recovery.
Your team still needs to verify the complete design in its own environment.

- [Follow one Event Hubs requirement](#follow-one-requirement-through-the-chain) from Microsoft guidance to the checks after a rebuild.
- [Check a hub-spoke design offline](#usage) without an Azure subscription.
- [Start with your role](docs/architecture/why-architecture-as-code.md#start-by-role) to design, build or review a service.

[Marmi Richardson](https://github.com/marmigrace) maintains this independent open-source project in her own time. It has no employer or client affiliation, Microsoft endorsement or production certification.

## Table of Contents

- [Overview](#overview)
  - [How the pieces fit together](#how-the-pieces-fit-together)
  - [Follow one requirement](#follow-one-requirement-through-the-chain)
  - [What an Azure test does](#what-an-azure-test-does)
  - [How a service matures](#how-a-service-matures)
- [Prerequisites](#prerequisites)
- [Install](#install)
- [Usage](#usage)
- [Repository Structure](#repository-structure)
- [Testing](#testing)
- [Contributing](#contributing)
- [Security](#security)
- [Licence](#licence)

## Overview

The Event Hubs standard requires clients to use Microsoft Entra ID unless they have an approved exception.
In a [recorded Azure test](infra/tests/azure/event-hubs/evidence-2026-12-11.md#drift-check-result), the tester turned local authentication back on for an Event Hubs namespace.

Terraform reported one changed setting. The check against the deployed namespace identified the broken rule, `EH-STD-004`. After the repair, both checks passed.

The diagram shows how a single requirement connects those two checks.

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

<sub>Counts as of 15 December 2026, generated from [Coverage](COVERAGE.md) by `python scripts/check_resource_coverage.py --write`. Present does not mean complete, reviewed or approved. Only the Tested in Azure column comes from a recorded Azure test run.</sub>
<!-- coverage-summary:end -->

The [network handover](docs/architecture/network-foundations/README.md)
links six offline examples for inspection and private registry access.
The hub still blocks forwarding. Neither end-to-end path has Azure evidence. Use the [delivery briefs](docs/architecture/pattern-delivery/README.md)
to prepare related patterns and modules in parallel.

<a href="COVERAGE.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/coverage/summary-dark.svg">
    <img src="assets/coverage/summary-light.svg" width="100%" alt="Bar chart of how many resources have each layer and where the programme topics stand. See the table above for the numbers.">
  </picture>
</a>

[Start here](START-HERE.md) to choose a service. Read its [reference architecture](architecture/reference-architectures/README.md) for the options and the [resource standard](architecture/standards/README.md) for the minimum requirements.
Your organisation assesses the design, reviews security and operational readiness, and approves any exceptions. The examples have not been verified end to end.

### How the pieces fit together

One standard can support several [patterns](architecture/pattern-catalogue.md). Each pattern adds choices such as tier, size and availability zones.
The [inheritance check](scripts/check_pattern_standards.py) compares the pattern with its standard. The service owner still needs to verify the deployed settings.

Shared guardrails apply across services. The diagram shows where they meet the requirements for an individual service.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-the-pieces-fit-together-dark.drawio.svg">
  <img src="./docs/diagrams/how-the-pieces-fit-together-light.drawio.svg" width="100%" alt="Reviewed Microsoft Learn sources inform the reference architecture and standards. Patterns, Terraform and operations use these requirements. Guardrails apply across services.">
</picture>

*Figure 2. Service requirements and shared guardrails can both lead to policy checks. This repository provides Azure Policy definitions. Your organisation chooses the assignments.*

The following terms appear in the code and test results.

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

Should Event Hubs clients be able to connect with a shared key? Follow `EH-STD-004` to see how the team answers that question and checks the result.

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

Compare the two settings below. Terraform names what it enables. Azure names what it disables.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/follow-one-requirement-through-the-chain-dark.drawio.svg">
  <img src="./docs/diagrams/follow-one-requirement-through-the-chain-light.drawio.svg" width="100%" alt="EH-STD-004 disables local authentication. Terraform sets local_authentication_enabled to false. Azure reports properties.disableLocalAuth as true. The recorded test detected drift and passed after repair.">
</picture>

*Figure 3. The [recorded drift test](infra/tests/azure/event-hubs/evidence-2026-12-11.md#drift-check-result) verified detection and repair on one namespace on 11 December 2026. It did not test an [Azure Policy assignment](infra/policy-as-code/azure-policy/event-hubs/GR-004-event-hubs-local-auth.json), client traffic or the recovery procedure.*

Where traceability checks apply, a wording change flags the affected pattern, module or runbook for independent review.

### Checks that keep the pieces in step

Run `python scripts/check.py` to run the offline checks together.
[CLAUDE.md](CLAUDE.md) lists every command. These scripts check the links:

| Check | What it compares |
| --- | --- |
| `scripts/check_pattern_standards.py` | Each pattern records every requirement of its standard. It flags a missing line and a reworded one. It cannot establish that an inherited setting works in Azure |
| `scripts/check_traceability.py` | A requirement a module sets has a test named after it that reads the planned value. Other requirements are cited in the runbook or pattern. The [DNS component](infra/terraform/modules/networking/private-dns-zone/README.md) checks a prerequisite. Client resolution still needs a live test |
| `scripts/check_guardrail_coverage.py` | Each module states, for each guardrail, whether controls exist. Where it says some do, the Checkov check, the OPA policy with tests and the Azure Policy definition must exist and match the guardrail ID |
| `scripts/check_as_built.py` | A deployed resource against its standard, one pass or fail per requirement. It is not part of the offline checks. The Azure test runs it |
| `scripts/check_as_built_by_id.py` | The same comparison for a deployed resource named by its ID, read-only. It is not part of the offline checks. Its unit tests are |

### What an Azure test does

**A run creates real resources, then deletes them and their resource group.**
Use a test subscription only. You pay for the resources until teardown
finishes, so check afterwards that the group is gone. Teardown runs after a
failure and after Ctrl-C, but a forced kill (SIGKILL) cannot run it.

A run deletes only inside a group that carries the kit's `created-by` tag, holds
only the resource types the kit creates, and is in the subscription you named.
Offline checks examine the plan. The Azure test reads back specific settings after deployment.

`infra/tests/azure/run.sh <service> <location> <suffix> <subscription> <work-dir>`
takes the suffix (a three-digit instance number) and the work directory (a
folder outside the repository for state, plans and logs). A one-time setup
creates the test groups and the identity's roles. The
[Azure tests README](infra/tests/azure/README.md) covers setup, what each run
deletes and which services have a kit. It also describes the evidence report,
JUnit results and the Azure Activity Log and cost queries. Each kit's own README
says whether it has run in Azure.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/what-an-azure-test-does-dark.drawio.svg">
  <img src="./docs/diagrams/what-an-azure-test-does-light.drawio.svg" width="100%" alt="Before deployment the kit checks the test group, plan and policies. A failed check stops deployment. After a deployment, the kit tests the settings and cleans up. Confirm that no test resources remain.">
</picture>

*Figure 4. A failed plan check stops deployment. After a live test, confirm cleanup in the subscription before closing the run.*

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
| Azure differs from the standard | A requirement fails | `scripts/check_as_built.py` for a resource a Terraform run just made, `scripts/check_as_built_by_id.py` for a deployed resource read by its ID | Run by hand, or by the Azure test. The by-ID script is read-only and tested offline. A weekly [drift workflow](.github/workflows/drift.yml) runs it once an owner [sets it up](docs/standards/set-up-the-drift-check.md). It is off here and has not run against Azure |
| A resource breaks a rule at runtime | Resource is non-compliant | [Azure Policy compliance](https://learn.microsoft.com/azure/governance/policy/how-to/get-compliance-data) | Definitions exist. This repository does not assign them and has not proved they flag drift |
| A requirement is reworded | A check fails until someone reviews again | `check_pattern_standards.py`, `check_traceability.py` | Built, in the offline checks |
| A Microsoft page changes | The cited page no longer supports the claim | A source review, and `check_claims.py` | A weekly workflow runs `check_claims.py` and opens one issue for each document whose page changed. A person updates the document. `sources_checked` gives the date |
| The Azure proof is out of date | A standard, module or kit changed after the proof date | `check_stale_proof.py` | Warns about changes on later dates. Changes on the test date do not trigger a warning |

Reading live state is only partly built. `check_as_built.py` reads resources a
Terraform run just created. `check_as_built_by_id.py` reads one deployed
resource by its ID with `az rest` GET calls, so the Reader role is enough. Both
use the same mapping, which holds the values of the test deployment. For a
long-lived deployment, copy the mapping, put your own values in and pass it
with `--as-built`. The scheduled workflow runs the script under a read-only
identity, so it does not depend on an agent session. It takes your own mapping
from a secret, and it does not support a mapping with a private DNS check.

#### The drift lifecycle

First establish what changed. A difference in Azure and a revised requirement call for different responses.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/the-drift-lifecycle-dark.drawio.svg">
  <img src="./docs/diagrams/the-drift-lifecycle-light.drawio.svg" width="100%" alt="Review the difference. Restore a resource that has drifted from the intended design, or review a changed requirement and update affected files. Repeat the checks and record the evidence.">
</picture>

*Figure 5. Review the difference before restoring a setting. If the intended design has changed, update the requirement and the affected files together.*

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

The [stale evidence check](scripts/check_stale_proof.py) warns when tracked files change after the Azure test date. It cannot detect a change made directly in Azure. The service owner still needs to schedule checks for long-lived resources.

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

### How a change gets in

Follow the change from the issue through local checks, independent review and merge.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-a-change-gets-in-dark.drawio.svg">
  <img src="./docs/diagrams/how-a-change-gets-in-light.drawio.svg" width="100%" alt="Link a branch to an issue. Run the offline checks and open a draft pull request. A second person reviews the change. Resolve findings and repeat the checks before a person merges.">
</picture>

*Figure 7. A reviewer assesses the change. A passing check alone cannot approve or merge it.*

When a requirement changes, [record the review](docs/standards/record-a-review-from-your-phone.md) for affected items. Only a person approves a source or merges a pull request. Read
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
