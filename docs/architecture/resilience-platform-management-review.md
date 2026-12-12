# Set 1: resilience and platform management assurance

12 December 2026. Starting main revision: `e03c760809b6199dc4c36a546f15817a6ab2d46c`. Tracks [issue 184](https://github.com/marmigrace/az-aac/issues/184).

Targeted technical assurance of batches 24–25. The review was organised by
reliability, security, observability, deployment engineering, evidence,
diagram and release workstreams within one assistant session. This is not
independent autonomous agent acceptance or a complete product fact audit.

## Findings and corrective changes

| ID | Severity | Architecture and concern | Source and exact anchor | Correction and acceptance evidence still required |
| --- | --- | --- | --- | --- |
| BAK-01 | High | Backup: irreversible immutability is not proof of physical WORM backing. Stopped protection also leaves a future-data gap. | [Immutable vault](https://learn.microsoft.com/en-us/azure/backup/backup-azure-immutable-vault-concept): "locked immutability continues to be enforced by the backup service". | Distinguish region and workload support, monitor new recovery points. Verify actual chosen vault and restore. |
| BAK-02 | High | Backup: MUA does not establish universal destructive-operation or restore coverage. | [Resource Guard](https://learn.microsoft.com/en-us/azure/backup/multi-user-authorization-concept): "the excluded critical operations would apply to all vaults associated with Resource Guard." | Review inherited access and exceptions across associated vaults. Test allowed and denied restore and protected operations. |
| BAK-03 | High | Backup: AKS data support and vault tier eligibility are not universal. | [AKS backup overview](https://learn.microsoft.com/azure/backup/azure-kubernetes-service-backup-overview): "Using the Backup extension is mandatory." [AKS backup matrix](https://learn.microsoft.com/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix): "supports only CSI driver-based persistent volumes." | Add supported tier and volume preconditions and application-level recovery checks. Test representative volumes and target cluster. |
| ASR-01 | High | Site Recovery: normal reprotection is unsupported if original data cannot be used. | [Reprotect](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-reprotect): "doesn't support reprotection if the source virtual machine's data is deleted, corrupted, or inaccessible". | Stop normal retries, preserve data, assess new protection and validate reverse replication. |
| ASR-02 | Medium | Site Recovery: reprotect has network, lock, cost and unprotected-window consequences. | Same [reprotect guidance](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-reprotect): "These are billable, persistent managed disks while they exist". | Review mapping before reprotect and cost of temporary replica disks. Record the time without healthy reverse protection. |
| CS-01 | High | Chaos Studio: dynamic discovery and execution grants can exceed the previously reviewed target inventory. | [Workspace permissions](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspace-permissions): "The scope controls the discovery boundary". | Reconcile exact resource IDs, actions and effective grants before every run. Test a denied target and changed scope. |
| CS-02 | High | Chaos Studio: cancellation is not a recovery procedure during a real outage. | [Reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-chaos-studio): "Prepare recovery runbooks that you can invoke independently of the Workspace". | Define independent recovery access, restore parameters and expected final state. Rehearse in non-production. |
| DW-01 | High | Database watcher: count-only checks can conceal missing monitoring targets or access filtering during retirement migration. | [Telemetry query](https://learn.microsoft.com/en-us/fabric/database/hub/microsoft-sql-query-performance-monitoring-telemetry): "The endpoint returns rows only for resources your account can access". | Per-resource freshness and signal parity checks, permission-denial tests and export reconciliation. |
| DW-02 | High | Database watcher: old alert rules and retained data stores survive retirement and may keep charging. | [Database watcher overview](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview?view=azuresql): "Existing alert rules aren't automatically deleted." | Require replacement alert acceptance, retained-history checks and cost reconciliation. Preserve historical guidance. |
| TD-01 | High | ARM/Bicep: successful or empty what-if may omit resources. | [Bicep what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if): "isn't by itself proof that deployment is safe." | Fail closed on omitted resources, unresolved diagnostics and destructive changes. Recheck revision, scope and deployment identity. |
| TD-02 | High | Deployment stacks: own-group exception is not a general deletion safeguard. | [Deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks): "you delete the managed resource groups and all the resources contained within them." | Inventory all resources and avoid automatic bypass of out-of-sync checks. Rehearse in a disposable scope. |
| TD-03 | High | Blueprints: time-critical migration and unsafe storage of raw exports. | [Retirement](https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement): "December 31, 2026"; "permanently deleted at retirement and can't be recovered." | Confirm export counts, protected storage, secret handling and replacement deny protection before the deadline. No migration performed. |

## Architecture and engineering boundary

- Azure Backup and Site Recovery gain editable logical and deployment Mermaid
  sources. Existing Chaos Studio, Database Watcher and ARM/Bicep logical
  diagrams are updated in place, rather than redrawn as unrelated artefacts.
- Seven source/document pairs checked for exact correspondence. The three
  existing deployment diagrams were read but not modified. Native Draw.io
  views, rendered visual review and independent drawing acceptance are open.
- Existing standard, pattern, module and evidence limitations are retained.
  These five reference architectures are guidance, not tested service
  compositions. No Azure tests, Terraform, policy or workflow changes.
- Existing source approval and maturity fields remain unchanged. The AKS
  backup overview is a candidate, and the matrix is linked to its additional
  consumer. Primary-source verification is targeted, not complete claim coverage.
- The repository plain-writing counting rule is checked against the existing
  baseline for all modified architecture documents. Local full-repository
  validation and visual inspection remain open.
- PRs #179 and #183 are now merged. All five checks on the final #183 head
  passed. This set was reconciled with main at `aa3e6660aef1e705c32ad95d454032c52a06ce33`, preserving
  the merged source registry entries. Its own full CI, owner merge and
  independent review remain required.
