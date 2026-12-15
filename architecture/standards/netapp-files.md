---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# NetApp Files standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision NetApp Files.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-004 | Must | Restrict the delegated subnet to approved clients and service dependencies. | An adjacent workload could reach a volume outside its trust boundary. | Inspect effective rules and routes. Confirm mounts from authorised networks succeed and unapproved networks fail. | None | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-netapp-files) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-005 | Must | Remove unnecessary root access from Network File System (NFS) exports.<br>Applies when: The export offers a Root Access setting. | An authorised client could otherwise write files with unrestricted ownership. | Check client ranges and export rule order. Confirm an unapproved root user cannot write as root. | `false`<br>Input `allow_root_access`<br>Our choice: Deny remote root privileges unless a workload needs them. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-configure-export-policy) |
| ANF-STD-006 | Must | Test identity mapping before sharing a volume across protocols.<br>Applies when: Clients share the volume over multiple protocols. | The same account can receive inconsistent permissions from different clients. | Compare permitted and denied file operations for mapped accounts on each protocol against the selected security style. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-007 | Must | Require Kerberos privacy for NFS mounts.<br>Applies when: The volume serves NFS clients. | Authentication alone can leave file contents visible on the network. | Check each mount negotiates NFS version 4.1 with krb5p and a weaker mount fails. | `krb5p`<br>Input `nfs_security`<br>Our choice: Require confidentiality on the file path. | A legacy NFS client needs a GR-002 exception with compensating controls, owner and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-data-encryption) |
| ANF-STD-008 | Must | Require encrypted Server Message Block (SMB) sessions.<br>Applies when: The volume serves SMB clients. | Unencrypted file traffic can reveal sensitive data. | Inspect negotiated session encryption on each supported client type and confirm cleartext access fails. | `true`<br>Input `smb_encryption`<br>Our choice: Protect file contents between server and client. | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-data-encryption) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-009 | Must | Test recovery outside the primary availability zone.<br>Applies when: The workload must survive a zone outage. | A single volume cannot move between zones. | Check target capacity and demonstrate client access to a secondary copy during a simulated primary outage. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-netapp-files/manage-availability-zone-volume-placement) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-001 | Must | Require data owner approval before reverting a volume to a snapshot.<br>Applies when: Operators plan an in-place revert. | Reverting discards newer data and snapshots. | Match the signed recovery request to the volume, snapshot time, affected clients and accepted loss. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-revert-volume) |
| ANF-STD-002 | Must | Test recovery of protected data to a new volume.<br>Applies when: The volume uses vaulted backup. | A backup restore needs a separate target and clients may fail to reconnect. | Restore a backup, mount the new volume and compare file contents, permissions and elapsed time with the recovery criteria. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-restore-new-volume) |
| ANF-STD-003 | Must | Keep an independent recovery copy of data that cannot be rebuilt. | Losing the source volume can also remove its local recovery points. | Confirm the copy survives loss of the original volume and meets [your: recovery point target]. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-010 | Must | Alert the volume operator before file count or space limits stop writes. | Free bytes can hide exhaustion of the file count allowance. | Check both thresholds against growth and response time. Verify sample alerts identify the affected volume. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-011 | Must | Enable file access logs for critical volumes.<br>Applies when: The selected protocol supports file access logging on a critical volume. | Operators may be unable to identify the account behind unexpected file changes. | Make a test file change and confirm the retained event identifies the actor and target. | `true`<br>Input `file_access_logs`<br>Our choice: Retain evidence for access investigations. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-netapp-files) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-012 | Must | Block replacement of an in-use volume until consumers approve migration. | Recreation can destroy the only working copy. | Check the change plan for deletion or replacement and obtain a validated copy and cutover record before proceeding. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-013 | Should | Test encrypted client traffic before changing the pool service level. | A cheaper tier can leave clients waiting on file operations. | Compare peak throughput and latency with the agreed workload profile on the target tier. | None | Record why | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ANF-STD-014 | Must | Tag each eligible account, pool or volume at creation under GR-003. | Missing ownership obscures file service costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ANF-STD-001 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No revert approval or rehearsal is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ANF-STD-002 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No backup restore or remount test exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ANF-STD-003 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No protection inventory covers required data. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ANF-STD-004 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No test covers delegated subnet paths. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ANF-STD-005 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md), [volumes.tf](../../infra/terraform/modules/data/netapp-files/volumes.tf), [volumes.tftest.hcl](../../infra/terraform/modules/data/netapp-files/tests/volumes.tftest.hcl) | The NFS 4.1 profile disables root access and requests Kerberos privacy. Verify negotiated protection and denial of privileged writes on actual clients. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ANF-STD-006 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No cross-protocol permissions test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ANF-STD-007 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md), [volumes.tf](../../infra/terraform/modules/data/netapp-files/volumes.tf), [volumes.tftest.hcl](../../infra/terraform/modules/data/netapp-files/tests/volumes.tftest.hcl) | The NFS 4.1 profile disables root access and requests Kerberos privacy. Verify negotiated protection and denial of privileged writes on actual clients. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ANF-STD-008 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No SMB encryption test exists. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ANF-STD-009 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No zone recovery test exists. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| ANF-STD-010 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No capacity alert tests exist. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| ANF-STD-011 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No file access event has been verified. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ANF-STD-012 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No replacement guard has been demonstrated. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ANF-STD-013 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md) | No tier comparison exists. | [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| ANF-STD-014 | You set it | Not checked | [netapp-files-operations.md](../../architecture/runbooks/netapp-files-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/netapp-files/tests/baseline.tftest.hcl) | The test covers account and pool tags. Verify volume tags and reconcile actual charges with approved values separately. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 6 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 1 |
