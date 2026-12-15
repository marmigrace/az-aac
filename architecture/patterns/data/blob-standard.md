---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Private shared object storage with Azure Blob Storage

## Document information

| Field | Value |
| --- | --- |
| Status and version | Guidance, 0.2. Terraform example and partial policy checks. No live deployment evidence. |
| Catalogue name | `data-blob-standard` |
| Domain | Data; dependencies on networking, security, management and governance |
| Owner | Storage platform owner (recommended role; not appointed) |
| Last reviewed | 12 December 2026. Checked protection settings, deployment inputs and policy coverage. |

## Business need and platform outcome

Workload teams need object storage without each designing access and protection
from scratch. Blob Storage is designed to store massive amounts of unstructured
data such as text, binary data, documents, media files and application backups
([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
This pattern recommends a storage account baseline reached privately,
authorised with Microsoft Entra ID and protected against deletion. The adopting
organisation supplies the business case, targets and approvals.

## Applicability and boundaries

Use it when consumers need object interfaces and their clients support Entra
authorisation and a private network path. Do not use it for:

- file shares or attached block storage (see the
  [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md));
- a data lake with a hierarchical namespace (see the
  [Data Lake Storage Gen2 design](../../reference-architectures/data/azure-data-lake-storage-gen2-platform.md));
- a workload data model, application integration or a migration plan.

Redundancy applies to the whole storage account, not to individual containers
([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
Data that needs different redundancy needs a different account. The
[Blob Storage reference architecture](../../reference-architectures/data/azure-blob-storage-platform.md)
gives the platform context.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams use blob interfaces with Entra identities. API and SDK versions to be tested. | Platform and consumer roles; agreement unverified. |
| Variants and prerequisites | Region, redundancy, access tier, classification, identity, network path and recovery needs are inputs. | Consumer and platform roles. |
| Expectations | Availability, RPO, RTO, retention, capacity and price are your inputs. | No service level evidence. |
| Responsibilities | Platform operates the account baseline; consumers own data, access requests and application tests. | Responsibility agreement unverified. |

## Data loss and one-way choices

Read these before the design detail.

| Action or choice | Effect | Recommended guard |
| --- | --- | --- |
| Deleting the storage account | Its containers and blobs are not recoverable by soft delete ([soft delete](https://learn.microsoft.com/azure/storage/blobs/soft-delete-blob-overview)). | Put a `CanNotDelete` lock on the account and use Azure Backup vaulted backup, which protects against accidental or malicious deletion of blobs or the account ([blob backup](https://learn.microsoft.com/azure/backup/blob-backup-overview)). Operational backup stores data in the source account and does not recover a deleted account. |
| Relying on the account lock | A lock does not stop containers or blobs being deleted or overwritten ([data protection](https://learn.microsoft.com/azure/storage/blobs/data-protection-overview)). | Add soft delete and recovery measures. |
| Unplanned failover | Geo-replication is asynchronous, so recent writes can be lost. The account becomes locally redundant until geo-redundancy is enabled again ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)). Conversion of such an account to ZRS or GZRS is not supported ([redundancy migration](https://learn.microsoft.com/azure/storage/common/redundancy-migration)). | Agree who decides to fail over. Never drill with unplanned failover on a production account. See [availability and recovery](#availability-and-recovery). |
| Enabling soft delete on a flat-namespace account | Blocks upgrade to a hierarchical namespace, and operations on the DFS endpoint fail ([soft delete](https://learn.microsoft.com/azure/storage/blobs/soft-delete-blob-overview)). To upgrade, disable soft delete, upgrade, then re-enable it. New deletions lose this protection while it is off. Previously soft-deleted blobs keep their original recovery window. | Decide the namespace before enabling protection. |
| Infrastructure (double) encryption | The account-level setting can only be set at creation ([secure storage](https://learn.microsoft.com/azure/storage/common/secure-storage)). On an existing account it can be enabled for a new encryption scope ([infrastructure encryption](https://learn.microsoft.com/azure/storage/common/infrastructure-encryption-enable)). | Decide before creating the account. |
| Disabling a customer-managed key | Read and write operations listed by Microsoft fail with 403 until the key is restored; unlisted data operations can still proceed ([customer-managed keys](https://learn.microsoft.com/azure/storage/common/customer-managed-keys-overview)). | Protect key permissions and monitor key state. Do not use key disablement as a full data freeze. |
| Account type and performance tier | Treat as fixed at creation (unverified). | Choose from a measured profile before creating the account. |
| Changing redundancy with archived blobs | Archived blobs must be rehydrated first ([access tiers](https://learn.microsoft.com/azure/storage/blobs/access-tiers-overview)). | Plan time and cost before the change. |

## Requirements and traceability

BLS-REQ-001 to 006 are design requirements derived from the catalogue entry and
repository guardrails. No owner has agreed them.

| Source ID | Source | Verification |
| --- | --- | --- |
| BLS-SRC-001 | [Pattern catalogue](../../pattern-catalogue.md), entry `data-blob-standard`. | Repository file; not a business approval. |
| BLS-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository requirements. |
| BLS-SRC-003 | Facts file `sources/claims/blob-standard.yaml`. | Historical excerpts. The network FAQ for C23 could not be verified. Use the private endpoint guidance below. |

| ID | Requirement and source | Response | Acceptance and validation |
| --- | --- | --- | --- |
| BLS-REQ-001 | Provide a shared object interface (BLS-SRC-001). | BLS-DEC-001 | Consumer client tests; not run. |
| BLS-REQ-002 | Restrict network access (BLS-SRC-002). | BLS-DEC-002 | Private access works and public access fails; not run. |
| BLS-REQ-003 | Use identity-based access and encryption (BLS-SRC-002). | BLS-DEC-003 | Anonymous, Shared Key and plain HTTP requests fail; not run. |
| BLS-REQ-004 | Survive agreed failures and recover data (BLS-SRC-001). | BLS-DEC-004 | Restore exercises, and failover drills that do not harm production; targets are your inputs. |
| BLS-REQ-005 | Plan capacity and allocate cost (BLS-SRC-001, 002). | BLS-DEC-005 | Load profile, quotas and tags checked; not run. |
| BLS-REQ-006 | Monitor and operate the account (BLS-SRC-001). | BLS-DEC-006 | Logs and alerts reach responders; not run. |

## Platform architecture

### Topology and flows

**Private Blob Storage, logical view.** Maturity: guidance; not deployed.
Version 0.2, 2026-12-12; owner as above. Related:
[private connectivity pattern](../networking/privatelink-standard.md).
[Source](../../diagrams/blob-standard-logical.mmd).

```mermaid
flowchart TB
  client["Workload with managed identity"]
  identity["Microsoft Entra ID"]
  dns["DNS resolver with access to the private zone"]
  subgraph subnet["Client network"]
    pe["Blob private endpoint"]
  end
  subgraph storage["Storage service"]
    account["Blob Storage account"]
  end
  client -->|"Get token"| identity
  client -->|"Resolve account name"| dns
  client -->|"HTTPS"| pe
  pe -->|"Private Link"| account
  operator["Operator"] -->|"Manage settings"| arm["Azure Resource Manager"]
  arm -->|"Configure"| account
  account -->|"Blob resource logs"| logs["Log Analytics workspace"]
  backup["Azure Backup"] -.->|"Separate vaulted protection"| account
```

The workload requests a token and resolves the normal service name.
Only the endpoint sits in the client network. The module configures the
diagnostic setting. The dashed path needs separate backup configuration.

### Components, standards and interfaces

| Component | Recommended baseline | Owner role |
| --- | --- | --- |
| Storage account | Standard general-purpose v2 with ZRS; Premium Block Blob is a [separate variant](#alternatives-and-variants) | Storage platform |
| Private connectivity | Private endpoint and DNS per [private connectivity pattern](../networking/privatelink-standard.md); public access disabled | Network platform |
| Authorisation | Entra ID with managed identities; Shared Key and anonymous access disallowed | Identity and consumer |
| Protection | Blob and container soft delete, `CanNotDelete` account lock | Storage platform and data owner |
| Backup vault | Azure Backup vaulted backup, with its own access control. The data owner decides vault soft delete and immutability. Retention and restore target are inputs; the role assignment on the account is unverified | Data protection owner (recommended) |
| Telemetry | Diagnostic setting on the blob service and alerts | Monitoring |

Zone redundancy is available for Standard general-purpose v2 and Premium Block
Blob accounts
([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
Check zone support in your region.

### Network access

- Storage accounts accept connections from any network by default
  ([default network access](https://learn.microsoft.com/azure/storage/common/storage-network-security-set-default-access)).
- A private endpoint does not block the public endpoint. Each storage service
  you access needs its own private endpoint
  ([storage private endpoints](https://learn.microsoft.com/azure/storage/common/storage-private-endpoints)).
- Reading the secondary region privately needs a second private endpoint for
  the secondary; failover itself does not
  ([storage private endpoints](https://learn.microsoft.com/azure/storage/common/storage-private-endpoints)).
  That covers the storage side only. Regional recovery also needs a client
  network, private endpoint and DNS answer in the recovery region, with a named
  owner and a test. See the
  [Private Link recovery section](../networking/privatelink-standard.md#availability-and-recovery).
- The example disables public access at creation. Prepare the subnet, DNS zone,
  network links and client routing first. For an existing public account, test
  the private path before switching off the public endpoint
  ([storage private endpoints](https://learn.microsoft.com/azure/storage/common/storage-private-endpoints)).
- Disabling public access after using selected networks leaves resource
  instance rules and trusted service exceptions in effect
  ([network security limitations](https://learn.microsoft.com/azure/storage/common/storage-network-security-limitations)).
  Review and remove those you do not need.

### Identity and encryption

- Microsoft recommends Entra ID with managed identities for blob requests, and
  disabling anonymous access on all accounts
  ([authorise data access](https://learn.microsoft.com/azure/storage/common/authorize-data-access)).
- Shared Key is permitted unless explicitly disallowed. Once disallowed,
  service SAS and account SAS requests to Blob Storage are not permitted
  ([prevent Shared Key](https://learn.microsoft.com/azure/storage/common/shared-key-authorization-prevent)).
  Inventory clients that use keys or SAS first.
- Data is encrypted at rest by default with Microsoft-managed keys
  ([secure storage](https://learn.microsoft.com/azure/storage/common/secure-storage)).
- Customer-managed keys need soft delete and purge protection on the key vault
  ([configure customer-managed keys](https://learn.microsoft.com/azure/storage/common/customer-managed-keys-configure-existing-account)).
- Set the minimum TLS version to 1.2, the recommended minimum. TLS 1.3 cannot
  currently be enforced as the minimum
  ([minimum TLS version](https://learn.microsoft.com/azure/storage/common/transport-layer-security-configure-minimum-version)).
- Set [secure transfer](https://learn.microsoft.com/azure/storage/common/storage-require-secure-transfer)
  to reject HTTP requests. The module sets `https_traffic_only_enabled = true`
  separately from its minimum TLS version.
- A user delegation SAS remains valid with Shared Key disabled. Limit its
  lifetime and scope, and document how to revoke it.
- Grant data access at container scope with a read or contributor data role,
  such as Storage Blob Data Reader or Storage Blob Data Contributor (role
  permissions unverified). Grant no standing Owner.
- Restrict control-plane roles such as Contributor. Treat them as able to turn
  Shared Key or public access back on, or weaken soft delete (unverified), and
  alert on those changes in the activity log.

### Availability and recovery

- Locally redundant storage (LRS) does not guarantee that data is spread across
  zones. Zone-redundant storage (ZRS) replicates synchronously and loses no
  data in a zone failure; a few seconds of downtime can occur
  ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
- Geo-redundancy works only within Azure paired regions. Replication lag is
  expected to be under 15 minutes but is not guaranteed
  ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
- Customer-managed failover typically completes within 60 minutes. Do not rely
  on Microsoft-managed failover, which is a last resort
  ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
- The example does not enable [point-in-time restore](https://learn.microsoft.com/azure/storage/blobs/point-in-time-restore-overview).
  It needs change feed, versioning and blob soft delete. For eligible block blobs,
  set its restore window at least one day shorter than both the blob soft delete and change feed retention periods.
  Seven days of soft delete allows at most six days of point-in-time restore.
- Soft delete retention is 1 to 365 days. On hierarchical namespace accounts it
  protects against deletes only, not overwrites
  ([soft delete](https://learn.microsoft.com/azure/storage/blobs/soft-delete-blob-overview)).
- Microsoft recommends container soft delete on all accounts with at least
  seven days retention
  ([data protection](https://learn.microsoft.com/azure/storage/blobs/data-protection-overview)).
- Run failover drills on a disposable test account. Never use unplanned
  failover on a production account. Customer-managed planned failover is a
  candidate drill method; its support, behaviour and failback are unverified.
- After an unplanned failover, conversion to zone redundancy is not supported
  (see above). A candidate restore route is a new zone-redundant account, a data
  copy and a client cutover. It is unverified and untested.

The module enables [versioning](https://learn.microsoft.com/azure/storage/blobs/versioning-overview)
on a flat namespace. Its lifecycle rule deletes previous block blob versions
based on their creation time, with a default threshold of 90 days. An old
version can qualify soon after an overwrite. Do not promise 90 days of
recovery from the date of replacement. Size retention against the workload
and test recovery before relying on the rule.

The module does not create a backup vault. Check the
[backup support matrix](https://learn.microsoft.com/azure/backup/blob-backup-support-matrix)
for eligible block blobs, account type, region and restore destination.
Where account loss is in scope, test restoration into a separate account.
Validate content, client permissions and elapsed time before cutover.
An account lock does not stop data operations.

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Subscription, region and account boundaries. | Placement and isolation are your inputs. |
| Identity | Managed identities and data role assignments. | Role permissions not checked. |
| Networking | Subnet, private DNS and client paths, including the recovery region where required. | Untested. |
| Governance | Tags, classification, immutability needs and exceptions. | Immutability configuration not checked. |
| Monitoring | Workspace, alert routing and support hours. | Your inputs. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements
unless a source is cited.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| BLS-DEC-001 | BLS-REQ-001 | Default: one account per workload team and environment. Share an account, with container-scoped data roles, only where teams share one trust boundary, redundancy and protection settings. A trust boundary here means the same data classification and the same people allowed to change account-wide settings. Only the platform role changes those settings. More accounts add quota and operating work. | Recommended; platform architect. |
| BLS-DEC-002 | BLS-REQ-002 | Private endpoint with public access disabled. Needs DNS and a client network path. | Recommended; network and security. |
| BLS-DEC-003 | BLS-REQ-003 | Entra only: disallow Shared Key and anonymous access; require secure transfer; minimum TLS 1.2. Clients needing service or account SAS do not fit. | Recommended; identity and security. |
| BLS-DEC-004 | BLS-REQ-004 | ZRS baseline with blob and container soft delete of at least seven days and a `CanNotDelete` lock. Require vaulted backup where account deletion or ransomware is a threat, subject to the support matrix check; operational backup alone does not meet this. Versioning on, with lifecycle management. Assess point-in-time restore separately. Add geo-redundancy only for a regional recovery need. ZRS excludes the archive tier. | Recommended; service and data owners. |
| BLS-DEC-005 | BLS-REQ-005 | Choose tiers from a measured profile. Review the version expiry threshold before deployment. | Recommended; platform and finance. |
| BLS-DEC-006 | BLS-REQ-006 | Diagnostic setting on the blob service, collecting `StorageRead`, `StorageWrite` and `StorageDelete`, and alerts, before onboarding. An account-level setting alone is not accepted as the data audit. Log volume adds cost. | Recommended; operations. |

The module enables Microsoft Defender for Storage by default. Confirm the cost
and decide whether the workload needs malware scanning. The module has no
malware scanning configuration. Only disable Defender for an accepted
non-production exception under BLOB-STD-011.

### Operator inputs

Use the [example inputs](../../../infra/terraform/examples/blob-storage/variables.tf).
The application and platform teams also agree the recovery targets and operating
responsibilities below.

| Input | Baseline or constraint |
| --- | --- |
| Region and region pair | Required; check zone and redundancy support. |
| Account boundary and classification | BLS-DEC-001 default. |
| Namespace, account type, performance tier, infrastructure encryption | Decide before creation. |
| Redundancy | ZRS; change needs a recorded reason. |
| Soft delete retention | At least seven days, at most 365. |
| Vault owner, backup retention, restore target | Required with vaulted backup. |
| RPO, RTO and recovery region | Required for regional recovery. |
| Data roles, SAS expiry rules, key choice | Required before onboarding. |
| Client subnet, DNS zone, log workspace, alert responders | Required. |
| Tag values and budget | Required. |

### Alternatives and variants

| Option | Fit and trade-off |
| --- | --- |
| ZRS (baseline) | Survives a zone failure. The archive tier is not supported ([access tiers](https://learn.microsoft.com/azure/storage/blobs/access-tiers-overview)). |
| GZRS or RA-GZRS | Adds a paired region; asynchronous, extra cost, no archive tier ([access tiers](https://learn.microsoft.com/azure/storage/blobs/access-tiers-overview)). |
| LRS | Lower resilience; only with recorded acceptance. |
| Premium Block Blob | Only where a measured profile needs it. Zone redundancy is available ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)). Unverified: geo-redundancy options, access tiers and lifecycle tiering, soft delete, point-in-time restore and vaulted backup support. Do not apply BLS-DEC-004 or BLS-DEC-005 to it until checked. If it cannot use geo-redundancy or vaulted backup, design and test a copy to a second account (not designed here). |
| Archive tier | Offline, with retrieval measured in hours ([access tiers](https://learn.microsoft.com/azure/storage/blobs/access-tiers-overview)). Needs a redundancy option that supports it. |
| Custom multiregion copy | For regions without a pair ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)); not designed here. |

### Limits

| Limit | Value and source |
| --- | --- |
| Standard-endpoint accounts per region per subscription | 250 by default, up to 1,000 by self-service quota request ([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)). |
| Standard account capacity | No fixed architectural limit. Contact Microsoft when planning more than 100 PiB ([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)). |
| Private endpoints per account | 200 ([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)). |
| Throughput for one block blob | Can reach the throughput available to the account. Measure with the intended request size and concurrency ([blob targets](https://learn.microsoft.com/azure/storage/blobs/scalability-targets)). |

At a partition limit, the service returns 503 or 500; clients should back off
([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)).
Request, ingress and egress targets differ by region.

### Retirements

- Microsoft states that general-purpose v1 accounts not migrated by October
  2026 are auto-migrated to v2, which may raise bills
  ([GPv1 migration](https://learn.microsoft.com/azure/storage/common/general-purpose-version-1-account-migration-overview)).
  Whether migration has completed is unverified. Check account types and costs.
- Microsoft lists October 2026 as the retirement date for legacy BlobStorage accounts
  ([legacy account migration](https://learn.microsoft.com/azure/storage/common/legacy-blob-storage-account-migration-overview)).
  Check the actual account type and the bill after conversion.
- Microsoft set 3 February 2026 as the end of TLS 1.0 and 1.1 support for Blob
  Storage
  ([TLS migration](https://learn.microsoft.com/azure/storage/common/transport-layer-security-configure-migrate-to-tls2)).
  Check older clients.

## Security and threat model

Assets are objects, credentials, configuration, keys and logs. A formal threat
model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| BLS-RISK-001: public or anonymous exposure | BLS-REQ-002/003; GR-001 | Disable public and anonymous access; review exceptions; security. | Test denial. Misconfiguration can recur. |
| BLS-RISK-002: leaked key or SAS | BLS-REQ-003; GR-002 | Disallow Shared Key; use managed identities; limit user delegation SAS expiry and scope; identity. | Test denial and revocation. A leaked user delegation SAS or compromised identity remains. |
| BLS-RISK-003: deletion, corruption or ransomware | BLS-REQ-004 | Soft delete, lock and vaulted backup; data owner. Operational backup alone does not meet this risk. | Restore not tested; loss since the last recovery point remains possible. |
| BLS-RISK-004: lost or disabled key | BLS-REQ-003; GR-002 | Purge protection and restricted key roles; security. | Recovery not tested. |
| BLS-RISK-005: cost or throughput exhaustion | BLS-REQ-005; GR-003 | Budgets, alerts and account separation; platform and finance. | Load not tested. |
| BLS-RISK-006: control-plane change weakens protection | BLS-REQ-003/004; GR-001/002 | Restrict management roles and alert on account configuration, lock and role changes; security and platform. | Test that a consumer identity cannot change settings. Privileged identities remain. |
| BLS-RISK-007: data copied to another account or tenant | BLS-REQ-002 | Limit source read permissions and delegation grants. The module disables cross-tenant object replication. The preview [copy scope](https://learn.microsoft.com/azure/storage/common/security-restrict-copy-operations) restricts incoming copies at the destination. | Test authorised and denied copies with dummy data. The module cannot prevent all outbound copying. |

## Pattern relationships

| Related item | Fit and gap |
| --- | --- |
| [Private connectivity pattern](../networking/privatelink-standard.md) | Endpoint, DNS and connection approval. |
| [Private Key Vault pattern](../security/private-key-vault.md) | Only if customer-managed keys are required; check the integration needs, including trusted service access. |

## Well-Architected Framework and evidence

Design assessment only, not certification.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | BLS-REQ-004, BLS-DEC-004 | Geo-redundancy costs more; no restore or failover evidence. |
| Security | BLS-REQ-002/003, BLS-DEC-002/003 | Entra only excludes some clients. Test access from real clients. |
| Cost Optimization | BLS-REQ-005, BLS-DEC-005 | See cost drivers below; prices not checked. |
| Operational Excellence | BLS-REQ-006, BLS-DEC-006 | Confirm an alert owner and rehearse the [operating procedure](../../runbooks/blob-storage-operations.md). |
| Performance Efficiency | BLS-REQ-005, BLS-DEC-005 | Workload profile and load tests missing. |

Cost drivers:

- Deleting, overwriting or moving a blob before the tier's minimum days incurs
  an early deletion penalty
  ([plan costs](https://learn.microsoft.com/azure/storage/common/storage-plan-manage-costs)).
- Soft-deleted data is billed at the same rate as active data
  ([soft delete](https://learn.microsoft.com/azure/storage/blobs/soft-delete-blob-overview)).
- Multiregion configurations add replication and secondary storage costs
  ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
- Private endpoints, backup and log retention also need budgeting.

Also price these; the charging basis is unverified:

| Item to price | Input that drives it |
| --- | --- |
| Stored capacity by tier and redundancy | Data volume, tier, redundancy |
| Transactions or operations | Load profile |
| Retrieval from cooler tiers and archive rehydration | Access pattern, restore needs |
| Outbound and inter-region transfer | Client location, geo-redundancy |
| Previous versions and any snapshots | Change rate and retention |
| Backup vault storage and restores | Protected volume and backup retention |
| Defender for Storage, on by default | Security decision |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Agree account boundary, redundancy and protection. | Supply classification, load, identity and recovery needs. | Test access and denial. |
| Monitoring | Create a diagnostic setting; resource logs are not stored without one. Start from Microsoft's recommended alert rules ([monitor Blob Storage](https://learn.microsoft.com/azure/storage/blobs/monitor-blob-storage)). At minimum, watch availability, throttling (503 and 500), capacity growth, key access failure, backup job failure, configuration changes and, for geo-redundant accounts, Last Sync Time (signal names unverified). | Monitor application errors and retries. | Thresholds and responders are your inputs. |
| Recovery | Restore data and keys; decide failover with the data owner. | Validate recovered data. | Exercise on an agreed schedule, using the drill rules above. |
| Change | Check redundancy, namespace and protection compatibility. | Retest clients. | See one-way choices above. |
| Offboarding | Retire only after authorised retention and disposal. | Confirm export and deletion obligations. | Account deletion is destructive. |

## Deployment and guardrails

The [example root](../../../infra/terraform/examples/blob-storage/main.tf) uses
Terraform 1.11 or later within 1.x and AzureRM 4.81 or later within 4.x.
It sets `storage_use_azuread = true`. The
[module](../../../infra/terraform/modules/data/blob-storage/main.tf) creates the
account, private endpoint, DNS zone group and protection settings. Supply the
resource group, subnet, private DNS zone, network links and Log Analytics
workspace. Provide the runner with appropriate permissions, a private path for
data operations and a protected state backend.

The [policy coverage report](../../../infra/policy-as-code/BlobStorage.md)
describes the Checkov and Open Policy Agent (OPA) checks and Azure Policy
definitions. No assignment or live enforcement is assumed.

| Guardrail | Plan check | Separate verification |
| --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Public network access disabled | Check DNS from every client network, endpoint approval, bypass settings and denial over the public path. |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | HTTPS required and minimum TLS 1.2 | Verify the client's negotiated protocol, encryption requirements and identity. |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Four required tags on account and endpoint | Check values against the agreed catalogue and reconcile actual usage. |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Shared Key and anonymous blob access disabled at the account (BLOB-STD-002) | Check container access, Microsoft Entra data roles and delegated tokens separately. AzAPI accounts are not matched. |

## Requirement inheritance

The [Blob standard](../../standards/blob-storage.md) sets the requirements.
The [module tests](../../../infra/terraform/modules/data/blob-storage/tests/baseline.tftest.hcl)
use mock providers. They check planned settings, not deployed behaviour.
"Inherited" means the pattern carries the requirement, not that it is met. Rows
name who must close what the module does not set.

| Requirement | Disposition | Implementation and checks |
| --- | --- | --- |
| BLOB-STD-001 | Inherited | Disable public access and use the blob endpoint. Keep trusted service bypass off unless the named exception applies. |
| BLOB-STD-002 | Inherited | Disable Shared Key and anonymous access. Supply data roles separately and test permitted and denied reads. |
| BLOB-STD-003 | Inherited | Require HTTPS and TLS 1.2 or later. |
| BLOB-STD-004 | Inherited | The module accepts ZRS and GZRS only. Other redundancy choices need a different implementation. |
| BLOB-STD-005 | Inherited | Retain deleted blobs and containers for at least seven days. Test both restores. |
| BLOB-STD-006 | Inherited | Keep the default account delete lock. OPA can match a lock in the same module when the scope is unknown. Verify the lock applies to this account. |
| BLOB-STD-007 | Inherited | Send blob read, write and delete logs to the supplied workspace. Confirm receipt and alert delivery. |
| BLOB-STD-008 | Inherited | Supply the required cost centre, owner, environment and data classification tags. The endpoint also receives these tags. |
| BLOB-STD-009 | Inherited | Disable cross-tenant object replication. Review other copy paths separately. |
| BLOB-STD-010 | Inherited | Keep versioning enabled and agree when the lifecycle rule can delete old block blob versions. |
| BLOB-STD-011 | Inherited | Keep Defender enabled unless the security owner accepts the non-production risk. |
| BLOB-STD-012 | Inherited | The module creates a `blob` private endpoint with a DNS zone group. The network owner supplies the subnet, zone and links. |
| BLOB-STD-013 | Inherited | The module sets `allow_nested_items_to_be_public` to `false`. |
| BLOB-STD-014 | Inherited | The module sets `min_tls_version` to `TLS1_2`. |
| BLOB-STD-015 | Inherited | The module sets container soft delete from the same retention input as blob soft delete. The data service owner tests the restore. |
| BLOB-STD-016 | Inherited | The module creates no alert rule. The monitoring role creates the alerts and routes them ([operations runbook](../../runbooks/blob-storage-operations.md#acceptance-checks)). |
| BLOB-STD-017 | Inherited | The module's lifecycle rule deletes previous block blob versions, 90 days after creation by default. The data owner agrees the period. |
| BLOB-STD-018 | Inherited | The module sets no SAS expiration policy. If the account issues SAS, the identity role sets one that blocks ([operations runbook](../../runbooks/blob-storage-operations.md#acceptance-checks)). |
| BLOB-STD-019 | Inherited | The module creates no Backup vault or backup instance. The data protection owner configures vaulted backup for data that cannot be rebuilt ([operations runbook](../../runbooks/blob-storage-operations.md#acceptance-checks)). |
| BLOB-STD-020 | Not followed | No immutability policy is designed or built. Data held under a legal or regulatory rule needs a separate design, which must also account for the version lifecycle rule. |
| BLOB-STD-021 | Not followed | The module sets no customer-managed key, so Microsoft-managed keys apply. An organisation that requires its own key needs a separate design. |
| BLOB-STD-022 | Not followed | The module enables neither change feed nor point-in-time restore and has no input for them. Soft delete and versioning are the recovery measures built. |

## Promotion gates and acceptance

All gates are open.

| Gate | Evidence needed | Reviewers |
| --- | --- | --- |
| Design | Sources checked, requirements and gaps reviewed. | Storage platform and architecture owners. |
| Architecture approval | Threat model, trade-offs and responsibilities accepted. | Architecture, security, data and operations. |
| Deployable | Module, root, versions, control tests and runbook. | Engineering, security and operations. |
| Environment verification | Access, denial, logging and restore tests in the target environment. | Environment owner. |

## Validation checklist

- [ ] Confirm redundancy, zones and region pairing for your region.
- [ ] Decide namespace, encryption and redundancy before creating the account.
- [ ] Verify private access and prove the public path is blocked.
- [ ] Prove anonymous, Shared Key and plain HTTP requests fail.
- [ ] Confirm the backup support matrix covers the account.
- [ ] Restore a deleted container and a deleted blob.
- [ ] Restore from the backup vault into a different account.
- [ ] Where regional recovery is required, test the recovery-region client path.
- [ ] Check logs, alerts, tags, quotas and budgets.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| BLS-OPEN-001 | Agree requirements, targets, service contract and owners. | Platform owner |
| BLS-OPEN-002 | Verify prices, service levels, legacy account dates and regional targets. | Evidence verifier |
| BLS-OPEN-003 | Confirm backup eligibility for the chosen configuration and rehearse restore and failover. | Data protection owner |
| BLS-OPEN-004 | Validate a real plan, deployed settings and the uncovered controls against the policy report. | Engineering and policy owners |
| BLS-OPEN-005 | Rehearse recovery and agree alerts. | Operations owner |
| BLS-OPEN-006 | Verify secure transfer, SAS, data roles, copy and replication restrictions, log categories and provider authentication settings. | Evidence verifier |

## Related artefacts and sources

- [Reference architecture](../../reference-architectures/data/azure-blob-storage-platform.md),
  [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md)
  and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
  (Recommended).
- Earlier product checks are recorded in
  `sources/claims/blob-standard.yaml`; links are inline.
