---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Managed Disks standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

**Scope** Persistent operating system disks, data disks and their snapshots. Temporary storage is excluded.

What to meet if you provision Managed Disks.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-001 | Must | Block network export on each disk and snapshot outside authorised transfers. | A snapshot exported independently can disclose the entire disk. | Check `NetworkAccessPolicy` is `DenyAll` on both the disk and its snapshots. Verify an export request fails. | `DenyAll`<br>Input `network_access_policy`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview) | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview) |
| MDISK-STD-002 | Must | Use private endpoints for approved disk transfers.<br>Applies when: An import or export is approved. | A publicly reachable transfer path increases exposure of the disk image. | Check private resolution and access from the transfer host. Verify denial outside that network. | None | Any essential public path needs a GR-001 exception with safeguards, approver and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-003 | Must | Restrict disk import and export privileges to approved transfer identities. | An operator could copy database files without a database login. | Review effective permissions and a failed transfer attempt by a routine machine operator. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-disk-storage) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-004 | Must | Check encryption coverage for the selected disk, including its host cache. | An unprotected host cache can expose data outside the persistent disk. | Inspect disk encryption, host cache coverage and key ownership against GR-002. | None | Approved exception only | Our choice |
| MDISK-STD-005 | Must | Keep both disk key versions enabled until key rotation finishes.<br>Applies when: The disk uses customer-managed keys. | Premature key removal can prevent a virtual machine from starting. | Inspect key status and confirm re-wrapping has completed before retiring the prior version. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-006 | Must | Use zone-redundant disks for supported workloads that must survive a zone failure.<br>Applies when: The disk type and region support zone redundancy. | Losing a zone can strand a required disk. | Check disk type and regional support. Verify another host can recover the data within the target. | `true`<br>Input `zone_redundant`<br>Our choice: Keep a copy outside the failed zone. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-storage-disk) |
| MDISK-STD-007 | Must | Require cluster-managed write coordination on shared disks.<br>Applies when: More than one machine attaches to the same disk. | Simultaneous uncoordinated writes can corrupt the file system. | Inspect cluster reservations and confirm a failed node cannot resume writes after takeover. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-shared) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-008 | Must | Keep persistent data disks when deleting their virtual machine. | Deleting the machine can also remove the only copy of application data. | Inspect the attachment deletion setting and the planned deletion scope. | `Detach`<br>Input `delete_option`<br>Our choice: Keep data until the owner authorises disposal. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/delete) |
| MDISK-STD-009 | Must | Test recovery of the complete application disk set. | Independent copies taken at different times can disagree. | Check a restore from a consistent recovery point including keys, attachment order and application integrity. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-010 | Must | Alert on sustained disk saturation. | Throttling can raise application latency before a volume fills. | Check a test alert distinguishes the virtual machine limit from a disk limit. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-metrics) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-011 | Must | Alert on unexpected disk export grants. | An export grant can expose sensitive content without a guest sign-in. | Verify a test grant reaches the security responder with the caller and resource. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-012 | Must | Move existing Azure Disk Encryption workloads and backups to a supported design before 15 September 2028.<br>Applies when: Azure Disk Encryption appears in the live or backup inventory. | After retirement a reboot can leave affected disks locked. | Check the inventory excludes new uses. Verify migrated machines boot and protected copies restore. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview) |
| MDISK-STD-013 | Must | Move Standard hard disk drive operating system disks to supported solid-state disks before 8 September 2028.<br>Applies when: An operating system uses a Standard hard disk drive. | Automatic conversion can disrupt the workload. | Confirm the operating system disk inventory contains no retiring types. Record a successful boot test. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-hdd-os-retirement) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-014 | Must | Reject in-place disk shrink plans.<br>Applies when: Capacity must decrease. | Shrinking an existing disk risks data loss. | Check the change uses a replacement disk with a verified data copy and rollback point. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/expand-disks) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MDISK-STD-015 | Should | Review provisioned capacity against measured disk and machine throughput. | Buying more disk performance cannot fix a lower machine limit. | Compare the host limits and peak demand with the proposed disk cost. | None | Record why | Our choice |
| MDISK-STD-016 | Must | Track retained disks after host removal. | Unowned disks continue to consume budget. | Check every detached disk has an owner, retention reason and review date. | None | Approved exception only | Our choice |
| MDISK-STD-017 | Must | Tag each taggable disk or snapshot resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| MDISK-STD-001 | [managed-disks](../../infra/terraform/modules/data/managed-disks) | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-disks/tests/baseline.tftest.hcl) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| MDISK-STD-002 | You set it | Not checked | None | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| MDISK-STD-003 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| MDISK-STD-004 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| MDISK-STD-005 | You set it | Not checked | None | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| MDISK-STD-006 | [managed-disks](../../infra/terraform/modules/data/managed-disks) | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-disks/tests/baseline.tftest.hcl) | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| MDISK-STD-007 | You set it | Not checked | None | No workload failure drill recorded. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| MDISK-STD-008 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| MDISK-STD-009 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No recovery evidence for this workload. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| MDISK-STD-010 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No test of the alert route for this signal. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| MDISK-STD-011 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| MDISK-STD-012 | You set it | Not checked | None | No automated lifecycle check for this resource. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| MDISK-STD-013 | You set it | Not checked | None | No automated lifecycle check for this resource. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| MDISK-STD-014 | You set it | Not checked | None | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| MDISK-STD-015 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No measured cost record for this deployment. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| MDISK-STD-016 | You set it | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md) | No measured cost record for this deployment. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| MDISK-STD-017 | [managed-disks](../../infra/terraform/modules/data/managed-disks) | Not checked | [managed-disks-operations.md](../../architecture/runbooks/managed-disks-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-disks/tests/baseline.tftest.hcl) | No check confirms approved values against the adopter’s catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 7 |
| Cost Optimization | 3 |
| Operational Excellence | 4 |
| Performance Efficiency | 2 |
