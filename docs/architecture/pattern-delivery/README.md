# Architecture patterns and Terraform delivery

Use one brief per independent working copy. Start with current main, look for
overlap with open work and keep the resulting artefacts separate until integration.
The briefs record the scope at [the planning revision](https://github.com/marmigrace/az-aac/tree/e70659cee1b70178e34299d2975d4e451c4d9e47).
Recheck decisions before use.

| Workstream | Services | Shared dependency |
| --- | --- | --- |
| [Network foundations](../network-foundations/README.md) | Hub and spokes, inspection, Private Link and DNS | Existing networks, service-owned endpoints and separately owned monitoring |
| [Workload platforms](az-aac-01-workloads.md) | Container Apps, Azure SQL, API Management, Azure Files | Supplies the API Management interface to the gateway design |
| [Compute and recovery](az-aac-02-compute-recovery.md) | Virtual machines, scale sets, Container Instances, Backup, Site Recovery | Consumes network and recovery inputs |
| [Connectivity, desktop and AI](az-aac-03-connectivity-ai.md) | Hybrid and edge connectivity, Virtual Desktop, Foundry, AI Search, AI gateway | Consumes the API Management interface and network inputs |

## Integration

Start with the [catalogue completion and Claude handover](completion.md) (13 December 2026, issue #233) and the later [Terraform completion handover](../terraform-completion/244-handover.md) (issue #244) for the remaining profiles, test boundaries and unresolved owner decisions.

Use the [combined review and Claude handover](reconciliation.md) for the three registered batches and the remaining live checks.

One integrator reconciles shared catalogues, coverage, references, ownership
and test evidence. Validate the combined change against the latest main.
Keep approved priorities and recorded evidence intact. [Issue 140](https://github.com/marmigrace/az-aac/issues/140)
concerns delivery order. Parallel preparation grants no deployment authority.
Use the [pattern catalogue](../../../architecture/pattern-catalogue.md) for current maturity.

## Delivery order of the 18 topics without a settled order

[Issue 140](https://github.com/marmigrace/az-aac/issues/140) ranks 18 programme topics for delivery. The register sets `priority` for all 18. Hub-spoke platform, Container Apps, Azure SQL and API Management keep the priorities the owner set earlier (1, 8, 11 and 13). The other 14 take 14 to 27 in the order below. Treat this as the proposed order until the owner confirms it. No batch is released, and parallel preparation grants no deployment authority.

Each batch starts only after the previous batch has an Azure proof recorded in the register. Proof runs in the personal test subscription, costs under $20 and the resource group is deleted afterwards.

| Batch | Topics (priority) | Starts after |
| --- | --- | --- |
| 1. Foundations | Hub-spoke platform (1), Private connectivity (14), Network security and inspection (15) | Issue 38 (state and identities) |
| 2. Prioritised workloads | Container Apps (8), Azure SQL (11), API Management (13), Azure Files (16) | Batch 1 Azure proof |
| 3. Resilience and compute | Backup (17), Site Recovery (18), Virtual Machines (19), VM Scale Sets (20), Container Instances (21) | Batch 2 Azure proof |
| 4. Costly or organisation-specific | Hybrid connectivity (22), Edge traffic management (23), Virtual Desktop (24), Microsoft Foundry (25), AI Search (26), AI gateway (27) | Batch 3 Azure proof |

Priorities 8, 11 and 13 sit below 14 and 15 because the owner set them first. Batch order, not priority number, decides when work starts. ExpressRoute needs a provider, so an Azure proof under $20 is unlikely. Whether it stays in the programme is an owner decision. Defender for Cloud, Azure Policy and Cost Management are not deployable and are not ranked.

The register already lists a module, supporting components or a composition for every one of the 18, so the ranking now orders Azure proof and release, not module writing. The three briefs in this folder cover batches 2, 3 and 4 and match this order.
