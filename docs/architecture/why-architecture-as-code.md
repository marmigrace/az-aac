# Why architecture as code

Architecture as Code gives a design decision an identity that survives changes to the implementation. The architect records the reason and the constraint. Engineers can then link the implementation and its tests to that decision.

## The problem

A successful deployment tells you Azure accepted a configuration. To review it, you also need to know which design requirements it meets and which remain unchecked.

This repository tackles that problem at two points.

- **Before deployment**, the [hub-spoke model](../../architecture/models/README.md) describes network connections, boundaries and requirements. An overlay supplies values such as address ranges. The offline check can flag overlapping ranges or stop on a missing decision.
- **After deployment**, the [Event Hubs example](../../README.md#follow-one-requirement-through-the-chain) compares a live setting with a numbered requirement. That link tells an engineer why the change matters.

These examples cover different services. [Coverage](../../COVERAGE.md) shows how far each one goes.

## Start by role

| You are | Read first | Then |
| --- | --- | --- |
| An architect | A [reference architecture](../../architecture/reference-architectures/README.md) for the service, then its [decision records](../../architecture/standards/decisions/README.md) | The [resource standard](../../architecture/standards/README.md) and how [standards and patterns fit together](../../START-HERE.md#how-standards-and-patterns-fit-together) |
| A platform engineer | The [pattern catalogue](../../architecture/pattern-catalogue.md) and a pattern's Terraform under `infra/terraform/` | The policy checks under `infra/policy-as-code/` and the Azure test kits under `infra/tests/azure/` |
| A developer using the platform | The pattern for the service you need, and the standard lines it inherits | The [Usage](../../README.md#usage) example, which runs Terraform tests without touching Azure |
| A reviewer | [Coverage](../../COVERAGE.md), then one recorded test, such as the [Event Hubs evidence](../../infra/tests/azure/event-hubs/evidence-2026-12-11.md) | [Follow one requirement through the chain](../../README.md#follow-one-requirement-through-the-chain) |

## How the thinking fits together

**Guardrails that suit any organisation.** Everything here is written for any organisation using Azure. Region, naming, tag values, address plans, recovery targets and approvals are inputs the adopting organisation supplies. A rule that only one organisation needs belongs in that organisation's own copy or extension, not in this baseline.

**A standard is the minimum, a pattern is a choice.** Each resource has one standard, a numbered list of what must be true. A pattern adds design choices such as tier, size and zones, so one resource can have several. A pattern may be stricter than its standard, never looser, and it records every line as inherited, not applicable, excepted or not followed. That keeps a cheap non-production pattern honest about what it gives up.

**Choose a pattern that fits.** Check which requirements it inherits and where it needs an exception. Use the coverage register to find any module, tests and runbook available for that pattern.

**Platform and workload own different things.** A pattern's input table names a recommended owner for each setting, platform or workload. The roles are recommendations, not appointments. Guardrails (`GR-xxx`) apply to every resource.

**Decisions stay with their reasons.** A debatable choice, such as hub-spoke networking with Private Link or immutable container promotion, gets a [decision record](../../architecture/standards/decisions/README.md) with the options and trade-offs. Changing the decision means changing the record, so the reasoning doesn't get lost.

**Reuse before writing.** Terraform prefers a version-constrained [Azure Verified Module](https://azure.github.io/Azure-Verified-Modules/) where one fits. The Event Hubs module, for example, wraps the Azure Verified Module for a namespace. Standard lines cite Microsoft Learn and the [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/) recommendations behind them.

**Check the plan and the deployed resource separately.** Checkov and Open Policy Agent can inspect a Terraform plan. An Azure test kit reads selected settings after deployment. Runtime policy depends on which definitions your organisation assigns, their scope and their effect.

**Evidence has a date and a cost.** An Azure test evidence file records what passed, what was changed by hand, how long it took and an estimate of what it cost. The Event Hubs run on 11 December 2026 took about 14 minutes and cost an estimated under A$1, not read from a bill. A service counts as tested only when such a record exists.

## What each piece is for

| Piece | Question it answers | Where it lives |
| --- | --- | --- |
| Source register | Which Microsoft Learn pages support the design? | [`sources/`](../../sources/README.md) |
| [Reference architecture](../../architecture/reference-architectures/README.md) | What should we use, and why? What is hard to undo? | `architecture/reference-architectures/` |
| [Decision record](../../architecture/standards/decisions/README.md) | Why did we pick one option where the choice was debatable? | `architecture/standards/decisions/` |
| [Resource standard](../../architecture/standards/README.md) | Which requirements, defaults and exceptions apply? | `architecture/standards/<service>.yaml`, with a generated `.md` page |
| [Guardrail](../../architecture/standards/README.md#for-every-resource) | Which shared rules apply and what do their checks cover? | [Control coverage](../../architecture/standards/all-resources/coverage.yaml) |
| [Pattern](../../architecture/pattern-catalogue.md) | Which exact configuration do I build, and how does it treat each requirement? | `architecture/patterns/` |
| Terraform module | What builds it, and which test proves each setting? | `infra/terraform/modules/<domain>/<service>/` |
| [Policy as code](../../infra/policy-as-code/README.md) | Which settings can we check in code, in a plan or in Azure? | `infra/policy-as-code/` |
| [Azure test](../../infra/tests/azure/README.md) | Which deployed settings did this run check, and what passed? | `infra/tests/azure/<service>/` |
| [Runbook](../../architecture/runbooks/README.md) | How does an operator change it, check it and recover it? | `architecture/runbooks/<service>.md` |

Each requirement can name the code that sets it, the check that tests it and the evidence or runbook to consult.
Use the [guardrail register](../../architecture/standards/all-resources/coverage.yaml) to find gaps in automation. A document's `sources_checked` date records a source review. Only a person can approve a source.

- A reference architecture is advice for people. No script checks it against a
  deployed resource. It states data loss and one-way choices before the design
  detail.
- A pattern records each requirement as Inherited, Not applicable, Excepted or
  Not followed, with a reason. It can be stricter than the standard, never
  looser. [Start here](../../START-HERE.md#how-standards-and-patterns-fit-together)
  explains each word.
- Terraform modules are flat and grouped by technical domain. They prefer pinned Azure Verified Modules, which often use `azapi`, and use `azurerm` for resources written here.
  Only the
  [reference landing zone](../../infra/terraform/environments/reference-landing-zone/README.md)
  composes repository modules across domains. Modules never call sibling modules.
- Where no code exists yet, the runbook says so. An operator then does the step by hand and records a change.

## One requirement, end to end

`EH-STD-004` in the [Event Hubs standard](../../architecture/standards/event-hubs.md) says to disable shared access signature (SAS) authentication so clients use Microsoft Entra ID. The line cites its Microsoft Learn source and the Well-Architected recommendations SE:05 and SE:08. It names the module that sets it and guardrail `GR-004`. That guardrail has a Checkov check, an OPA policy, their tests and an Azure Policy definition.

In the [recorded Azure test](../../infra/tests/azure/event-hubs/evidence-2026-12-11.md), the kit turned local authentication on by hand. Terraform's plan showed one change, and `check_as_built.py` failed on `EH-STD-004` ("properties.disableLocalAuth is false, expected true"). After the fix plan was applied, the plan showed no changes and the as-built check passed again.

What that run didn't prove: the Azure Policy definition wasn't assigned, so runtime policy wasn't tested, and one run in one region isn't a production verification.

## How this relates to other work

| Project | What it does | Relationship here |
| --- | --- | --- |
| [Cloud Adoption Framework](https://learn.microsoft.com/azure/cloud-adoption-framework/) and Azure landing zones | Microsoft's method and reference platform for adopting Azure | Reference architectures cite them. This repository doesn't replace either one |
| [Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/) | Microsoft's design recommendations by pillar | Standard lines cite the recommendation behind them |
| [Azure Verified Modules](https://azure.github.io/Azure-Verified-Modules/) | Microsoft-supported Terraform and Bicep modules | Used and pinned where one fits |
| [Enterprise Policy as Code](https://github.com/Azure/enterprise-azure-policy-as-code) | Deploys and manages Azure Policy at scale | Not used or tested here |
| [FINOS CALM](https://calm.finos.org/) | A machine-readable way to exchange architecture models | The hub-spoke pilot generates a [CALM export](../../overlay/synthetic/generated/architecture.calm.json) from YAML. Requirement IDs travel as metadata. [The decision](../adr/0001-architecture-model-format.md) explains the mapping and the separate manual validation. |

This is an independent project. It isn't endorsed by Microsoft, and it isn't a substitute for your own design, security review and operational readiness.
