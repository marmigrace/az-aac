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
| Status and version | Design, 0.1. Guidance only: no module, no policy controls, not tested in Azure |
| Catalogue name | `data-blob-standard` |
| Domain | Data; dependencies on networking, security, management and governance |
| Owner | Storage platform owner (recommended role; not appointed) |
| Last reviewed | Unverified; written 2026-12-08 from a facts file, sources not opened by the author |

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
| Enabling soft delete on a flat-namespace account | Blocks upgrade to a hierarchical namespace, and operations on the DFS endpoint fail ([soft delete](https://learn.microsoft.com/azure/storage/blobs/soft-delete-blob-overview)). To upgrade, disable soft delete, upgrade, then re-enable it. Design inference: deleted data is unprotected while it is off. | Decide the namespace before enabling protection. |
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
| BLS-SRC-003 | Facts file `sources/claims/blob-standard.yaml`. | Quoted Microsoft Learn evidence; the author did not open the pages. |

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
Version 0.1, 2026-12-08; owner as above. Related:
[private connectivity pattern](../networking/privatelink-standard.md).
[Source](../../diagrams/blob-standard-logical.mmd).

```mermaid
flowchart LR
  client["External: workload with managed identity"]
  operator["External: operators and deployment tooling"]
  identity["External: Microsoft Entra ID"]
  arm["External: Azure Resource Manager"]
  dns["External: private DNS zone"]
  logs["External: Log Analytics workspace"]
  backup["Recommended: Azure Backup<br/>vaulted backup"]
  subgraph subnet["Network boundary: private endpoint subnet"]
    pe["Recommended: blob private endpoint"]
  end
  subgraph service["Trust boundary: storage service, outside the subnet"]
    account["Recommended: storage account<br/>public access disabled"]
  end
  client -->|"get token"| identity
  client -->|"resolve name"| dns
  client -->|"blob requests over TLS"| pe
  pe -->|"Private Link"| account
  operator -->|"manage account"| arm
  arm -->|"control plane"| account
  account -.->|"resource logs, diagnostic setting"| logs
  backup -.->|"protects"| account
```

Legend: "Recommended" is what this pattern provides. "External" is supplied by
others. Subgraphs mark network and trust boundaries. Dotted lines need separate
configuration.

Text description: a workload gets a token from Microsoft Entra ID, resolves the
account name through private DNS and sends blob requests through a private
endpoint. Operators manage the account through Azure Resource Manager. Resource
logs reach a workspace only with a diagnostic setting. Azure Backup vaulted
backup protects the account's data; its configuration was not checked. The
diagram has not been rendered or visually reviewed.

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
- Create and validate private endpoints and DNS before disabling the public
  endpoint
  ([network security FAQ](https://learn.microsoft.com/troubleshoot/azure/azure-storage/blobs/networking/storage-network-security-faq)).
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
- Require secure transfer (HTTPS only; in infrastructure code,
  `supportsHttpsTrafficOnly` set to true). Do not assume a minimum TLS version
  rejects plain HTTP. The property name and behaviour are unverified.
- Treat user delegation SAS as still possible when Shared Key is disallowed
  (unverified). It is a bearer token: set maximum expiry, narrowest scope and a
  revocation procedure.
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
- Point-in-time restore covers block blobs, with retention of up to 365 days
  ([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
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

Compatibility between versioning, point-in-time restore, vaulted backup and
failover was not checked. The baseline therefore leaves versioning and
point-in-time restore off. Recovery from overwrite or corruption relies on a
vaulted backup restore, so changes made after the last recovery point are lost.
Turn either on only after the compatibility check, where the agreed RPO needs
it. Each can add stored data and cost (unverified).

The blob backup support matrix was not read. Confirm that vaulted backup
supports the account type, region, redundancy and data before relying on it. If
it does not, the account-deletion and ransomware guard is missing: record the
gap and get the data owner's decision.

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
| BLS-DEC-004 | BLS-REQ-004 | ZRS baseline with blob and container soft delete of at least seven days and a `CanNotDelete` lock. Require vaulted backup where account deletion or ransomware is a threat, subject to the support matrix check; operational backup alone does not meet this. Versioning and point-in-time restore off until compatibility is checked. Add geo-redundancy only for a regional recovery need. ZRS excludes the archive tier. | Recommended; service and data owners. |
| BLS-DEC-005 | BLS-REQ-005 | Choose tiers and performance from a measured profile, and apply lifecycle rules only with known minimum retention. | Recommended; platform and finance. |
| BLS-DEC-006 | BLS-REQ-006 | Diagnostic setting on the blob service, collecting `StorageRead`, `StorageWrite` and `StorageDelete` (category names unverified), and alerts, before onboarding. An account-level setting alone is not accepted as the data audit. Log volume adds cost. | Recommended; operations. |

Defender for Storage, including malware scanning for untrusted content, is not
part of this pattern and was not checked. The security owner decides whether to
add it and records the gap if not.

### Operator inputs

No golden component or deployment entrypoint exists. The
adopting organisation supplies these values.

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
| Standard-endpoint accounts per region per subscription | 250 by default, 1,000 by request ([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)). |
| Default maximum account capacity | 5 PiB ([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)). |
| Private endpoints per account | 200 ([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)). |
| Request rate for one block blob | Up to 3,000 requests per second ([blob targets](https://learn.microsoft.com/azure/storage/blobs/scalability-targets)). |

At a partition limit, the service returns 503 or 500; clients should back off
([account targets](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)).
Request, ingress and egress targets differ by region.

### Retirements

- Microsoft states that general-purpose v1 accounts not migrated by October
  2026 are auto-migrated to v2, which may raise bills
  ([GPv1 migration](https://learn.microsoft.com/azure/storage/common/general-purpose-version-1-account-migration-overview)).
  Whether migration has completed is unverified. Check account types and costs.
- The legacy BlobStorage account type is being retired
  ([legacy account migration](https://learn.microsoft.com/azure/storage/common/legacy-blob-storage-account-migration-overview)).
  The date is unverified.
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
| BLS-RISK-007: data copied out to another account or tenant | BLS-REQ-002 | Private access and disabled public access are not assumed to stop server-side copy or object replication. Turn cross-tenant object replication off and restrict the permitted copy scope; security. Both settings are unverified. | Test that a copy to an unapproved account fails. No control exists. |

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
| Security | BLS-REQ-002/003, BLS-DEC-002/003 | Entra only excludes some clients; no tests. |
| Cost Optimization | BLS-REQ-005, BLS-DEC-005 | See cost drivers below; prices not checked. |
| Operational Excellence | BLS-REQ-006, BLS-DEC-006 | No runbook or agreed alert owner. |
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
| Versions or snapshots, if enabled | Change rate and retention |
| Backup vault storage and restores | Protected volume and backup retention |
| Defender for Storage, if chosen | Security decision |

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

No module, root or deployment steps exist for this pattern. A Microsoft example
creates the account with `azurerm_storage_account`
([create a storage account](https://learn.microsoft.com/azure/storage/common/storage-account-create)).
Terraform resources and arguments for containers, soft delete, locks, role
assignments and diagnostic settings, and any Azure Verified Module, were not
checked. State, backend, versions and permissions are not defined.

With Shared Key disallowed and public access off, deployment tooling is
affected too. Before deploying, give the runner a private network path and the
data role assignments it needs, and set the provider to use Entra ID for
storage. The current AzureRM setting (such as `storage_use_azuread`) and
provider behaviour are unverified.

| Guardrail | Intent for this pattern | Checkov, OPA and tests, Azure Policy | Owner |
| --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Public access off, private path and DNS | No storage control | Network and policy |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Secure transfer required, TLS 1.2 minimum, Entra access, key lifecycle | No storage control | Security and policy |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Four required tags | No storage control | Governance and policy |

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
- [ ] Validate private endpoints and DNS, then disable public access.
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
| BLS-OPEN-003 | Check the blob backup support matrix, Premium Block Blob features, planned failover, protection and failover compatibility, and immutability needs. | Data protection owner |
| BLS-OPEN-004 | Check Terraform resources and Azure Verified Modules; build module and guardrail controls. | Engineering and policy owners |
| BLS-OPEN-005 | Write a runbook and agree alerts. | Operations owner |
| BLS-OPEN-006 | Verify secure transfer, SAS, data roles, copy and replication restrictions, log categories and provider authentication settings. | Evidence verifier |

## Related artefacts and sources

- [Reference architecture](../../reference-architectures/data/azure-blob-storage-platform.md),
  [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md)
  and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
  (Recommended).
- Product statements trace to the facts file
  `sources/claims/blob-standard.yaml`; links are inline.
