---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Automation platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; management domain
with identity, networking, security and governance dependencies. Owner and
review unverified.

Use [Azure Automation](https://learn.microsoft.com/azure/automation/overview)
to run scheduled or event-driven operational tasks as runbooks, in Azure or on
hybrid machines. Infrastructure provisioning in this repository uses Terraform,
not runbooks.

The platform owner maintains Automation accounts, workers, identities and logs.
Runbook owners own the code, its permissions and its failure handling. Task
inventory, regions, schedules and support targets are inputs the adopting
organisation supplies.

## Capabilities

The [overview](https://learn.microsoft.com/azure/automation/overview) describes
graphical, PowerShell and Python runbooks, schedules, webhooks, shared assets,
source control integration, Azure RBAC and audit logs. Azure Monitor action
groups can start a runbook from an alert.

The [authentication overview](https://learn.microsoft.com/azure/automation/automation-security-overview)
recommends managed identities for runbooks. User-assigned identities are
supported for cloud jobs only.

A [Hybrid Runbook Worker](https://learn.microsoft.com/azure/automation/automation-hybrid-runbook-worker)
runs jobs on your own Azure or Azure Arc-enabled machines. The extension-based
worker is the supported platform; the agent-based worker is retired. A group
can hold several workers for availability.

[State Configuration](https://learn.microsoft.com/azure/automation/automation-dsc-overview)
retires on 30 September 2027. Microsoft directs users to Azure Machine
Configuration. Do not onboard new machines to State Configuration.

## Topology, flows and decisions

**Diagram placeholder:** triggers, Automation account, cloud sandbox, hybrid
worker group, managed identity, target resources and logs. No figure exists.
Triggers and webhooks enter a boundary that holds privileged access to targets.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| AA-D1 | Use managed identities with least privilege; separate duties may need separate accounts. |
| AA-D2 | Use hybrid workers only where a task needs local or private network access; you then patch and secure those machines. |
| AA-D3 | Keep runbooks in source control with review; portal edits become temporary. |
| AA-D4 | Make runbooks safe to rerun and alert on failed or missing jobs; this adds development effort. |

AA-T1: a compromised runbook or webhook uses its identity to change resources
(AA-D1, AA-D3). Security tests denied actions and reviews triggers.
AA-T2: a job fails silently or runs twice (AA-D4). Operations tests failure
alerts and reruns. Formal threat model and risk acceptance are absent.

## WAF and operations

Reliability: define retry and manual fallback for each task (AA-D4). Security:
protect assets and paths under [GR-002](../../guardrails/GR-002-encryption-and-tls.md).
Cost Optimization: jobs are billed by run time, with some free minutes per
subscription; check current pricing and tag under
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). Operational
Excellence: forward job and audit logs to the
[monitoring platform](azure-monitor-platform.md). Performance Efficiency: check
sandbox limits before long or heavy jobs.

Onboard a task with an owner, identity scope and test run. On offboarding,
remove schedules, webhooks, role assignments and workers.

## Terraform and controls

Azure Verified Modules lists a
[Terraform resource module for Automation accounts](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/).
This repository implements no Automation module, pattern or policy. Guardrail
coverage, private connectivity and disaster recovery are unverified.

## Sources and open items

AA-SRC-001 to 004 are the four Microsoft Learn pages linked under capabilities,
opened and checked 2026-12-08. The module index is outside Microsoft Learn,
checked the same day.

- AA-OPEN-001: operations owners list tasks and compare other options.
- AA-OPEN-002: owners find and plan migration for State Configuration use.
- AA-OPEN-003: engineering establishes deployment and policy coverage.
