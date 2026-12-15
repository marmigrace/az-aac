---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Data Lake Storage standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

**Stop · ADLS-STD-009** A hierarchical namespace cannot meet the versioning requirement in BLOB-STD-010. Do not adopt this profile until an authorised decision resolves the conflict and a restore proves recovery of overwritten data and permissions.

What to meet if you provision Data Lake Storage.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-001 | Must | Use private endpoints for both the Data Lake and Blob services. | Directory and object operations can take different paths. | Resolve both service names privately. Test a directory operation and a blob read from each permitted network. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/common/storage-private-endpoints) |
| ADLS-STD-002 | Must | Disable public network access to the storage account. | A public route allows connection attempts from outside the trusted network. | Inspect the access setting. Confirm that an external connection fails while a private client succeeds. | `false`<br>Input `public_network_access`<br>Our choice: Keep the data path inside approved networks. | For essential public access, record a GR-001 exception with safeguards, approver and expiry. Record a check skip where a policy blocks the exception. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-003 | Must | Test directory permissions against effective role grants. | An access control list cannot narrow access already granted through a role. | Inspect inherited data roles and conditions. Test an authorised path and a denied sibling path under the same identity. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control-model) |
| ADLS-STD-004 | Must | Disable Shared Key authorisation. | Account keys can bypass the intended directory permissions. | Test an Entra client and confirm a Shared Key request fails. | `false`<br>Input `shared_key_enabled`<br>Our choice: Keep access attributable to individual identities. | Only a time-limited exception under BLOB-STD-002 for a client that cannot use Entra ID. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/common/shared-key-authorization-prevent) |
| ADLS-STD-005 | Must | Block anonymous blob reads. | Public objects could expose the contents of a restricted dataset. | Check the account setting and confirm an anonymous read of a known object fails. | `false`<br>Input `anonymous_access`<br>Our choice: Protect every container against anonymous reads. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-006 | Must | Require secure transfer on the storage account. | Plain text requests can disclose analytics data. | Check secure transfer is required. Confirm an unencrypted request fails. | `true`<br>Input `secure_transfer_required`<br>Our choice: Block unencrypted requests. | BLOB-STD-003 has no exception. A policy skip cannot authorise insecure transfer. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/storage/common/storage-require-secure-transfer) |
| ADLS-STD-007 | Must | Set the minimum Transport Layer Security (TLS) version to 1.2 or higher. | Older protocols expose clients to avoidable risks. | Inspect the effective minimum. Test an older client is refused. | `TLS 1.2`<br>Input `minimum_tls_version`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-minimum-version) | BLOB-STD-003 has no exception. A policy skip alone cannot authorise a weaker minimum. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-minimum-version) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-008 | Must | Use storage redundancy across availability zones. | A zone outage can interrupt ingestion and downstream queries. | Check the deployed redundancy mode protects data across zones in the primary region. | `ZRS`<br>Input `storage_redundancy`<br>Our choice: Keep primary data across zones without assuming another region. | Apply only the grounds allowed by BLOB-STD-004 and document the residual risk. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-009 | Must | Stop adoption until an authorised decision resolves BLOB-STD-010 and alternative recovery has passed testing. | The hierarchical namespace does not support the blob versioning that BLOB-STD-010 requires. | Check the approved standards decision and a successful overwrite recovery exercise. Keep adoption blocked if either is absent. | None | BLOB-STD-010 grants no exception. This profile cannot waive it. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/versioning-overview) |
| ADLS-STD-010 | Must | Test recovery of overwritten files and their permissions from an independent copy. | Soft delete alone cannot recover an overwritten file in this profile. | Restore an earlier file into an isolated path. Compare data, ownership and effective permissions with the recovery record. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview) |
| ADLS-STD-011 | Must | Enable container soft delete for at least seven days. | Deleting a container can remove an entire dataset. | Check the configured retention and a successful test container restore. | `7` days<br>Input `container_retention_days`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-container-enable). Increase retention to match the recovery window. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-container-enable) |
| ADLS-STD-012 | Must | Enable blob soft delete for at least seven days. | Accidental directory deletion can remove all child files. | Check retention and restore a test directory within the window. | `7` days<br>Input `blob_retention_days`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/storage/blobs/data-protection-overview). Increase retention to match the recovery window. | Apply only the separate-account exception in BLOB-STD-005. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/storage/blobs/data-protection-overview) |
| ADLS-STD-013 | Must | Apply a deletion lock to the storage account. | Deleting the entire account can remove local recovery data. | Inspect the effective CanNotDelete lock. Check separate protection for data operations. | `CanNotDelete`<br>Input `account_lock`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/storage/common/lock-account-resource) | BLOB-STD-006 has no exception. A policy skip cannot authorise removal. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/common/lock-account-resource) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-014 | Must | Send Blob service logs to a monitored destination through a diagnostic setting. | An unauthorised directory deletion could go unreported. | Trace a test delete to the destination and its alert recipient. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/monitor-blob-storage) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-015 | Must | Block cross-tenant object replication. | A new replication policy could copy data outside the trusted tenant. | Check the account setting and verify the selected backup method still operates. | `false`<br>Input `cross_tenant_replication`<br>Our choice: Prevent unauthorised copies outside the tenant. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/storage/blobs/security-recommendations) |
| ADLS-STD-016 | Must | Enable Defender for Storage.<br>Applies when: The account hosts production lake data. | Suspicious activity can go unnoticed without active protection. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. | `true`<br>Input `defender_enabled`<br>Our choice: Detect suspicious activity on supported deployments. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-storage-introduction) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-017 | Must | Assign one writing interface to each file instance. | Mixing write interfaces can break file operations. | Check the pipeline inventory and a write test for every file type. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-known-issues) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-018 | Must | Rehearse the one-way account upgrade on a separate test account.<br>Applies when: An existing flat namespace will be upgraded. | The original account cannot revert to a flat namespace after upgrade. | Check tested compatibility and a recovery plan using a separate copy. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/upgrade-to-data-lake-storage-gen2) |
| ADLS-STD-019 | Must | Enable the hierarchical namespace for directory-based analytics.<br>Applies when: Adoption has cleared the BLOB-STD-010 decision and recovery gate. | A flat namespace does not provide the intended directory behaviour. | Check the account setting and a directory rename test. | `true`<br>Input `hierarchical_namespace`<br>Our choice: Support the directory operations required by this profile. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADLS-STD-020 | Should | Test file sizes against a representative analytics query. | Too many small files can increase metadata work and processing cost. | Compare query time, request count and cost before and after compaction. | None | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-best-practices) |
| ADLS-STD-021 | Must | Tag each taggable lake storage resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | None | Any deviation needs a GR-003 decision with an owner and review date. A blocked plan also needs a recorded check skip. | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ADLS-STD-001 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing) |
| ADLS-STD-002 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | GR-001 | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | The Blob checks inspect azurerm_storage_account settings only. They cannot prove client behaviour or cover other providers. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ADLS-STD-003 | You set it | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ADLS-STD-004 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ADLS-STD-005 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ADLS-STD-006 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | GR-002 | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | The Blob checks inspect azurerm_storage_account settings only. They cannot prove client behaviour or cover other providers. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ADLS-STD-007 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | GR-002 | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | The Blob checks inspect azurerm_storage_account settings only. They cannot prove client behaviour or cover other providers. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ADLS-STD-008 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| ADLS-STD-009 | You set it | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md) | No decision resolves the versioning conflict or proves equivalent recovery. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ADLS-STD-010 | You set it | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ADLS-STD-011 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ADLS-STD-012 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ADLS-STD-013 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ADLS-STD-014 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | Verify Blob operations arrive at the chosen workspace and test the alert route. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ADLS-STD-015 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | Verify the deployed account rejects an attempted cross-tenant replication policy. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| ADLS-STD-016 | You set it | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:08](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response) |
| ADLS-STD-017 | You set it | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md) | No automated lifecycle check for this resource. | [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing) |
| ADLS-STD-018 | You set it | Not checked | None | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ADLS-STD-019 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | No change rehearsal for this configuration. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| ADLS-STD-020 | You set it | Not checked | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md) | No measured cost record for this deployment. | [PE:08](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/optimize-data-performance), [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs) |
| ADLS-STD-021 | [data-lake-storage](../../infra/terraform/modules/data/data-lake-storage) | GR-003 | [data-lake-storage-operations.md](../../architecture/runbooks/data-lake-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl) | The Blob checks inspect tag keys on azurerm_storage_account. They miss approved values and some child resources. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 10 |
| Cost Optimization | 2 |
| Operational Excellence | 6 |
| Performance Efficiency | 1 |
