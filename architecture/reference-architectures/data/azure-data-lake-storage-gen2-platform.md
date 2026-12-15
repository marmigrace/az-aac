---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Data Lake Storage platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, draft, not deployed |
| Version | 0.2, replaces outline 0.1 |
| Domain | Data, with analytics, networking, identity and security dependencies |
| Owner | Data lake platform owner recommended, appointment unverified |
| Last reviewed | 2026-12-12. Checked endpoint paths, access, backup limits and storage account controls. |

This is a design for shared analytics storage on Azure Data Lake Storage. Azure
Data Lake Storage was formerly, and is still commonly, called Data Lake Storage
Gen2. It is not a separate service or account type. It is Blob Storage with the
hierarchical namespace setting turned on [INTRO].

**Adoption is blocked. BLOB-STD-010 requires versioning, which a hierarchical namespace cannot support.**
No exception exists. Resolve the authorised standards decision and prove alternative overwrite recovery before creating or admitting data.
See [ADLS-STD-009](../../standards/data-lake-storage.md) and [DL-D3](#variants-and-key-decisions).

Use it if your analytics needs real directories and permissions on them. To act
on it:

1. Check [applicability](#applicability).
2. Read [data loss and irreversible choices](#data-loss-and-irreversible-choices).
3. Agree the [decisions](#variants-and-key-decisions) and your inputs.
4. Follow the [first deployment](#first-deployment) steps.

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [INTRO] are listed under
[sources](#related-artefacts-and-sources).

## Problem

Analytics teams need shared storage with real directories and fine-grained
permissions. Lakes built without a platform design drift into broad access,
storage keys in code and data that cannot be recovered after a bad pipeline run.
Several Blob Storage protections do not work with a hierarchical namespace, so a
Blob design cannot be reused unchanged.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable lake storage for analytics | DL-SRC-002 | Selection request, not an approved requirements record |
| Gaps in Blob protection features | [FEAT], [SOFT] | Product behaviour |
| Controlled network paths | GR-001 | Repository guardrail |
| Encryption, TLS and identity | GR-002 | Repository guardrail |
| Cost metadata | GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- analytics tools share one copy of data with directory operations.
- access is granted to groups and can be reviewed.
- recovery limits are known before data is lost.

## Scope

### Applicability

Use it for analytics that benefits from directories. Directory rename and delete
are single atomic metadata operations [INTRO]. Where only object storage is
needed, use the [Blob Storage design](azure-blob-storage-platform.md).

Do not use it where a workload depends on [KNOWN]:

- the WASB (Windows Azure Storage Blob) driver. Use ABFS (Azure Blob File
  System) instead.
- unmanaged virtual machine disks.
- page blob operations, Incremental Copy Blob or Append Blob Seal.
- writing to the same file instance through more than one of the Data Lake
  APIs, NFS (Network File System) 3.0 and the Blob APIs. The only exception is
  overwriting the file. With NFS 3.0, overwrite with the zero-truncate option.
  The three can operate on the same data.

Blob snapshots, index tags and custom domains are in preview with a hierarchical
namespace. Customer-provided keys are not yet supported [FEAT].

Check client behaviour [KNOWN]:

- List Blobs accepts only `/` as a delimiter.
- Delete Blob removes a directory only if it is empty.
- With AzCopy, use v10. Earlier versions are not supported.
- With Azure Storage Explorer, use 1.6.0 or later.

Region, account tier, redundancy, data classification, targets and owners are
adopter inputs.

### Inclusions

Storage accounts with a hierarchical namespace, endpoints, network access, data
authorisation, encryption, protection, monitoring and operating boundaries.

### Exclusions

Analytics engines, ingestion pipeline logic, data models, table formats,
catalogue and data governance tooling, and NFS 3.0 or SFTP (SSH File Transfer
Protocol) access designs.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Validate the existing lake component, deployment root and partial account controls | DL-OPEN-002 | Engineering role, TBD |
| Requirements register entry | DL-OPEN-003 | Architecture role, TBD |
| Threat model | DL-REQ-002, DL-OPEN-004 | Security role, TBD |
| Validate the existing directory and permission standard | DL-REQ-002, DL-OPEN-001 | Data and security roles, TBD |
| Restore and failover exercises | DL-REQ-003, DL-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Analytics and ingestion teams use the Data Lake endpoint (`dfs.core.windows.net`) with ABFS, or the Blob APIs [INTRO], [KNOWN]. Supported API versions unverified. | Platform and consumer owners, agreement unverified. |
| Variants and prerequisites | Standard general-purpose v2 or premium block blob, both with a hierarchical namespace. Consumers supply classification, directory layout, access groups, throughput and recovery needs. | Platform owner, inputs unverified. |
| Service expectations | Availability, support hours, recovery point objective (RPO), recovery time objective (RTO) and retention TBD. No commitment. | Platform owner, agreement unverified. |
| Ownership and boundaries | Platform operates accounts, network, protection and logs. Data owners own data, group membership, the design of access control lists (ACLs) and restore acceptance. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. Each
refines the [shared baseline](selection-platform-common.md) requirement shown.
Use the [Data Lake Storage standard](../../standards/data-lake-storage.md) for accounts with a hierarchical namespace.
Resolve the versioning conflict below before adoption.

| Source ID | Source | Verification status |
| --- | --- | --- |
| DL-SRC-001 | Data Lake Storage introduction, [INTRO] | Read 2026-12-08, claims check not recorded |
| DL-SRC-002 | [Shared baseline](selection-platform-common.md), S-REQ-001 to S-REQ-006 | Selection request, not a signed requirements record |
| DL-SRC-003 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails, applicability assessed here |
| DL-SRC-004 | Other Microsoft Learn pages listed under sources | Read 2026-12-08, claims check not recorded, not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| DL-REQ-001 | Offer directory-oriented storage that listed clients can use (S-REQ-001, DL-SRC-001) | Client and feature list tested | DL-D1 | Compatibility test missing |
| DL-REQ-002 | Limit data access and network paths, and encrypt (S-REQ-002, DL-SRC-003) | Allowed and denied access tested | DL-D2, D6 | Access tests missing |
| DL-REQ-003 | Recover data and permissions after delete, overwrite, account or region loss (S-REQ-003) | RPO, RTO and retention TBD | DL-D3, D5 | Restore exercise missing |
| DL-REQ-004 | Meet throughput needs and attribute cost (S-REQ-004, DL-SRC-003) | Workload profile and GR-003 values TBD | DL-D4, D5 | Load test missing |
| DL-REQ-005 | Detect failures and manage consumer lifecycle (S-REQ-005) | Thresholds and response times TBD | DL-D7 | Alert test missing |
| DL-REQ-006 | Trace implementation and controls before promotion (S-REQ-006) | Component, controls and tests at a recorded revision | [Deployment](#deployment-and-guardrails) | Candidate component and mock tests exist. Runtime evidence remains open. |

## Diagrams

The solid arrows show required paths in this example. Dashed arrows show
optional protection paths. These are proposed designs, version 0.3,
12 December 2026. Ownership remains open. See the
[decisions](#variants-and-key-decisions) and [ADR catalogue](../../standards/decisions/README.md).

### Context and logical view

**Lake storage platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/data-lake-storage-gen2-platform-logical.mmd).

```mermaid
flowchart TB
  writer["Ingestion pipeline"]
  reader["Analytics client"]
  subgraph lake["Storage account with hierarchical namespace"]
    dfs["Data Lake endpoint"]
    blob["Blob endpoint"]
    fs["Directories and files"]
    dfs -->|"Directory and file operations"| fs
    blob -->|"Blob operations"| fs
  end
  writer -->|"Write via Data Lake API"| dfs
  reader -->|"Read via Blob API"| blob
  fs -.->|"Protected block blobs"| vault["Backup vault"]
  vault -.->|"Restore recovery point"| target["Separate restore account"]
```

Both APIs operate on the same data. The diagram shows one request per
client. Either client may need both endpoints. Check Microsoft Entra roles
and access control lists (ACLs) for the identity used on each path.
A restore to another account in the same region does not cover regional loss.

### Deployment view

**Lake storage platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/data-lake-storage-gen2-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph primary["Primary region"]
    subgraph vnet["Client virtual network"]
      client["Ingestion and analytics clients"]
      dfs["Private endpoint for dfs"]
      blob["Private endpoint for blob"]
      client -->|"HTTPS"| dfs
      client -->|"HTTPS"| blob
    end
    account["Standard GPv2 lake account"]
    dfs -->|"Private Link"| account
    blob -->|"Private Link"| account
    account -->|"Blob service logs"| logs["Log Analytics workspace"]
    account -.->|"Vaulted backup"| vault["Backup vault"]
    vault -.->|"Restore"| target["Separate restore account"]
  end
  account -.->|"Asynchronous copy with GZRS"| replica["Replica in paired region"]
```

The service sits outside the virtual network. Resolve both storage names
through private DNS and compare each answer with its own endpoint address. Pipelines and operators making data requests also need those paths and appropriate data permissions. The backup vault is in the same region as the account.
Geo-replication to the paired region is optional and asynchronous. The figure
shows the standard tier. The premium variant has no geo-redundancy or vaulted
backup.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DL-D1 | DL-REQ-001 | Use a hierarchical namespace for directory-oriented analytics, enabled when the account is created. Some Blob features are lost, and upgrading later is one-way. | Recommended. [INTRO], [FEAT], [UPG], [SOFT] | TBD |
| DL-D2 | DL-REQ-002 | Authorise with Microsoft Entra security groups, using data roles for broad access and ACLs for directory access. Disable Shared Key and anonymous access. Require secure transfer and TLS 1.2. ACL administration adds effort. | Recommended, following [MODEL], [WAFB] and the [Blob Storage standard](../../standards/blob-storage.md) | TBD |
| DL-D3 | DL-REQ-003 | Layer protection. Apply a `CanNotDelete` lock to the account. Use soft delete for deletes, and a rebuildable or second copy for overwrites ([choose one](#protection-and-recovery)). Keep ACLs and role assignments as version-controlled definitions. Soft delete and vaulted backup are not independent: blobs cannot be undeleted while vaulted backup is active. Redundancy is not a backup. Extra copies add cost. | Recommended. [SOFT], [BKP], [BKPO], [PROT], [LOCK] | TBD |
| DL-D4 | DL-REQ-004 | Design file sizes, formats and path layout around the workload, and test before tuning cost. Compaction needs pipeline work. | Recommended, following [BP] | TBD |
| DL-D5 | DL-REQ-003, 004 | Default to standard general-purpose v2 with zone-redundant storage (ZRS) in the primary region. Add geo-redundancy where objectives require it. Choose premium only for low consistent latency or high IOPS, accepting fewer features. This departs from the advice in [BP] to use a premium block blob account for analytics. Microsoft's pages differ: the Blob Storage Well-Architected guide says standard general-purpose v2 is most appropriate in most cases [WAFB]. The standard tier also has wider feature support and redundancy options and is expected to cost less (prices not checked). | Recommended, deviating from [BP]. [WAFB], [RED], [FEAT] | TBD |
| DL-D6 | DL-REQ-002 | Create private endpoints for both `dfs` and `blob`, and disable public network access. Run the pipeline and operator tooling with private network access. Two endpoints and DNS zones to run. | Recommended. [PE], GR-001 | TBD |
| DL-D7 | DL-REQ-005 | Send resource logs and metrics to a workspace outside the account. Alert on throttling, availability and [security changes](#monitoring-and-alerts). Turn on Microsoft Defender for Storage, except in a non-production environment where the security owner accepts the risk. Logs and Defender cost money. | Recommended. [MON], [DEF], [Blob Storage standard](../../standards/blob-storage.md) | TBD |

No ADR records a lake storage decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Blob Storage without a hierarchical namespace | DL-REQ-001, DL-D1 | Object access only, or versioning, point-in-time restore (standard accounts only) or object replication are required [FEAT] | No directory semantics. See the [Blob design](azure-blob-storage-platform.md). |
| Premium block blob with a hierarchical namespace | DL-REQ-004, DL-D5 | Low latency or high IOPS | **Microsoft recommends** it for analytics [BP]. Not the default here: no access tiers, geo-redundancy, customer-managed failover or vaulted backup [FEAT], [DR], [BKP]. |
| Upgrade an existing flat account | DL-REQ-001, DL-D1 | Data cannot move to a new account | One-way, with consequences listed below [UPG]. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Data loss and irreversible choices

Read these before approving any variant.

- **Soft delete does not recover an overwritten file** in a hierarchical
  namespace. It protects against deletes only [SOFT]. **Conflict:** the data
  protection overview says blob soft delete recovers an overwritten blob [PROT].
  This design follows [SOFT].
- **Versioning, point-in-time restore, object replication, change feed and
  version-level immutability are not supported** [FEAT]. The Blob Storage
  Well-Architected guide recommends versioning and point-in-time restore [WAFB].
  Do not apply those recommendations here.
- Without change feed, Managed Lustre auto-import cannot use a lake account
  [AMLI].
- **Deleting a file system through the Data Lake API loses its contents.**
  Delete Container is recoverable only with container soft delete [SOFT].
- **Soft delete does not recover a deleted account** [SOFT]. Account recovery is
  a best-effort attempt and is not guaranteed [REC]. It may work only if all of
  these are true:
  - the account was deleted within the past 14 days.
  - it was created with the Azure Resource Manager deployment model.
  - no new account has taken the same name.
  - the person recovering it has `Microsoft.Storage/storageAccounts/write`.
- Before recovery, recreate a deleted resource group. If the account used
  customer-managed keys and the key vault was deleted, restore the vault first.
  Recreate the private endpoints afterwards, because they are not restored [REC].
- **A delete lock does not protect data.** Data operations can still delete or
  change it [LOCK].
- **Unplanned failover permanently loses writes not yet replicated** [DR].
- **Upgrading a flat account is one-way**, and writes are disabled while it runs
  [UPG]. Blob or container soft delete blocks the upgrade [SOFT]. Vaulted backup
  does not support upgraded accounts [BKP]. WASB workloads must move to ABFS,
  and transaction costs can change by endpoint [UPG]. A flat account with soft
  delete fails Data Lake endpoint operations [SOFT].
- **A locked time-based retention policy cannot be deleted.** Its container can
  then be deleted only when empty [WORM].
- **Infrastructure encryption cannot be turned on or off after the account is
  created** [INFRA].

### Accounts, tiers and limits

| Item | Standard general-purpose v2 | Premium block blob |
| --- | --- | --- |
| Access tiers and lifecycle tiering | Supported | Not available. Lifecycle delete works [FEAT] |
| Redundancy | Includes zone and geo options | LRS and ZRS in certain regions [RED]. No geo-redundancy [DR] |
| Customer-managed failover | Planned and unplanned [DR] | None [FEAT] |
| Vaulted backup | Supported with conditions | Not supported [BKP] |
| Azure Monitor metrics and classic logs | Supported | Preview [FEAT] |
| Immutability | Container-level [FEAT], [WORM] | Container-level [FEAT], [WORM] |

Standard account figures [SCALE]:

| Item | Listed major regions | Other regions |
| --- | --- | --- |
| Request rate, per second | 40,000 | 20,000 |
| Ingress | 60 Gbps | 25 Gbps |
| Egress | 200 Gbps | 50 Gbps |

| Item | Value |
| --- | --- |
| Default maximum capacity | 5 PiB, raised on request |
| Accounts per region per subscription | 250, or 1,000 on request |
| Private endpoints per account | 200 |

- **Conflict:** the introduction says the service imposes no limits on account
  or file sizes [INTRO]. Plan to the 5 PiB default and [SCALE].
- Throttled requests return 503 or 500. Clients need exponential backoff
  [SCALE].
- A path has at most 63 segments, counting the container name and account host
  name. A block blob can be up to about 190.7 TiB [BLOBI].
- Premium scale targets were not checked.
- **Recommended:** separate accounts by environment, and where recovery,
  redundancy, network or key requirements differ.

### Network access

Test both service names from the same client. The directory and object requests below use one storage account.

![A client uses separate DFS and Blob endpoints for the same hierarchical namespace account. Both names need private DNS resolution.](../../diagrams/lake-endpoints.drawio.svg)

Record the resolved addresses and operation results. Test both paths again after changing network links or DNS forwarding.

[Edit this design example in draw.io](../../diagrams/lake-endpoints.drawio). Updated 12 December 2026.

- Create private endpoints for both `dfs` and `blob`, with zones
  `privatelink.dfs.core.windows.net` and `privatelink.blob.core.windows.net`.
  **With only a Blob endpoint, operations such as managing ACLs and creating or
  deleting directories fail** [PE].
- Before linking either zone, check for storage accounts that clients reach
  publicly but that have private endpoints elsewhere. The zone can answer
  `NXDOMAIN` for them (GR-001, [DNS]).
- Creating a private endpoint does not block the public endpoint [PE]. Disable
  public access separately.
- **Recommended:** run the deployment pipeline and operator tools where they can
  resolve and reach both private endpoints. They sign in with Microsoft Entra
  ID. Without that path, they cannot create directories or set ACLs.
- Server-side copy between accounts does not yet support private endpoints that
  target the `dfs` endpoint. The `blob` endpoint is supported [PE].
- Reading a geo-secondary privately needs its own private endpoint. Failover
  does not need one [PE]. Reads from an RA-GRS (read-access geo-redundant
  storage) secondary fail if the account has an event subscription [KNOWN].

### Identity and access

Two mechanisms grant data access to a Microsoft Entra identity:

- A **data role** is an Azure role-based access control (RBAC) assignment, for
  example on the account or a container.
- An **ACL** is a list of permissions on one file or directory.

Roles:

- **Microsoft recommends** Microsoft Entra security groups as the assigned
  principals [MODEL].
- Data roles are Storage Blob Data Owner, Contributor and Reader. A role
  assignment is applied before ACLs, so an ACL cannot restrict access that a
  role already grants [MODEL].
- Storage Blob Data Owner can set owners and change the ACLs of all items.
  Storage Blob Data Contributor can change ACLs only on items it owns [MODEL].
- **Recommended:** give the pipeline identity that sets ACLs Storage Blob Data
  Owner at the narrowest scope that works. Someone permitted to assign roles
  grants it. The adopter names that role.
- Shared Key, account SAS (shared access signature) and service SAS bypass role
  assignments, attribute conditions and ACLs. An attribute condition is an extra
  test on a role assignment. Owner, Contributor and Storage Account Contributor
  give no direct data access but can obtain the account keys [MODEL].
- **Recommended:** limit who holds those three roles.
- A user delegation SAS is a SAS secured with Microsoft Entra credentials. It
  gets an ACL check when its optional `suoid` (object ID) parameter is used
  [MODEL].

ACL rules:

- An **access ACL** controls access to the item itself. A **default ACL** on a
  directory is the template for items created under it later [ACL].
- Read on a file reads it, and Write changes or appends to it. Listing a
  directory needs Read and Execute. Creating items in it needs Write and
  Execute. Execute on a directory lets a caller pass through it [ACL].
- When access comes from ACLs only, Execute is needed on the root directory and
  every parent directory [ACL]. The container has no ACL. Its root directory
  does [ACL].
- Changing a default ACL does not change existing child items [ACL]. Apply
  changes recursively. The portal cannot [KNOWN].
- Each file or directory allows 32 ACL entries (effectively 28), separately for
  access and default ACLs [MODEL]. Plan for 28. The page does not explain the
  difference. The same page states a limit of 4,000 role assignments per
  subscription.
- ACLs apply only to principals in the same tenant, and NFS 3.0 requests cannot
  use them. Items created with Shared Key or an account or service SAS are owned
  by `$superuser`, the built-in super-user [ACL].
- Anonymous read access on a container makes ACLs ineffective for reads
  [KNOWN].
- **Microsoft recommends** keeping each user's group memberships under 200
  [MODEL].

Example layout, adapted from [MODEL] for a directory `/LogData`:

| Group | On the root directory `/` | Access and default ACL on `/LogData` |
| --- | --- | --- |
| Log writers | `--x` | `rwx` |
| Log readers | `--x` | `r-x` |

Add people and managed identities to the groups, not to the ACLs. Give these
groups no data role that would override the ACLs. Set the default ACL before
data arrives.

**Recommended:** keep ACLs and role assignments in version control, so the
pipeline can reapply them after a wrong recursive change or a restore.

### Encryption and security

- Data is encrypted at rest with AES-256, which cannot be disabled. Keys are
  Microsoft-managed by default. Customer-managed keys in Key Vault or Managed
  HSM (hardware security module), and infrastructure encryption, are optional
  [ENC].
- Use customer-managed keys only for a documented regulatory, contractual or
  risk requirement (GR-002). Before adoption, document key ownership, access,
  rotation, recovery and availability. Losing the key puts the data at risk.
- With customer-managed keys, the key vault needs soft delete and purge
  protection [CMK]. **Recommended:** grant least-privilege key access and name
  the key owner.
- Decide infrastructure encryption (a second encryption layer) before creating
  the account [INFRA].
- **Require secure transfer**, so that requests over HTTP are rejected [HTTPS].
- Set the minimum TLS version to 1.2 explicitly. A TLS 1.3 minimum cannot be
  enforced [TLS]. Blob Storage stopped supporting TLS 1.0 and 1.1 on 3 February
  2026 [TLS12]. Treat the text in [TLS] that says an unset property permits 1.0
  as outdated.
- **Microsoft recommends** disabling Shared Key and anonymous access, using
  private endpoints, Defender for Storage and a resource lock [WAFB].
  **Recommended:** adopt all of them (DL-D2, D3, D6, D7). A resource lock
  protects the account, not its data [PROT].
- **Do not integrate [Azure Managed Lustre](azure-managed-lustre-platform.md)
  with the main lake account** (recommended). That integration requires account
  key access, which conflicts with DL-D2.

The [Blob Storage standard](../../standards/blob-storage.md) covers the same
account type. This design applies it as follows. Apply exceptions only where the standard permits them.

| Standard lines | With a hierarchical namespace |
| --- | --- |
| BLOB-STD-001 to 008 and 011 | Apply, with the exceptions the standard allows. Soft delete (005) recovers deletes, not overwrites. |
| BLOB-STD-009 | Apply. Its effect on vaulted backup is unverified. |
| BLOB-STD-010 (versioning) | A hierarchical namespace cannot support versioning [FEAT]. The standard lists no exception. Stop adoption until an authorised decision resolves the conflict and the alternative protection has been tested. |

For directories and access control lists, use the Data Lake Storage standard.
It grants no exception to BLOB-STD-010.

### Protection and recovery

Account deletion:

- **Recommended:** apply a `CanNotDelete` lock to the storage account
  (BLOB-STD-006). Creating or deleting a lock needs
  `Microsoft.Authorization/locks/*` access, which Owner and User Access
  Administrator have [LOCK]. Limit who holds it.

Soft delete:

- Retention is 1 to 365 days. **Microsoft recommends** at least 7. Deleting a
  directory soft-deletes its contents, and ACLs are restored [SOFT].
- Deletions made by Set Blob Expiry are not recoverable. Renaming a parent
  directory disconnects soft-deleted blobs, and restoring onto an existing path
  fails [SOFT].
- If the Permanent Delete feature is enabled, it can remove soft-deleted
  snapshots and versions before retention ends [SOFT]. Snapshots are preview and
  versions are unsupported here [FEAT]. **Recommended:** leave it disabled.
- **Recommended:** enable blob and container soft delete on new accounts, with
  at least 7 days of retention.

Choose the copy that covers overwrites (**Recommended**):

| Option | Choose it when | What it recovers | What it does not recover |
| --- | --- | --- | --- |
| Retained source data and replay | Data can be rebuilt from sources within the RTO | Data the pipeline can produce again | Manual changes, and ACLs unless reapplied from version control |
| Azure Backup vaulted backup | Data cannot be rebuilt in time, and the account meets the limits below | Block blobs as at a recovery point | Changes between points. ACL restore is unverified. Not a regional recovery option |

If neither fits, record the gap as a risk for the data owner to accept.

Azure Backup vaulted backup [BKP]:

- Block blobs in standard general-purpose v2 accounts with a hierarchical
  namespace only. Not for NFS 3.0 or SFTP accounts, the archive tier, upgraded
  accounts or accounts using Network Security Perimeter.
- At most 1,000 protected containers per account. Choosing automatic protection
  of all present and future containers is permanent. Monitor the count.
- Reusing an account or container name between backups can leave older
  versions in recovery points. Verify the new content in a restore.
- Needs a system-assigned identity. User-assigned identities are not compatible.
  The vault is in the same region and can be in another subscription.
- Restores go only to a different account in the same region as the vault
  [BKPO], and that account must not already have the same container names. This
  is not a regional recovery option. Cool and cold data restores as hot.
- One scheduled and four on-demand backups per day, with retention up to 10
  years.
- Recovery is only to a recovery point [BKPO]. Policies are daily or weekly, so
  changes between points are lost. On-demand backups are the only way to add
  points.
- The data protection overview indicates that vaulted backup protects against
  overwrites [PROT]. **Inference:** this applies to a hierarchical namespace.
  The overview shows it only by combining two separate table rows.
- The backup overview lists contents, versions, metadata and properties as
  preserved [BKPO]. It does not mention ACLs. **Whether a restore brings back
  ACLs is unverified.**
- While vaulted backup is active, blobs can still be soft-deleted but **cannot be
  undeleted**. Prefer restoring to a separate account. Undelete requires
  disabling vaulted backup within the soft delete retention period. Obtain
  approval before interrupting protection. Re-enabling it triggers a full backup.
- Stopping backup removes the object replication policy from the source [BKPM].
  **What happens to existing recovery points is unverified.** Confirm it before
  stopping backup.
- While backup is active, `SetBlobExpiry` fails. Cross-container moves are
  unsupported.
- Vaulted backup applies an object replication policy to containers [BKPO]. This
  may block customer-managed failover of a protected account. **Conflict:** [DR]
  says failover is not supported for either account in an object replication
  policy, but its table shows only planned failover as unsupported. The effect
  with vaulted backup is unverified. Confirm it by test before relying on both.

Protect the backup copy (**Recommended**):

- Keep vault soft delete on. It is enforced for Backup vaults in Azure public
  regions, with 14 days by default [VSD].
- Enable vault immutability, which blocks operations that could lose recovery
  points [IMM]. Locking it is irreversible, so decide that separately.
- Use multiuser authorisation with a Resource Guard [MUA]. Give vault
  administration and Resource Guard control to different people.
- Give the restore account the same network, key access, encryption and secure
  transfer settings as the source.

Immutability:

- Container-level retention works with a hierarchical namespace. It is not
  compatible with point-in-time restore or last access tracking, and is not
  supported with NFS 3.0 or SFTP [WORM].

**Do not rely on snapshots or object replication**, because Microsoft's pages
disagree:

- Snapshots: a [PROT] table says not supported, its text offers them, and [FEAT]
  marks them preview.
- Object replication: a [PROT] table marks it supported, but its footnote limits
  it to Blob Storage workloads. [FEAT] marks it unsupported.

### Zones and regional resilience

- **Microsoft recommends** ZRS in the primary region for these workloads [RED].
  Locally redundant storage (LRS) stays in one datacentre. Geo-redundant (GRS)
  and geo-zone-redundant storage (GZRS) replicate asynchronously. GZRS needs a
  region with availability zones and a pair. The archive tier is not supported
  with ZRS, GZRS or RA-GZRS [RED].
- Planned, unplanned and Microsoft-managed failover are supported [DR].
  Vaulted backup may block customer-managed failover. See
  [protection and recovery](#protection-and-recovery).
- After unplanned failover the account is LRS and the original primary copy is
  deleted. Consistency across the files in a directory or container is not
  guaranteed, and the storage resource provider does not fail over [DR].
- **Microsoft recommends** not relying on Microsoft-managed failover [DR].
- Last Sync Time covers ACL metadata. Archived blobs must be rehydrated before
  geo-redundancy can be re-enabled, and NFS 3.0 accounts have no geo-redundancy
  or failover [DR].
- Whether geo priority replication applies to a hierarchical namespace was not
  verified. This design does not use it.

**Recommended** unplanned failover sequence for geo-redundant accounts. It is
untested, and DL-OPEN-006 records what is missing.

1. The accountable role (TBD) decides, using the agreed trigger (TBD).
2. Check Last Sync Time to estimate data loss [DR].
3. Confirm that network, DNS, compute and pipeline access work outside the
   failed region. The existing private endpoint reconnects to the new primary
   [PE], but a network in a failed region may be unusable.
4. [Start the failover](https://learn.microsoft.com/en-us/azure/storage/common/storage-initiate-account-failover).
5. Test reads, writes and ACLs, then replay missing data from sources.
6. Decide whether to re-enable geo-redundancy. Copying to the new secondary is
   charged [DR].

Management operations on the account stay in the primary region and are not
available while it is down [DR].

### Performance, lifecycle and cost

**Microsoft recommends** [BP]:

- files of 256 MB to 100 GB. Larger files improve performance and cost.
- dates at the end of directory paths, which simplifies ACLs.
- parallel reads and writes, with compute in the same region.
- Parquet or ORC for read-heavy work and Avro for write-heavy work.

Reads and writes are billed in 4 MB increments [BP].

Lifecycle policies [LCM]:

- Changes take up to 24 hours.
- A policy is read and written as a whole.
- A rule takes 10 prefixes.
- Deletion fails in immutable containers.
- Blobs with an encryption scope cannot be archived.
- With soft delete on, deleted items stay recoverable.
- Delete operations are free. Set Blob Tier is billed.

Cost drivers are capacity, tier, redundancy, transactions (which differ by
endpoint), soft-deleted data billed as active, snapshots, backup, private
endpoints, Defender and logs [SOFT], [BP], [WAFB]. Encryption scopes carry a
monthly charge [WAFB]. Prices were not checked.

### Monitoring and alerts

- Resource logs (`StorageBlobLogs`) need a diagnostic setting, and cannot be
  sent to the account being monitored [MON], [BP].
- **Recommended:** collect the `StorageRead`, `StorageWrite` and `StorageDelete`
  categories [LOGS]. Restrict who can read the workspace. Retention is an
  adopter input.
- Microsoft's example alerts cover throttling by response type, availability
  below 99% and egress above 500 GiB per day [MON]. These are examples.
  Thresholds are adopter inputs.
- **Recommended:** also alert on failed backup jobs and, for geo-redundant
  accounts, on Last Sync Time exceeding the agreed RPO.
- **Recommended:** add activity log alerts for these changes:
  - storage account updates, then check that public access and Shared Key are
    still disabled.
  - account key listing.
  - role assignments created or deleted.
  - locks or diagnostic settings deleted.
- **Recommended:** add a log alert on denied data requests in `StorageBlobLogs`.

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Storage account with hierarchical namespace | Data store. DL-REQ-001, 003 | Data Lake and Blob APIs | Platform owner, candidate [module](../../../infra/terraform/modules/data/data-lake-storage/README.md) and [example](../../../infra/terraform/examples/data-lake-storage/README.md) (untested in Azure) |
| Private endpoints and DNS | Controlled paths. DL-REQ-002 | `dfs` and `blob` sub-resources | Network and platform owners, unverified |
| Groups, roles and ACLs | Authorisation. DL-REQ-002 | Microsoft Entra ID, Azure RBAC | Identity and data owners, unverified |
| Backup vault and restore account | Second copy. DL-REQ-003 | Azure Backup | Operations owner, unverified |
| Logs and alerts | Detection and audit. DL-REQ-005 | Diagnostic settings | Operations owner, unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, state | Enterprise supplies scope. Platform operates accounts | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates virtual networks and peerings. Supply the lake and endpoints separately. |
| Identity | Security groups, data roles, privileged access | Identity team supplies. Data owners manage membership | Untested |
| Networking | Private endpoints, DNS, compute paths | Network owner supplies. Consumers state client networks | Untested |
| Governance | Policy, tags, classification, retention | Governance and data owners decide | No assignment |
| Monitoring | Workspace, alerts, incident routing | Operations supplies. Data owners respond to data faults | [Central monitoring](../../patterns/management/central-monitoring.md) maps no storage alerts |

## Security and threat model

Assets are data, ACLs and role assignments, account keys and SAS tokens, backup
copies and logs. Trust boundaries are producer to account, consumer to account
and operator to control plane. No formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| DL-T1: inherited or broad permissions expose data | DL-REQ-002, GR-001, GR-002 | DL-D2, D6. Data and security owners | Positive and negative access tests missing | Control-plane roles can obtain keys if enabled. Acceptance TBD |
| DL-T2: a pipeline deletes or overwrites data | DL-REQ-003 | DL-D3. Data owner | Restore of data and permissions untested | Overwrites since the last copy are lost. Undelete needs vaulted backup disabled first. Acceptance TBD |
| DL-T3: key or SAS leak bypasses authorisation | DL-REQ-002, GR-002 | Disable Shared Key, alert on key listing. Security owner | Setting review missing | Any approved exception keeps the risk |
| DL-T4: region loss or failover loses recent writes | DL-REQ-003 | DL-D5 and source replay. Operations owner | Failover drill missing | Acceptance TBD |
| DL-T5: a privileged identity deletes the account or a file system | DL-REQ-003 | DL-D3 lock, limited roles, soft delete, DL-D7 alerts and a copy outside the account. Platform and security owners | Lock, alert and restore tests missing | Someone who can remove the lock can delete the account. The lock does not protect data. Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | DL-REQ-005 | Storage alerts not mapped |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network access](#network-access) | DL-REQ-002 | Network and subnets only |
| [Lake storage pattern](../../patterns/data/datalake-standard.md), guidance | Account, endpoints, access, protection | DL-REQ-001 to 006 | Adoption blocked by BLOB-STD-010. Directory grants and recovery need evidence. |

## Well-Architected Framework and evidence

No Well-Architected service guide specific to Data Lake Storage was found in the
service guide index [WAFIX]. A Blob Storage guide exists [WAFB], but some of
its protection advice does not apply to a hierarchical namespace. The grouping
below is this repository's synthesis, not a Microsoft assessment.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | DL-REQ-003, DL-D3, D5 | Zone redundancy, delete lock, soft delete, second copy, drills | Objectives missing |
| Security | DL-REQ-002, DL-D2, D6 | Groups, ACLs, no keys, private endpoints | ACL administration. No threat model |
| Cost Optimization | DL-REQ-004, DL-D4 | File sizing, lifecycle, tags | Prices unchecked |
| Operational Excellence | DL-REQ-005, DL-D7 | Permissions as reviewed code, alerts | [Lake runbook](../../runbooks/data-lake-storage-operations.md), untested |
| Performance Efficiency | DL-REQ-004, DL-D4, D5 | Layout, formats, parallelism, tier choice | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check clients and limits. Create containers, roles, root ACLs and protection | Name owner, groups, classification and recovery need. Test access | [Lake runbook](../../runbooks/data-lake-storage-operations.md), untested. See [first deployment](#first-deployment) |
| Operations | Watch throttling, availability, backup and security alerts. Review roles | Fix pipeline faults. Review membership | Thresholds TBD |
| Change and transition | Assess feature and client impact. Drill planned failover on standard accounts, first confirming whether vaulted backup blocks it [DR], [FEAT], [BKPO] | Test with ABFS before cutover | No migration plan |
| Exceptions and deprecation | Review Shared Key and public access exceptions | Accept risk through the accountable authority | None approved |
| Offboarding | Remove roles, ACLs, endpoints and backup configuration. Remove the delete lock only with approval | Authorise export, retention and deletion | Evidence TBD |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify pipeline identity, data roles and directory ACLs, and key custody. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify storage audit events, overwrite and ACL recovery, and data destinations. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify namespace settings, reviewed ACL changes and permission drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

The [lake module](../../../infra/terraform/modules/data/data-lake-storage/README.md), [example](../../../infra/terraform/examples/data-lake-storage/README.md) and [pattern](../../patterns/data/datalake-standard.md) exist.
They configure a hierarchical account and both private endpoints. Mock tests do not prove access or recovery.
Apply the [lake standard](../../standards/data-lake-storage.md) and [runbook](../../runbooks/data-lake-storage-operations.md).
BLOB-STD-010 remains unresolved. These artefacts grant no exception or adoption approval.

### First deployment

**Recommended** order. It has not been run in Azure.

| Step | Do this | It worked when |
| --- | --- | --- |
| 0 | Resolve BLOB-STD-010 through the authorised standards decision and test alternative overwrite recovery. Stop if either is missing. | Approved decision and successful recovery evidence are available. No approval is recorded here. |
| 1 | Decide region, tier, redundancy, keys, infrastructure encryption, groups, recovery need and owners. | Each input has a named owner. |
| 2 | Give the pipeline and operators a private network path. Plan [DNS resolution](#network-access) for both endpoints. | Both zone links or forwarding paths are in place. Test the names after step 5. |
| 3 | [Create the account](https://learn.microsoft.com/en-us/azure/storage/blobs/create-data-lake-storage-account) with the hierarchical namespace on, public access off and GR-003 tags. | The account shows the namespace enabled. |
| 4 | [Require secure transfer](https://learn.microsoft.com/en-us/azure/storage/common/storage-require-secure-transfer), set [TLS 1.2](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-minimum-version), and disallow [Shared Key](https://learn.microsoft.com/en-us/azure/storage/common/shared-key-authorization-prevent) and [anonymous access](https://learn.microsoft.com/en-us/azure/storage/blobs/anonymous-read-access-prevent). | The account settings show all four values. |
| 5 | Add [private endpoints](https://learn.microsoft.com/en-us/azure/storage/common/storage-private-endpoints) for `dfs` and `blob` with [private DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns). | Each hostname resolves to its own endpoint address from every required network. |
| 6 | [Assign data roles](https://learn.microsoft.com/en-us/azure/storage/blobs/assign-azure-role-data-access) to the pipeline identity and groups. | The pipeline identity can list containers with Microsoft Entra ID. |
| 7 | Create containers and directories, then [set ACLs](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-acl-cli). | Allowed and denied tests give the expected results. |
| 8 | Turn on [blob](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-enable) and [container](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-container-enable) soft delete, and [lock the account](https://learn.microsoft.com/en-us/azure/storage/common/lock-account-resource). Delete and restore a test file. | The test file is restored and the lock is listed. |
| 9 | If chosen, [configure backup](https://learn.microsoft.com/en-us/azure/backup/azure-data-lake-storage-configure-backup). Do this after the restore test, because undelete fails while backup is active. | Restore a recovery point to another account. Compare file contents, ownership and ACLs. Confirm permitted and denied access before releasing data. |
| 10 | Add [diagnostic settings and alerts](https://learn.microsoft.com/en-us/azure/storage/blobs/monitor-blob-storage) and turn on [Defender for Storage](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-storage-introduction). | A test read appears in `StorageBlobLogs` and a test alert arrives. |
| 11 | Complete the [validation checklist](#validation-checklist). | Evidence is recorded for each item. |

### Guardrail coverage

The [Blob controls](../../../infra/policy-as-code/BlobStorage.md) can match
AzureRM storage accounts in a lake plan. No lake-specific policy test or
live assignment is recorded. Account checks leave these service gaps.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| DL-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Account public access disabled | Both private endpoints, DNS and client access. Network and policy owners |
| DL-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Secure transfer and minimum TLS version | Effective data roles and directory ACLs. Security and policy owners |
| DL-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Required account and Blob endpoint tags | The dfs endpoint and approved values. Governance owner |
| DL-REQ-002, [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Blob account checks inspect Shared Key and anonymous read on AzureRM storage accounts. The [coverage register](../../standards/all-resources/coverage.yaml) records no dedicated `data/data-lake-storage` GR-004 control | Effective grants, delegated tokens, directory ACLs and live assignment. Security owner |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner, open |
| Architecture approval | Tier, redundancy, access model, recovery and threat model | Architecture, security, data and operations, open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations, open |
| Environment verification | Authorised access, denial, restore and failover tests | Environment owners, no deployment performed |

## Validation checklist

Each item says what a pass looks like.

- [ ] Confirm consumers, region, tier, redundancy, limits and owners. Each is
      recorded.
- [ ] Test every client and required feature against a hierarchical namespace.
      Each works.
- [ ] Resolve and reach both endpoints privately. Confirm public access fails.
- [ ] Send an HTTP request. It is rejected.
- [ ] Confirm the minimum TLS version is set to 1.2, not left unset.
- [ ] Send a key-authorised request and an anonymous request. Both are refused.
- [ ] Test allowed and denied access, including existing child items. Results
      match the ACL design.
- [ ] Confirm blob and container soft delete are on with the agreed retention.
- [ ] Confirm the `CanNotDelete` lock exists. Do not test it by deleting a live
      account.
- [ ] Restore deleted and overwritten data with its permissions. Data and ACLs
      match, or ACLs are reapplied from version control.
- [ ] Read a test file. The read appears in `StorageBlobLogs`.
- [ ] Trigger each alert with a safe test. It reaches the responder.
- [ ] Confirm Defender for Storage is on, or the exception is recorded.
- [x] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| DL-OPEN-001 | DL-REQ-001 to 003, DL-D1 to D3 | Test namespace, permission and recovery behaviour. Resolve the BLOB-STD-010 conflict before adoption. | Data and security owners | Open |
| DL-OPEN-002 | DL-REQ-006 | Validate the existing lake component. Lake-specific runtime and policy evidence remains open. | Engineering and policy owners | Open |
| DL-OPEN-003 | DL-REQ-001 to 006 | Agree targets and owners. Reconcile the existing lake standard and requirement register. | Architecture and repository owners | Open |
| DL-OPEN-004 | DL-T1 to T5 | Threat scenarios need tests and residual risk assessment | Security owner | Open |
| DL-OPEN-005 | DL-REQ-003 | Undelete procedure with vaulted backup untested. ACL restore, recovery points after stopping backup and effect on failover unverified. No restore or failover exercise | Operations owner | Open |
| DL-OPEN-006 | DL-REQ-003, DL-T4 | Is regional recovery in scope? Failover decision role, trigger and secondary region network and compute undefined | Platform and operations owners | Open |

API versions, premium scale targets, the service level agreement (SLA), prices
and regional availability were not checked.

## Related artefacts and sources

- Reference architectures: [Blob Storage](azure-blob-storage-platform.md),
  [Managed Lustre](azure-managed-lustre-platform.md),
  [shared baseline](selection-platform-common.md).
- Patterns: [Data Lake Storage](../../patterns/data/datalake-standard.md),
  [central monitoring](../../patterns/management/central-monitoring.md),
  [virtual network](../../patterns/networking/virtual-network.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Standards: [Data Lake Storage standard](../../standards/data-lake-storage.md)
  and [Blob Storage standard](../../standards/blob-storage.md).
- Guardrails: GR-001 to GR-012 above and in the [coverage register](../../standards/all-resources/coverage.yaml).
- Service guide: none identified in this repository.

Microsoft Learn sources, read 2026-12-08, with no recorded claims check:

- INTRO: [Data Lake Storage introduction](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction)
- BLOBI: [Introduction to Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-introduction)
- FEAT: [Feature support in storage accounts](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-feature-support-in-storage-accounts)
- KNOWN: [Known issues](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-known-issues)
- ACL: [Access control lists](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control)
- MODEL: [Access control model](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control-model)
- UPG: [Upgrade to a hierarchical namespace](https://learn.microsoft.com/en-us/azure/storage/blobs/upgrade-to-data-lake-storage-gen2)
- DR: [Storage disaster recovery and failover](https://learn.microsoft.com/en-us/azure/storage/common/storage-disaster-recovery-guidance)
- SOFT: [Soft delete for blobs](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview)
- PROT: [Data protection overview](https://learn.microsoft.com/en-us/azure/storage/blobs/data-protection-overview)
- WORM: [Immutable storage](https://learn.microsoft.com/en-us/azure/storage/blobs/immutable-storage-overview)
- BKP: [Data Lake Storage backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-data-lake-storage-backup-support-matrix)
- BKPO: [Data Lake Storage backup overview](https://learn.microsoft.com/en-us/azure/backup/azure-data-lake-storage-backup-overview)
- PE: [Private endpoints for storage](https://learn.microsoft.com/en-us/azure/storage/common/storage-private-endpoints)
- SCALE: [Scalability targets for standard accounts](https://learn.microsoft.com/en-us/azure/storage/common/scalability-targets-standard-account)
- BP: [Best practices](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-best-practices)
- RED: [Storage redundancy](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy)
- TLS: [Minimum TLS version](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-minimum-version)
- TLS12: [Migrate to TLS 1.2](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-migrate-to-tls2)
- ENC: [Encryption at rest](https://learn.microsoft.com/en-us/azure/storage/common/storage-service-encryption)
- LCM: [Lifecycle management](https://learn.microsoft.com/en-us/azure/storage/blobs/lifecycle-management-overview)
- MON: [Monitor Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/monitor-blob-storage)
- WAFB: [Well-Architected guide for Blob Storage](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage)
- WAFIX: [Well-Architected service guide index](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
- AMLI: [Managed Lustre import data](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/import-data)
- REC: [Recover a deleted storage account](https://learn.microsoft.com/en-us/azure/storage/common/storage-account-recover)
- LOCK: [Lock resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
- HTTPS: [Require secure transfer](https://learn.microsoft.com/en-us/azure/storage/common/storage-require-secure-transfer)
- INFRA: [Infrastructure encryption](https://learn.microsoft.com/en-us/azure/storage/common/infrastructure-encryption-enable)
- CMK: [Customer-managed keys](https://learn.microsoft.com/en-us/azure/storage/common/customer-managed-keys-overview)
- DNS: [Private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
- BKPM: [Manage Data Lake Storage backup](https://learn.microsoft.com/en-us/azure/backup/azure-data-lake-storage-backup-manage)
- VSD: [Backup secure by default](https://learn.microsoft.com/en-us/azure/backup/secure-by-default)
- IMM: [Immutable vault for Azure Backup](https://learn.microsoft.com/en-us/azure/backup/backup-azure-immutable-vault-concept)
- MUA: [Multiuser authorisation for Azure Backup](https://learn.microsoft.com/en-us/azure/backup/multi-user-authorization-concept)
- DEF: [Defender for Storage](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-storage-introduction)
- LOGS: [Blob service log categories](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-logs/microsoft-storage-storageaccounts-blobservices-logs)
