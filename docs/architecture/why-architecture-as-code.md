# Why architecture as code

The design thinking behind this repository, for anyone deciding whether its approach fits their platform. The [README](../../README.md) says what is here and [Coverage](../../COVERAGE.md) says how far each service has got.

## The problem

An architecture diagram tells you what should exist. It can't tell you whether the platform you deployed still meets the design. Azure guidance mostly stops at that diagram. Someone still decides what a good Key Vault or Event Hubs namespace looks like, writes the Terraform and hopes nobody changes it by hand. When the design and the platform drift apart, nobody finds out until an audit or an incident.

The aim here is to make each design requirement something a check can point at, and fail on.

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

**Patterns are the paved road**, the supported way to build a service. A team that picks a pattern gets the Terraform, the checks and the runbook together, with the requirements already traced. A team that needs something different can see exactly which lines it has to meet another way.

**Platform and workload own different things.** A pattern's input table names a recommended owner for each setting, platform or workload. The roles are recommendations, not appointments. Guardrails (`GR-xxx`) apply to every resource.

**Decisions stay with their reasons.** A debatable choice, such as hub-spoke networking with Private Link or immutable container promotion, gets a [decision record](../../architecture/standards/decisions/README.md) with the options and trade-offs. Changing the decision means changing the record, so the reasoning doesn't get lost.

**Reuse before writing.** Terraform prefers a version-constrained [Azure Verified Module](https://azure.github.io/Azure-Verified-Modules/) where one fits. The Event Hubs module, for example, wraps the Azure Verified Module for a namespace. Standard lines cite Microsoft Learn and the [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/) recommendations behind them.

**Check early, then check again.** Checkov and OPA test the Terraform plan in the pull request, before anything is deployed. The matching Azure Policy definition checks the same guardrail at runtime once an organisation assigns it. A test kit deploys a pattern to a test subscription, reads it back against the standard with `scripts/check_as_built.py`, makes a change by hand to prove the drift is caught, and tears it down. The Azure Policy definition isn't part of that run.

**Evidence has a date and a cost.** An Azure test evidence file records what passed, what was changed by hand, how long it took and an estimate of what it cost. The Event Hubs run on 11 December 2026 took about 14 minutes and cost an estimated under A$1, not read from a bill. A service counts as tested only when such a record exists.

## One requirement, end to end

`EH-STD-004` in the [Event Hubs standard](../../architecture/standards/event-hubs.md) says to disable shared access signature (SAS) authentication so clients use Microsoft Entra ID. The line cites its Microsoft Learn source and the Well-Architected recommendations SE:05 and SE:08. It names the module that sets it and guardrail `GR-002`. That guardrail has a Checkov check, an OPA policy, their tests and an Azure Policy definition.

In the [recorded Azure test](../../infra/tests/azure/event-hubs/evidence-2026-12-11.md), the kit turned local authentication on by hand. Terraform's plan showed one change, and `check_as_built.py` failed on `EH-STD-004` ("properties.disableLocalAuth is false, expected true"). After the fix plan was applied, the plan showed no changes and the as-built check passed again.

What that run didn't prove: the Azure Policy definition wasn't assigned, so runtime policy wasn't tested, and one run in one region isn't a production verification.

## How this relates to other work

| Project | What it does | Relationship here |
| --- | --- | --- |
| [Cloud Adoption Framework](https://learn.microsoft.com/azure/cloud-adoption-framework/) and Azure landing zones | Microsoft's method and reference platform for adopting Azure | Reference architectures cite them. This repository doesn't replace either one |
| [Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/) | Microsoft's design recommendations by pillar | Standard lines cite the recommendation behind them |
| [Azure Verified Modules](https://azure.github.io/Azure-Verified-Modules/) | Microsoft-supported Terraform and Bicep modules | Used and pinned where one fits |
| [Enterprise Policy as Code](https://github.com/Azure/enterprise-azure-policy-as-code) | Deploys and manages Azure Policy at scale | Not used or tested here |
| [FINOS CALM](https://calm.finos.org/) | A machine-readable way to describe architectures | Not used. Standards here are Markdown and YAML registers |

This is an independent project. It isn't endorsed by Microsoft, and it isn't a substitute for your own design, security review and operational readiness.
