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
