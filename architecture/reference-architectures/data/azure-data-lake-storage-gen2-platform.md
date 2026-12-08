---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Data Lake Storage platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Data; analytics, networking, identity and security dependencies |
| Owner | Data lake platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [INTRO] are listed under
[sources](#related-artefacts-and-sources).

Azure Data Lake Storage was formerly, and is still commonly, called Data Lake
Storage Gen2. It is not a separate service or account type. It is Blob Storage
with the hierarchical namespace setting turned on [INTRO].

## Problem

Analytics teams need shared storage with real directories and fine-grained
permissions. Lakes built without a platform design drift into broad access,
storage keys in code and data that cannot be recovered after a bad pipeline run.
Several Blob Storage protections do not work with a hierarchical namespace, so a
Blob design cannot be reused unchanged.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable lake storage for analytics | DL-SRC-002 | Selection request; not an approved requirements record |
| Gaps in Blob protection features | [FEAT], [SOFT] | Product behaviour |
| Controlled network paths | GR-001 | Repository guardrail |
| Encryption, TLS and identity | GR-002 | Repository guardrail |
| Cost metadata | GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- analytics tools share one copy of data with directory operations;
- access is granted to groups and can be reviewed;
- recovery limits are known before data is lost.

## Scope

### Applicability

Use it for analytics that benefits from directories. Directory rename and delete
are single atomic metadata operations [INTRO]. Where only object storage is
needed, use the [Blob Storage design](azure-blob-storage-platform.md).

Do not use it where a workload depends on [KNOWN]:

- the WASB driver (use ABFS);
- unmanaged virtual machine disks;
- page blob operations, Incremental Copy Blob or Append Blob Seal;
- writing to the same file instance through more than one of the Data Lake
  APIs, NFS 3.0 and the Blob APIs. The three can operate on the same data.

Blob snapshots, index tags and custom domains are in preview with a hierarchical
namespace, and customer-provided keys are not yet supported [FEAT]. Check client
behaviour: List Blobs accepts only `/` as a delimiter, Delete Blob removes only
empty directories, and only AzCopy v10 and Storage Explorer 1.6.0 or later are
supported [KNOWN].

Region, account tier, redundancy, data classification, targets and owners are
adopter inputs.

### Inclusions

Storage accounts with a hierarchical namespace, endpoints, network access, data
authorisation, encryption, protection, monitoring and operating boundaries.

### Exclusions

Analytics engines, ingestion pipeline logic, data models, table formats,
catalogue and data governance tooling, and NFS 3.0 or SFTP access designs.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component, deployment root and controls | DL-OPEN-002 | Engineering role, TBD |
| Requirements register entry | DL-OPEN-003 | Architecture role, TBD |
| Threat model | DL-REQ-002, DL-OPEN-004 | Security role, TBD |
| Directory and permission standard | DL-REQ-002, DL-OPEN-001 | Data and security roles, TBD |
| Restore and failover exercises | DL-REQ-003, DL-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Analytics and ingestion teams use the Data Lake endpoint (`dfs.core.windows.net`) with ABFS, or the Blob APIs [INTRO], [KNOWN]. Supported API versions unverified. | Platform and consumer owners; agreement unverified. |
| Variants and prerequisites | Standard general-purpose v2 or premium block blob, both with a hierarchical namespace. Consumers supply classification, directory layout, access groups, throughput and recovery needs. | Platform owner; inputs unverified. |
| Service expectations | Availability, support hours, RPO, RTO and retention TBD; no commitment. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform operates accounts, network, protection and logs. Data owners own data, group membership, ACL design and restore acceptance. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. Each
refines the [shared baseline](selection-platform-common.md) requirement shown.
No requirement register exists for this design; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| DL-SRC-001 | Data Lake Storage introduction, [INTRO] | Checked 2026-12-08 |
| DL-SRC-002 | [Shared baseline](selection-platform-common.md), S-REQ-001 to S-REQ-006 | Selection request; not a signed requirements record |
| DL-SRC-003 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| DL-SRC-004 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08; not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| DL-REQ-001 | Offer directory-oriented storage that listed clients can use (S-REQ-001, DL-SRC-001) | Client and feature list tested | DL-D1 | Compatibility test missing |
| DL-REQ-002 | Limit data access and network paths, and encrypt (S-REQ-002, DL-SRC-003) | Allowed and denied access tested | DL-D2, D6 | Access tests missing |
| DL-REQ-003 | Recover data and permissions after delete, overwrite, account or region loss (S-REQ-003) | RPO, RTO and retention TBD | DL-D3, D5 | Restore exercise missing |
| DL-REQ-004 | Meet throughput needs and attribute cost (S-REQ-004, DL-SRC-003) | Workload profile and GR-003 values TBD | DL-D4, D5 | Load test missing |
| DL-REQ-005 | Detect failures and manage consumer lifecycle (S-REQ-005) | Thresholds and response times TBD | DL-D7 | Alert test missing |
| DL-REQ-006 | Trace implementation and controls before promotion (S-REQ-006) | Component, controls and tests at a recorded revision | [Deployment](#deployment-and-guardrails) | None exists |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
Legend: "Recommended" is proposed here, "Optional" depends on need, "External"
is owned elsewhere; a solid arrow is initiation or flow and a dotted arrow is a
reference or signal. Related: [decisions](#variants-and-key-decisions) and
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**Lake storage platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/data-lake-storage-gen2-platform-logical.mmd).

```mermaid
flowchart LR
  producers["External: ingestion sources and pipelines"]
  analytics["External: analytics compute"]
  operators["External: operators and deployment pipeline"]
  entra["External: Microsoft Entra ID groups"]
  subgraph lake["Trust boundary: lake storage account"]
    dfs["Recommended: Data Lake (dfs) endpoint"]
    blob["Recommended: Blob endpoint"]
    fs["Recommended: containers, directories and ACLs"]
  end
  backup["Optional: Azure Backup vaulted backup"]
  restore["Optional: alternate restore account"]
  logs["External: Log Analytics and alerts"]

  producers -->|"write"| dfs
  analytics -->|"read and write, ABFS"| dfs
  producers -->|"Blob API"| blob
  operators -->|"manage account, roles and ACLs"| lake
  entra -.->|"identity and group membership"| lake
  dfs -->|"access"| fs
  blob -->|"access"| fs
  backup -->|"copy block blobs"| fs
  backup -->|"restore"| restore
  lake -.->|"resource logs and metrics"| logs
```

Text description: ingestion and analytics clients reach one storage account
through the Data Lake and Blob endpoints, which act on the same containers,
directories and ACLs. Operators manage the account and permissions through a
privileged path. Optional vaulted backup restores only into a different account
in the same region as the vault, so it is not a regional recovery option.

### Deployment view

**Lake storage platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/data-lake-storage-gen2-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline and protected state"]
  subgraph primary["Primary region (adopter input)"]
    account["Recommended: standard GPv2 account, hierarchical namespace, ZRS or GZRS"]
    subgraph vnet["Virtual network (external)"]
      clients["External: ingestion and analytics compute"]
      pedfs["Recommended: private endpoint, dfs"]
      peblob["Recommended: private endpoint, blob"]
    end
    dns["External: private DNS zones for dfs and blob"]
    vault["Optional: Backup vault, same region"]
    target["Optional: alternate restore account"]
    workspace["External: Log Analytics workspace"]
  end
  subgraph secondary["Paired region (adopter input)"]
    replica["Optional: geo-replicated copy (GZRS)"]
  end

  deploy -->|"deploys"| account
  clients -->|"HTTPS"| pedfs
  clients -->|"HTTPS"| peblob
  pedfs -.->|"private link to"| account
  peblob -.->|"private link to"| account
  clients -.->|"resolve names"| dns
  vault -->|"back up"| account
  vault -->|"restore"| target
  account -->|"diagnostic settings"| workspace
  account -.->|"asynchronous replication"| replica
```

Text description: the storage account sits outside the virtual network and is
reached through two private endpoints with private DNS. The backup vault is in
the same region as the account. Geo-replication to the paired region is optional
and asynchronous. The figure shows the standard tier; the premium variant has no
geo-redundancy or vaulted backup.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DL-D1 | DL-REQ-001 | Use a hierarchical namespace for directory-oriented analytics, enabled when the account is created. Some Blob features are lost, and upgrading later is one-way. | Recommended; [INTRO], [FEAT], [UPG], [SOFT] | TBD |
| DL-D2 | DL-REQ-002 | Authorise with Microsoft Entra security groups, using data roles for broad access and ACLs for directory access. Disable Shared Key and anonymous access. ACL administration adds effort. | Recommended, following [MODEL], [WAFB] | TBD |
| DL-D3 | DL-REQ-003 | Layer protection: soft delete for deletes, and a rebuildable or second copy for overwrites (vaulted backup or retained source data). Soft delete and vaulted backup are not independent: blobs cannot be undeleted while vaulted backup is active. Redundancy is not a backup. Extra copies add cost. | Recommended; [SOFT], [BKP], [BKPO], [PROT] | TBD |
| DL-D4 | DL-REQ-004 | Design file sizes, formats and path layout around the workload, and test before tuning cost. Compaction needs pipeline work. | Recommended, following [BP] | TBD |
| DL-D5 | DL-REQ-003, 004 | Default to standard general-purpose v2 with zone-redundant storage in the primary region; add geo-redundancy where objectives require it. Choose premium only for low consistent latency or high IOPS, accepting fewer features. This departs from Microsoft's advice to use a premium block blob account for analytics [BP], because the standard tier has wider feature support and redundancy options and is expected to cost less (prices not checked). | Recommended, deviating from [BP]; [RED], [FEAT] | TBD |
| DL-D6 | DL-REQ-002 | Create private endpoints for both `dfs` and `blob`, and disable public network access. Two endpoints and DNS zones to run. | Recommended; [PE], GR-001 | TBD |
| DL-D7 | DL-REQ-005 | Send resource logs and metrics to a workspace outside the account and alert on throttling and availability. Log ingestion costs money. | Recommended; [MON] | TBD |

No ADR records a lake storage decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Blob Storage without a hierarchical namespace | DL-REQ-001, DL-D1 | Object access only, or versioning, point-in-time restore (standard accounts only) or object replication are required [FEAT] | No directory semantics; see the [Blob design](azure-blob-storage-platform.md). |
| Premium block blob with a hierarchical namespace | DL-REQ-004, DL-D5 | Low latency or high IOPS | **Microsoft recommends** it for analytics [BP]. Not the default here: no access tiers, geo-redundancy, customer-managed failover or vaulted backup [FEAT], [DR], [BKP]. |
| Upgrade an existing flat account | DL-REQ-001, DL-D1 | Data cannot move to a new account | One-way, with consequences listed below [UPG]. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Data loss and irreversible choices

Read these before approving any variant.

- **Soft delete does not recover an overwritten file** in a hierarchical
  namespace; it protects against deletes only [SOFT]. **Conflict:** the data
  protection overview says blob soft delete recovers an overwritten blob [PROT].
  This design follows [SOFT].
- **Versioning, point-in-time restore, object replication, change feed and
  version-level immutability are not supported** [FEAT]. Without change feed,
  Managed Lustre auto-import cannot use a lake account. The Blob Storage
  Well-Architected
  guide recommends versioning and point-in-time restore [WAFB]; do not apply
  those recommendations here.
- **Deleting a file system through the Data Lake API loses its contents.**
  Delete Container is recoverable only with container soft delete. Soft delete
  does not recover a deleted account [SOFT].
- **Unplanned failover permanently loses writes not yet replicated** [DR].
- **Upgrading a flat account is one-way**, and writes are disabled while it runs
  [UPG]. Blob or container soft delete blocks the upgrade [SOFT]. Upgraded
  accounts are not
  supported by vaulted backup [BKP]. WASB workloads must move to ABFS, and
  transaction costs can change by endpoint [UPG]. A flat account with soft
  delete fails Data Lake endpoint operations [SOFT].
- **A locked time-based retention policy cannot be deleted**, and its container
  can then be deleted only when empty [WORM].

### Accounts, tiers and limits

| Item | Standard general-purpose v2 | Premium block blob |
| --- | --- | --- |
| Access tiers and lifecycle tiering | Supported | Not available; lifecycle delete works [FEAT] |
| Redundancy | Includes zone and geo options | LRS and ZRS in certain regions [RED]; no geo-redundancy [DR] |
| Customer-managed failover | Planned and unplanned [DR] | None [FEAT] |
| Vaulted backup | Supported with conditions | Not supported [BKP] |
| Azure Monitor metrics and classic logs | Supported | Preview [FEAT] |
| Immutability | Container-level [FEAT], [WORM] | Container-level [FEAT], [WORM] |

Standard account figures [SCALE]:

| Item | Value |
| --- | --- |
| Request rate | 40,000 per second in listed major regions, 20,000 elsewhere |
| Ingress; egress | 60 Gbps or 25 Gbps; 200 Gbps or 50 Gbps, same region split |
| Default maximum capacity | 5 PiB, raised on request |
| Accounts per region per subscription | 250, or 1,000 on request |
| Private endpoints per account | 200 |

- **Conflict:** the introduction says the service imposes no limits on account
  or file sizes [INTRO]. Plan to the 5 PiB default and [SCALE].
- Throttled requests return 503 or 500; clients need exponential backoff
  [SCALE].
- A path has at most 63 segments, counting the container name and account host
  name. A block blob can be up to about 190.7 TiB [BLOBI].
- Premium scale targets were not checked.
- **Recommended:** separate accounts by environment, and where recovery,
  redundancy, network or key requirements differ.

### Network access

- Create private endpoints for both `dfs` and `blob`, with zones
  `privatelink.dfs.core.windows.net` and `privatelink.blob.core.windows.net`.
  **With only a Blob endpoint, operations such as managing ACLs and creating or
  deleting directories fail** [PE].
- Creating a private endpoint does not block the public endpoint [PE]. Disable
  public access separately.
- Server-side copy between accounts does not yet support private endpoints that
  target the `dfs` endpoint; the `blob` endpoint is supported [PE].
- Reading a geo-secondary privately needs its own private endpoint; failover does
  not [PE]. Reads from an RA-GRS secondary fail if the account has an event
  subscription [KNOWN].

### Identity and access

- **Microsoft recommends** Microsoft Entra security groups as the assigned
  principals [MODEL].
- Data roles are Storage Blob Data Owner, Contributor and Reader. A role
  assignment is applied before ACLs, so an ACL cannot restrict access that a
  role already grants [MODEL].
- Shared Key, account SAS and service SAS bypass role assignments, attribute
  conditions and ACLs. Owner, Contributor and Storage Account Contributor give
  no direct data access but can obtain the account keys [MODEL].
- A user delegation SAS gets an ACL check when `suoid` is used [MODEL].
- Execute permission is needed on every parent directory. The container has no
  ACL; its root directory does [ACL].
- Changing a default ACL does not change existing child items [ACL]. Apply
  changes recursively; the portal cannot [KNOWN].
- Each file or directory allows 32 ACL entries (effectively 28), separately for
  access and default ACLs. The same page states a limit of 4,000 role
  assignments per subscription [ACL].
- ACLs apply only to principals in the same tenant, and NFS 3.0 requests cannot
  use them. Items created with Shared Key or an account or service SAS are owned
  by `$superuser` [ACL].
- Anonymous read access on a container makes ACLs ineffective for reads
  [KNOWN].
- **Microsoft recommends** keeping each user's group memberships under 200
  [ACL].

### Encryption and security

- Data is encrypted at rest with AES-256, which cannot be disabled. Keys are
  Microsoft-managed by default; customer-managed keys in Key Vault or Managed
  HSM, and infrastructure encryption, are optional [ENC].
- Set the minimum TLS version to 1.2 explicitly. A TLS 1.3 minimum cannot be
  enforced [TLS]. Blob Storage stopped supporting TLS 1.0 and 1.1 on 3 February
  2026 [TLS12]. Treat the text in [TLS] that says an unset property permits 1.0
  as outdated.
- **Microsoft recommends** disabling Shared Key and anonymous access, using
  private endpoints, Defender for Storage and a resource lock [WAFB]. A resource
  lock protects the account, not its data [PROT].
- **Do not integrate [Azure Managed Lustre](azure-managed-lustre-platform.md)
  with the main lake account** (recommended). That integration requires account
  key access, which conflicts with DL-D2.

### Protection and recovery

Soft delete:

- Retention is 1 to 365 days; **Microsoft recommends** at least 7. Deleting a
  directory soft-deletes its contents, and ACLs are restored [SOFT].
- Deletions made by Set Blob Expiry are not recoverable. Renaming a parent
  directory disconnects soft-deleted blobs, restoring onto an existing path
  fails, and Permanent Delete overrides retention [SOFT].
- **Recommended:** enable blob and container soft delete on new accounts.

Azure Backup vaulted backup [BKP]:

- Block blobs in standard general-purpose v2 accounts with a hierarchical
  namespace only. Not for NFS 3.0 or SFTP accounts, the archive tier, upgraded
  accounts or accounts using Network Security Perimeter.
- At most 1,000 containers. Choosing automatic protection of all present and
  future containers is permanent.
- Needs a system-assigned identity; user-assigned identities are not compatible.
  The vault is in the same region and can be in another subscription.
- Restores go only to a different account in the same region as the vault
  [BKPO], and that account must not already have the same container names. This
  is not a regional recovery option. Cool and cold data restores as hot.
- One scheduled and four on-demand backups per day; retention up to 10 years.
- Recovery is only to a recovery point [BKPO]. Policies are daily or weekly, so
  changes between points are lost. On-demand backups are the only way to add
  points. The data protection overview indicates that vaulted backup protects
  against overwrites [PROT]; applying that to a hierarchical namespace reads
  across two table rows (**Inference**).
- While vaulted backup is active, blobs can still be soft-deleted but **cannot be
  undeleted**. To undelete, first disable vaulted backup, within the soft delete
  retention period; enabling it again triggers a full backup. Otherwise restore
  from a recovery point to another account.
- While backup is active, `SetBlobExpiry` fails. Cross-container moves are
  unsupported.
- Vaulted backup applies an object replication policy to containers [BKPO]. This
  may block customer-managed failover of a protected account. **Conflict:** [DR]
  says failover is not supported for either account in an object replication
  policy, but its table shows only planned failover as unsupported. The effect
  with vaulted backup is unverified; confirm it by test before relying on both.

Immutability:

- Container-level retention works with a hierarchical namespace. It is not
  compatible with point-in-time restore or last access tracking, and is not
  supported with NFS 3.0 or SFTP [WORM].

Other sources disagree about this feature set. A [PROT] table says snapshots are
not supported while its text offers them, and [FEAT] marks them preview. A
[PROT] table also marks object replication supported, but its footnote limits it
to Blob Storage workloads and [FEAT] marks it unsupported. Do not rely on
either.

### Zones and regional resilience

- **Microsoft recommends** ZRS in the primary region for these workloads [RED].
  LRS stays in one datacentre. GRS and GZRS replicate asynchronously, and GZRS
  needs a region with availability zones and a pair. The archive tier is not
  supported with ZRS, GZRS or RA-GZRS [RED].
- Planned, unplanned and Microsoft-managed failover are supported [DR].
  Vaulted backup may block customer-managed failover; see
  [protection and recovery](#protection-and-recovery).
- After unplanned failover the account is LRS and the original primary copy is
  deleted. Consistency across the files in a directory or container is not
  guaranteed, and the storage resource provider does not fail over [DR].
- **Microsoft recommends** not relying on Microsoft-managed failover [DR].
- Last Sync Time covers ACL metadata. Archived blobs must be rehydrated before
  geo-redundancy can be re-enabled, and NFS 3.0 accounts have no geo-redundancy
  or failover [DR].
- Whether geo priority replication applies to a hierarchical namespace was not
  verified; this design does not use it.

### Performance, lifecycle and cost

**Microsoft recommends** [BP]:

- files of 256 MB to 100 GB; larger files improve performance and cost;
- dates at the end of directory paths, which simplifies ACLs;
- parallel reads and writes, with compute in the same region;
- Parquet or ORC for read-heavy work and Avro for write-heavy work.

Reads and writes are billed in 4 MB increments [BP].

Lifecycle policy changes take up to 24 hours. A policy is read and written as a
whole, a rule takes 10 prefixes, deletion fails in immutable containers, blobs
with an encryption scope cannot be archived, and with soft delete on, deleted
items stay recoverable [LCM]. Delete operations are free; Set Blob Tier is
billed [LCM].

Cost drivers are capacity, tier, redundancy, transactions (which differ by
endpoint), soft-deleted data billed as active, snapshots, backup, private
endpoints, Defender and logs [SOFT], [BP], [WAFB]. Encryption scopes carry a
monthly charge [WAFB]. Prices were not checked.

### Monitoring and alerts

- Resource logs (`StorageBlobLogs`) need a diagnostic setting, and cannot be
  sent to the account being monitored [MON], [BP].
- Microsoft's example alerts cover throttling by response type, availability
  below 99% and egress above 500 GiB per day [MON]. These are examples;
  thresholds are adopter inputs.
- **Recommended:** also alert on failed backup jobs and, for geo-redundant
  accounts, on Last Sync Time exceeding the agreed RPO.

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Storage account with hierarchical namespace | Data store; DL-REQ-001, 003 | Data Lake and Blob APIs | Platform owner; no component |
| Private endpoints and DNS | Controlled paths; DL-REQ-002 | `dfs` and `blob` sub-resources | Network and platform owners; unverified |
| Groups, roles and ACLs | Authorisation; DL-REQ-002 | Microsoft Entra ID, Azure RBAC | Identity and data owners; unverified |
| Backup vault and restore account | Second copy; DL-REQ-003 | Azure Backup | Operations owner; unverified |
| Logs and alerts | Detection and audit; DL-REQ-005 | Diagnostic settings | Operations owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, state | Enterprise supplies scope; platform operates accounts | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Security groups, data roles, privileged access | Identity team supplies; data owners manage membership | Untested |
| Networking | Private endpoints, DNS, compute paths | Network owner supplies; consumers state client networks | Untested |
| Governance | Policy, tags, classification, retention | Governance and data owners decide | No assignment |
| Monitoring | Workspace, alerts, incident routing | Operations supplies; data owners respond to data faults | [Central monitoring](../../patterns/management/central-monitoring.md) maps no storage alerts |

## Security and threat model

Assets are data, ACLs and role assignments, account keys and SAS tokens, backup
copies and logs. Trust boundaries are producer to account, consumer to account
and operator to control plane. No formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| DL-T1: inherited or broad permissions expose data | DL-REQ-002, GR-001, GR-002 | DL-D2, D6; data and security owners | Positive and negative access tests missing | Control-plane roles can obtain keys if enabled; acceptance TBD |
| DL-T2: a pipeline deletes or overwrites data | DL-REQ-003 | DL-D3; data owner | Restore of data and permissions untested | Overwrites since the last copy are lost; undelete needs vaulted backup disabled first; acceptance TBD |
| DL-T3: key or SAS leak bypasses authorisation | DL-REQ-002, GR-002 | Disable Shared Key; security owner | Setting review missing | Any approved exception keeps the risk |
| DL-T4: region loss or failover loses recent writes | DL-REQ-003 | DL-D5 and source replay; operations owner | Failover drill missing | Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | DL-REQ-005 | Storage alerts not mapped |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network access](#network-access) | DL-REQ-002 | Network and subnets only |
| No lake storage pattern exists | Account, endpoints, access, protection | DL-REQ-001 to 006 | Engineering owner to define |

## Well-Architected Framework and evidence

No Well-Architected service guide specific to Data Lake Storage was found in the
service guide index [WAFIX]. A Blob Storage guide exists [WAFB], but some of
its protection advice does not apply to a hierarchical namespace. The grouping
below is this repository's synthesis, not a Microsoft assessment.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | DL-REQ-003, DL-D3, D5 | Zone redundancy, soft delete, second copy, drills | Objectives missing |
| Security | DL-REQ-002, DL-D2, D6 | Groups, ACLs, no keys, private endpoints | ACL administration; no threat model |
| Cost Optimization | DL-REQ-004, DL-D4 | File sizing, lifecycle, tags | Prices unchecked |
| Operational Excellence | DL-REQ-005, DL-D7 | Permissions as reviewed code, alerts | No runbooks |
| Performance Efficiency | DL-REQ-004, DL-D4, D5 | Layout, formats, parallelism, tier choice | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check clients and limits; create containers, roles, root ACLs and protection | Name owner, groups, classification and recovery need; test access | No runbook |
| Operations | Watch throttling, availability and backup; review roles | Fix pipeline faults; review membership | Thresholds TBD |
| Change and transition | Assess feature and client impact; drill planned failover on standard accounts, first confirming whether vaulted backup blocks it [DR], [FEAT], [BKPO] | Test with ABFS before cutover | No migration plan |
| Exceptions and deprecation | Review Shared Key and public access exceptions | Accept risk through the accountable authority | None approved |
| Offboarding | Remove roles, ACLs, endpoints and backup configuration | Authorise export, retention and deletion | Evidence TBD |

## Deployment and guardrails

This repository has no Data Lake Storage module, pattern, deployment root or
Terragrunt unit.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| DL-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | None for storage | Public access and both private endpoints; network and policy owners |
| DL-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None for storage | Minimum TLS, Shared Key and anonymous access; security and policy owners |
| DL-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for storage | Tag values and controls; governance owner |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Tier, redundancy, access model, recovery and threat model | Architecture, security, data and operations; open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised access, denial, restore and failover tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm consumers, region, tier, redundancy, limits and owners.
- [ ] Test every client and required feature against a hierarchical namespace.
- [ ] Resolve and reach both endpoints privately; confirm public access fails.
- [ ] Test allowed and denied access, including existing child items.
- [ ] Restore deleted and overwritten data with its permissions.
- [ ] Confirm the minimum TLS version is set, not left unset.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| DL-OPEN-001 | DL-REQ-001 to 003, DL-D1 to D3 | Namespace, permission and recovery behaviour sourced but not tested; no directory standard | Data and security owners | Open |
| DL-OPEN-002 | DL-REQ-006 | No deployment component or policy coverage | Engineering and policy owners | Open |
| DL-OPEN-003 | DL-REQ-001 to 006 | Targets, owners and register entry missing | Architecture and repository owners | Open |
| DL-OPEN-004 | DL-T1 to T4 | No threat model or risk acceptance | Security owner | Open |
| DL-OPEN-005 | DL-REQ-003 | Undelete procedure with vaulted backup untested; effect of vaulted backup on failover unverified; no restore or failover exercise | Operations owner | Open |

API versions, premium scale targets, SLA, prices and regional availability were
not checked.

## Related artefacts and sources

- Reference architectures: [Blob Storage](azure-blob-storage-platform.md),
  [Managed Lustre](azure-managed-lustre-platform.md),
  [shared baseline](selection-platform-common.md).
- Patterns: [central monitoring](../../patterns/management/central-monitoring.md),
  [virtual network](../../patterns/networking/virtual-network.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide: none identified in this repository.

Microsoft Learn sources, checked 2026-12-08:

- [INTRO] — [Data Lake Storage introduction](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction)
- [BLOBI] — [Introduction to Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-introduction)
- [FEAT] — [Feature support in storage accounts](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-feature-support-in-storage-accounts)
- [KNOWN] — [Known issues](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-known-issues)
- [ACL] — [Access control lists](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control)
- [MODEL] — [Access control model](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control-model)
- [UPG] — [Upgrade to a hierarchical namespace](https://learn.microsoft.com/en-us/azure/storage/blobs/upgrade-to-data-lake-storage-gen2)
- [DR] — [Storage disaster recovery and failover](https://learn.microsoft.com/en-us/azure/storage/common/storage-disaster-recovery-guidance)
- [SOFT] — [Soft delete for blobs](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview)
- [PROT] — [Data protection overview](https://learn.microsoft.com/en-us/azure/storage/blobs/data-protection-overview)
- [WORM] — [Immutable storage](https://learn.microsoft.com/en-us/azure/storage/blobs/immutable-storage-overview)
- [BKP] — [Data Lake Storage backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-data-lake-storage-backup-support-matrix)
- [BKPO] — [Data Lake Storage backup overview](https://learn.microsoft.com/en-us/azure/backup/azure-data-lake-storage-backup-overview)
- [PE] — [Private endpoints for storage](https://learn.microsoft.com/en-us/azure/storage/common/storage-private-endpoints)
- [SCALE] — [Scalability targets for standard accounts](https://learn.microsoft.com/en-us/azure/storage/common/scalability-targets-standard-account)
- [BP] — [Best practices](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-best-practices)
- [RED] — [Storage redundancy](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy)
- [TLS] — [Minimum TLS version](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-minimum-version)
- [TLS12] — [Migrate to TLS 1.2](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-migrate-to-tls2)
- [ENC] — [Encryption at rest](https://learn.microsoft.com/en-us/azure/storage/common/storage-service-encryption)
- [LCM] — [Lifecycle management](https://learn.microsoft.com/en-us/azure/storage/blobs/lifecycle-management-overview)
- [MON] — [Monitor Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/monitor-blob-storage)
- [WAFB] — [Well-Architected guide for Blob Storage](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage)
- [WAFIX] — [Well-Architected service guide index](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
