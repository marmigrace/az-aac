---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Azure Files standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Azure Files.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-001 | Must | Disable public network access to the file storage account.<br>Applies when: This standard covers classic shares under `Microsoft.Storage`. Assess `Microsoft.FileShares` separately. | A public route allows connection attempts from outside the trusted network. | Inspect the access setting. Confirm that an external connection fails while a private client succeeds. | `false`<br>Input `public_network_access`<br>Our choice: Keep the data path inside approved networks. | For essential public access, record a GR-001 exception with safeguards, approver and expiry. Record a check skip where a policy blocks the exception. | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-files) |
| AFS-STD-002 | Must | Use the file service private endpoint for authorised mounts. | A private endpoint for another storage service cannot establish the required file path. | Resolve the file service name from each client network. Confirm mounts use the approved private address. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-files) |
| AFS-STD-003 | Must | Limit Network File System (NFS) mounts to trusted hosts.<br>Applies when: The share uses NFS. | Network authentication can expose an entire share to a compromised client network. | Check allowed hosts can mount. Confirm a host outside the trust boundary cannot mount. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-networking-overview) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-004 | Must | Require identity-based access for Server Message Block (SMB) clients.<br>Applies when: The share uses SMB. | Account keys can bypass individual accountability. | Check effective share and directory permissions. Confirm the user cannot read an unauthorised directory. | None | Where tooling requires an account key, record a GR-002 exception with rotation, monitoring and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-active-directory-overview) |
| AFS-STD-005 | Must | Enable root squash for NFS mounts.<br>Applies when: The share uses NFS. | Client administrators could otherwise exercise root privileges on shared data. | Check the share setting. Verify a root request maps to the anonymous user. | `RootSquash`<br>Input `root_squash`<br>Our choice: Limit the authority of client administrators. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/nfs-root-squash) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-006 | Must | Require encrypted SMB sessions.<br>Applies when: The share uses SMB. | A private network can still carry unencrypted file content. | Check effective SMB encryption settings. Verify negotiated channel encryption and rejection of an unencrypted client. | `true`<br>Input `smb_encryption_required`<br>Our choice: Prevent clear text file access. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/files-encryption-in-transit) |
| AFS-STD-007 | Must | Require Transport Layer Security for NFS mounts.<br>Applies when: The share uses NFS. | An unencrypted mount exposes file content to interception. | Verify the client uses an encrypted tunnel and the share rejects a plaintext mount. | `true`<br>Input `nfs_encryption_required`<br>Our choice: Protect the mount even inside a private network. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/files-encryption-in-transit) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-008 | Must | Choose zone-redundant storage where the region and share type support it. | One zone outage can interrupt every mounted application. | Inspect effective redundancy and the client remount test after a simulated interruption. | `ZRS`<br>Input `storage_redundancy`<br>Our choice: Keep data available across zones in the selected region. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-files) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-009 | Must | Enable share soft delete for the approved recovery period.<br>Applies when: The share is a classic SMB or NFS share under `Microsoft.Storage`. | Accidental share deletion can remove all files at once. | Check retention against the agreed window. Verify a deleted test share can be restored. | `7` days<br>Input `share_delete_retention_days`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-prevent-file-share-deletion). Extend retention when the recovery window requires it. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-prevent-file-share-deletion) |
| AFS-STD-010 | Must | Test recovery of overwritten files including permissions. | Share soft delete alone does not recover an overwritten file. | Restore a prior file from a snapshot or protected copy and compare contents and permissions with the original. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/files-data-protection-overview) |
| AFS-STD-011 | Must | Protect eligible SMB shares with Azure Backup.<br>Applies when: The SMB configuration supports Azure Backup. | A compromised account can leave local recovery copies unusable. | Check the protection policy, latest recovery point and a successful isolated restore. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/files-data-protection-overview) |
| AFS-STD-012 | Must | Keep a separately protected recovery copy of NFS data.<br>Applies when: The share uses NFS. | Loss of the storage account can remove snapshots alongside the data. | Check independent copy ownership and a timed restore including owner and mode bits. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-013 | Must | Alert on sustained share throttling. | Storage limits can stall otherwise healthy applications. | Check a test threshold breach reaches the operator with the affected account and share. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-014 | Must | Alert on unauthorised changes to share access. | A new network rule can expose NFS data without changing file permissions. | Check a simulated access change reaches the security team. | None | Approved exception only | Our choice |
| AFS-STD-015 | Must | Enable Defender for Storage.<br>Applies when: The account and protocol are eligible. Confirm SMB coverage separately from NFS. | Suspicious activity can go unnoticed without active protection. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. | `true`<br>Input `defender_enabled`<br>Our choice: Detect suspicious activity on supported deployments. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/support-matrix-defender-for-storage) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-016 | Must | Choose one supported mount protocol for each share. | A client expecting a different protocol cannot use the same share. | Check each client version and mount test against the chosen protocol. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-017 | Must | Test client remounts before changing storage account security settings. | A shared setting can break mounts on unrelated shares. | Inspect compatibility results for every affected share and the rollback record. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AFS-STD-018 | Should | Choose the billing model from measured capacity and transaction demand. | A low-capacity share can still generate high transaction charges. | Compare peak throughput, transaction counts and retained snapshots against eligible pricing models. | None | Record why | Our choice |
| AFS-STD-019 | Must | Tag each taggable file storage resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | None | Any deviation needs a GR-003 decision with an owner and review date. A blocked plan also needs a recorded check skip. | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| AFS-STD-001 | [azure-files](../../infra/terraform/modules/data/azure-files) | GR-001 | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | The Blob checks inspect azurerm_storage_account settings only. They cannot prove client behaviour or cover other providers. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AFS-STD-002 | [azure-files](../../infra/terraform/modules/data/azure-files) | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AFS-STD-003 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No end-to-end network test for this path. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| AFS-STD-004 | [azure-files](../../infra/terraform/modules/data/azure-files) | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AFS-STD-005 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AFS-STD-006 | [azure-files](../../infra/terraform/modules/data/azure-files) | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| AFS-STD-007 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| AFS-STD-008 | [azure-files](../../infra/terraform/modules/data/azure-files) | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| AFS-STD-009 | [azure-files](../../infra/terraform/modules/data/azure-files) | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AFS-STD-010 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AFS-STD-011 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AFS-STD-012 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AFS-STD-013 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No test of the alert route for this signal. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| AFS-STD-014 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| AFS-STD-015 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:08](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response) |
| AFS-STD-016 | [azure-files](../../infra/terraform/modules/data/azure-files) | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No automated lifecycle check for this resource. | [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing) |
| AFS-STD-017 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md) | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AFS-STD-018 | You set it | Not checked | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | No measured cost record for this deployment. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| AFS-STD-019 | [azure-files](../../infra/terraform/modules/data/azure-files) | GR-003 | [files-standard.md](../../architecture/patterns/data/files-standard.md), [azure-files.md](../../architecture/runbooks/azure-files.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) | The Blob checks inspect tag keys on azurerm_storage_account. They miss approved values and some child resources. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 9 |
| Cost Optimization | 2 |
| Operational Excellence | 4 |
| Performance Efficiency | 2 |
