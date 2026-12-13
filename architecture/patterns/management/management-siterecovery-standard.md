---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Decide whether to replicate a Linux virtual machine between zones

Guidance, version 0.1, 13 December 2026. Proposed owner role is the recovery architect.
**Design only.** No topology is approved. Replication, test failover, cleanup, reprotection and failback are **NOT RUN**.

## Use this pattern?

A failover commit discards recovery point choices. Replication can copy corruption.
Keep an independently recoverable copy before relying on replication.

Consider [management-siterecovery-standard](../../pattern-catalogue.yaml) for one zonal Azure virtual machine (VM) whose service can tolerate regional loss.
Evaluate [zone-to-zone Site Recovery](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-enable-zone-to-zone-disaster-recovery) within the workload's approved region.
Use a separate instance of the [Ubuntu VM profile](../compute/compute-vm-standard.md).
Microsoft excludes disk-level and VM-level backup and restore from this combination. Never attach the [VM Backup profile](management-backup-standard.md) to that source.

**Decision required before implementation.** The recovery authority must confirm whether zone-only recovery meets the failure and residency requirements.
Approve one supported region, a source zone, a different target zone, distinct resource groups, an isolated test network and a compatible independent backup method.
Record the acceptable data loss, recovery time, capacity, encryption controls and authority for cutover and return.
If whole-region recovery or simultaneous VM-level backup is mandatory, reject this profile. No secondary region is assumed.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Only historical records need recovery | Replication may reproduce damage | Assess [backup](management-backup-standard.md) |
| Workers are disposable | Replicating them adds cost and recovery work | Rebuild the [scale set](../compute/compute-vmss-standard.md) and protect durable data |
| The guest cannot tolerate a gap in host encryption | Target protection must be re-established | Assess a preconfigured redundant tier using the [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md) |

Estimate replication fees, cache, replica disks, reserved capacity, recovery traffic and test compute.

### What you supply

There is no deployment root. Treat the following as decision inputs, outside Terraform.

| Input | What to give | From |
| --- | --- | --- |
| Source | VM outputs `id`, `location`, `zone` and `image_urn` plus actual kernel, disk IDs, address inventory and measured write rate | Compute owner |
| Target | Different zone and resource group in the same region, supported VM size, disks, private subnet, names and traffic switch | Network and recovery owners |
| Protection | Approved Recovery Services vault, source cache, agent upkeep, policy, point consistency and independent recovery evidence | Recovery owner |
| Deployer identity | Separate configuration, exercise, cutover, commit and return authority. Validate destination creation rights | Security owner |
| State backend | None yet. Reserve separate protected state if the topology and implementation are approved | Platform owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Use zone-redundant managed source disks or multiple IP addresses | This topology cannot protect that source | Verify one address and supported non-zone-redundant managed disks. Do not remove disks after enabling replication |
| Commit a failover | Earlier Site Recovery points can no longer be selected | Record consumer validation, potential loss and explicit authority before commit |
| Reprotect or fail back | Writes on the original machine may be overwritten | Fence the old writer, recover divergent records and approve the direction before proceeding |

## Logical diagram

The view separates the proposed source, replication path, recovery zone and isolated drill network.

![One zonal VM feeds a replication cache and proposed target disks. The test network is separate from production.](../../diagrams/management-siterecovery-standard-logical.drawio.svg)

The vault controls replication. Replica disks and the test VM serve different purposes.
No placement, capacity reservation or network connection has been made.
[Editable logical view](../../diagrams/management-siterecovery-standard-logical.drawio)

## Assumptions, dependencies and constraints

No workload-specific region or zone is authorised by the reference design.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [VM support matrix](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-support-matrix) | Compute owner | Match Ubuntu 22.04 kernel, Mobility service, generation, Trusted Launch, disk type, change rate and supported target size |
| Encryption at host | Security owner | The setting does not carry over. Resolve temporary exposure before approval. Isolate every test or recovered VM until encryption is re-enabled and verified |
| [Zone-redundant cache](https://learn.microsoft.com/en-us/azure/reliability/reliability-site-recovery) | Storage owner | Check source-region storage, redundancy, identity and firewall compatibility separately from VM disk restrictions |
| Destination readiness | Network owner | Verify spare addresses, private name resolution, route changes, test isolation, quota and reserved capacity or documented allocation risk |
| Control plane | Recovery owner | Confirm the vault location is supported under residency rules and every required endpoint is reachable through approved paths |

Confirm vault placement explicitly within the approved region. The design’s cross-region placement rules do not establish a zonal deployment.
The support matrix excludes cache soft delete. The [shared storage module](../../../infra/terraform/modules/data/blob-storage/main.tf) enables blob and container soft delete.
The storage standard allows a narrow exception for blobs only. Resolve container support and require a dedicated compatible account without weakening shared settings.
A firewalled cache requires trusted services. Resolve GR-001 and the conflict between restricted storage and a user-assigned vault identity before approval.

## Build it

No Terraform module, backend, test fixture or apply command is justified until the decision is recorded.
These offline steps prepare a review. No step enables replication.

1. Read the [VM output contract](../../../infra/terraform/examples/virtual-machines/outputs.tf). Match it to the proposed standalone source. Reject a scale set ID or container group.
2. Check both zones against the supported-region list and compare the workload configuration with the matrix. Record each incompatibility against its owner.
3. Inspect [AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/site_recovery_replicated_vm) and the [same-region provider fixture](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/recoveryservices/site_recovery_replicated_vm_resource_test.go#L1336).
   The provider exposes `target_zone`. Confirm fabric, protection container, mapping, cache and disk support against the approved topology before coding.
4. Review the independent backup and isolated test plan. It worked if every dependency, refusal test, acceptance condition and cleanup owner is recorded.
5. Run `python3 scripts/check_pattern_standards.py` after integration. Confirm this path is registered and independently reviewed. A document check cannot verify Azure support.
6. Stop for the topology decision. A future implementation needs separate authority, negative tests, a saved and reviewed plan and a funded exercise.

## Requirement inheritance

The [Site Recovery standard](../../standards/site-recovery.md) assigns these checks. All remain open.

| ID | Disposition | Reason |
| --- | --- | --- |
| ASR-STD-001 | Inherited | Map source and target subnets, addresses, name resolution and redirection |
| ASR-STD-002 | Inherited | Isolate the drill network and test denied production access |
| ASR-STD-003 | Inherited | Verify configuration, exercise, creation, commit and reprotection privileges |
| ASR-STD-004 | Inherited | Inspect source, cache and target encryption. Reapply host protection before release |
| ASR-STD-005 | Inherited | Require explicit acceptance of zone-only coverage and residency |
| ASR-STD-006 | Inherited | Measure peak demand and confirm available capacity or document allocation risk |
| ASR-STD-007 | Inherited | Select zone-redundant cache where supported. Keep VM disks compatible separately |
| ASR-STD-008 | Inherited | Set the point objective and compare actual age and change rate |
| ASR-STD-009 | Inherited | Time isolated recovery through to a client transaction |
| ASR-STD-010 | Inherited | Prove reverse replication, failback and restored protection separately |
| ASR-STD-011 | Inherited | Require compatible independent recovery of corrupted data |
| ASR-STD-012 | Inherited | Test alerts on unhealthy replication and stale points |
| ASR-STD-013 | Inherited | Investigate changes to networks, plans and replicated items |
| ASR-STD-014 | Inherited | Check support and Mobility service maintenance before onboarding |
| ASR-STD-015 | Inherited | Record separate authorisations for failover and commit |
| ASR-STD-016 | Inherited | Compare cache, storage, capacity and drill charges with the budget |

## Run it

The recovery owner directs exercises. Only the recovery authority can approve a real failover. See the [untested runbook](../../runbooks/site-recovery-operations.md).

| Alert | Signal | Note |
| --- | --- | --- |
| Protection degraded | Replicated item health and point age | Suspend the drill and verify independent recovery |
| Mapping changed | Activity log and expected target subnet | Stop traffic changes until the network owner resolves the difference |

| Change | How to do it safely |
| --- | --- |
| New guest or disk configuration | Recheck support, change rate and recovery impact before rollout |
| Failover and return | Test cleanup separately. Preserve a single writer and verify protection in each direction |

### Well-Architected trade-offs

| Pillar | Choice and consequence |
| --- | --- |
| Reliability | One region limits recovery to compatible zonal failures |
| Security | Independent cutover authority and target checks delay exposure but protect data |
| Cost Optimization | Price target reservations against the cost of delayed allocation |
| Operational Excellence | Rehearse cleanups and return procedures alongside failover |
| Performance Efficiency | Measure write churn, replication lag and application startup time |

## Gaps and limits

No source, destination, policy, capacity or owner decision is approved.
No service-specific Checkov check, Open Policy Agent rule, unit test or Azure Policy definition applies to this unimplemented topology.
The [guardrail register](../../standards/all-resources/coverage.yaml) provides no replication-specific GR-001, GR-002 or GR-003 assurance.
Verify network denial, protected transfer, key access and cost tags on cache, replica and drill resources separately.

## Sources

See [Site Recovery decisions ASR-DEC-001 to ASR-DEC-007](../../reference-architectures/management/azure-site-recovery-platform.md),
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and [source evidence](../../../sources/claims/management-siterecovery-standard.yaml).
Apply [VM](../../standards/virtual-machines.md), [disk](../../standards/managed-disks.md), [backup](../../standards/backup.md),
[storage](../../standards/blob-storage.md), [network](../../standards/virtual-network.md) and [monitoring](../../standards/azure-monitor.md) standards.
