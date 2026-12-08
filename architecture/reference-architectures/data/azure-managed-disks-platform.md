---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure managed disks platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Data (block storage); compute, security, networking and management dependencies |
| Owner | Compute or storage platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [D-OV] are listed under
[sources](#related-artefacts-and-sources).

## Data loss and deployment risks

Read these before designing or changing anything.

- **A disabled, deleted or expired customer-managed key stops VMs.** VMs with OS
  or data disks using the key shut down automatically, and disk input and output
  generally starts to fail one hour after [D-SSE]. Moving to another tenant might
  also stop customer-managed keys working [D-SSE]. When rotating, keep the old
  and new key versions enabled until re-wrapping completes [D-SSE].
- **Azure Disk Encryption (ADE) retires on 15 September 2028.** After that,
  disks it encrypted fail to unlock after a VM reboot. Backups of ADE VMs must
  be migrated too [D-ENCO].
- **Leaving ADE is a rebuild** with new disks, new VMs and downtime [D-MIG].
  Back up first. For Windows disks and Linux data disks, disable ADE and confirm
  in the guest that decryption has finished before copying; portal status is not
  proof. A copied disk keeps the encryption flag,
  so use the upload method. ADE cannot be disabled on a Linux OS disk: create a
  new VM with a new OS disk and migrate the data [D-MIG].
- **ADE history blocks other options.** A VM that has or ever had ADE cannot use
  encryption at host [D-EAH]. A disk currently or previously encrypted with ADE
  cannot use customer-managed keys [D-SSE].
- **Disks can be deleted with their VM.** Defaults differ by tool; see
  [lifecycle and deletion](#lifecycle-and-deletion) [D-DEL].
- **Disks cannot be shrunk.** Trying might lose data [D-EXP].
- **The local temporary disk is not durable.** Data might be lost during
  maintenance, redeployment or when the VM is stopped [D-OV].
- **Microsoft Entra data access authentication removes protection options.**
  Azure Backup and Site Recovery do not currently support disks secured this way
  [D-AAD].
- **Standard HDD as an OS disk retires on 8 September 2028.** Remaining ones are
  converted automatically at retirement [D-HDD]. Convert on your own schedule.
- **Encryption at host needs subscription registration** of
  `Microsoft.Compute/EncryptionAtHost` before deployment [D-EAH].

## Problem

Teams that run virtual machines need block storage that survives host failure,
performs as the application expects and can be restored. Without a shared
design, disk types are chosen by habit, encryption options block each other
later, snapshots are mistaken for tested backups and disks are deleted or left
unattached by accident.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable block storage for virtual machines | S-REQ-001; [shared baseline](selection-platform-common.md) | Recommended; not an approved requirements record |
| ADE, Standard HDD OS disk and unmanaged disk retirements | [D-ENCO], [D-HDD], [D-UNM] | Product retirements |
| Controlled export paths | [GR-001](../../guardrails/GR-001-network-isolation.md) | Repository guardrail |
| Encryption and authenticated access | [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Repository guardrail |
| Cost attribution | [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrail |

Unmanaged disks retired on 31 March 2026 [D-UNM].

## Benefits

Expected, not measured:

- VM teams choose from a short, supported set of disk configurations;
- encryption, export and deletion behaviour are decided before data arrives;
- restores are tested at the level the application needs.

## Scope

### Applicability

Managed disks are block storage volumes that Azure manages for use with Azure
Virtual Machines [D-OV]. They fit OS disks and per-VM or clustered data disks.

They are not a file share: shared disks have no managed file system accessed
over SMB or NFS [D-SH]. For many large, input and output heavy workloads,
Microsoft says [Elastic SAN](azure-elastic-san-platform.md) can be more cost
effective [D-OV].

Region, disk standards, recovery targets, retention and owners are adopter
inputs.

### Inclusions

Disk types, redundancy, attachment, encryption, import and export controls,
snapshots and backup hand-off, performance, monitoring and disk lifecycle.

### Exclusions

VM design (see the
[VM platform](../compute/azure-virtual-machine-platform.md)), guest file systems
and permissions, application consistency, backup vault design (see
[Azure Backup](../management/azure-backup-platform.md)) and AKS persistent
volumes (see [Container Storage](azure-container-storage-platform.md)). This
design complements the VM design and does not change compute ownership.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component and guardrail controls | MD-OPEN-002 | Engineering role, TBD |
| ADE and Standard HDD OS disk inventory and migration | MD-D2, MD-OPEN-003 | Compute and security roles, TBD |
| Restore runbook and test | MD-D3, MD-OPEN-004 | Recovery role, TBD |
| Threat model | MD-T1–T4, MD-OPEN-005 | Security role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | VM teams request OS and data disks. Interface is block storage attached to a VM, managed through the Azure management plane. | Platform and VM owners; unagreed |
| Variants and prerequisites | Consumer supplies VM size, I/O profile, size and growth, classification, zone and recovery needs. Offered disk types TBD. | Consumer owners; inputs unverified |
| Service expectations | Support hours, recovery point and time objectives and retention TBD; no commitment. | Platform owner; unverified |
| Ownership and boundaries | Platform sets disk standards; compute owner attaches disks and runs the guest; consumer owns consistency and data validation; key and recovery teams run their services. | Split unverified |

## Requirements and traceability

The requirement IDs come from the
[shared baseline](selection-platform-common.md). The table adds the disk
criteria; no separate requirement register exists for managed disks.

| Requirement ID | Disk-specific need | Target or acceptance criteria | Decisions | Validation and evidence |
| --- | --- | --- | --- | --- |
| S-REQ-001 | Supported disk types, redundancy and attachment | Support matrix agreed | MD-D1, D5 | Deployment test missing |
| S-REQ-002 | Encryption, keys, export and management access | Allowed and denied access tested | MD-D2 | Access tests missing |
| S-REQ-003 | Failure, backup and restore | Recovery objectives TBD; restore tested | MD-D3, D5 | Restore evidence missing |
| S-REQ-004 | Performance, capacity and cost | Workload profile and budget TBD | MD-D4 | Benchmark missing |
| S-REQ-005 | Safe change, resize and deletion | Runbooks agreed | MD-D4, D6 | Runbooks missing |
| S-REQ-006 | Implementation and control traceability | Tested revision recorded | MD-D6 | No component or controls |

| Source ID | Source | Verification status |
| --- | --- | --- |
| MD-SRC-001 | Managed disks overview, [D-OV] | Checked 2026-12-08 |
| MD-SRC-002 | Disk encryption overview, [D-ENCO] | Checked 2026-12-08 |

No ADR, pattern or machine-readable traceability model covers managed disks.
This document is the only record of the MD decisions and threats.

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
"Recommended" and "Optional" are proposed here; "External" is owned elsewhere.
A solid arrow is data or configuration flow; a dotted arrow is a reference or
signal. Related: [decisions](#variants-and-key-decisions) and the
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**Managed disks platform, context and logical view.**
[Source](../../diagrams/managed-disks-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: operator or pipeline"]
  subgraph host["Trust boundary: virtual machine and guest (external)"]
    vm["External: virtual machine, guest file system and application"]
  end
  subgraph data["Trust boundary: disk data"]
    disks["Recommended: managed OS and data disks"]
    snaps["Recommended: restore points and incremental snapshots"]
  end
  des["Recommended where required: disk encryption set"]
  vault["External: Key Vault or Managed HSM"]
  backup["External: Azure Backup or Site Recovery"]
  alerts["External: alerts and incident response"]

  operator -->|"create, attach, resize and delete"| disks
  vm -->|"block I/O"| disks
  disks -->|"point-in-time copy"| snaps
  backup -->|"protect; Disk Backup restores to new disks only"| disks
  disks -.->|"encryption reference"| des
  des -->|"uses key"| vault
  disks -.->|"metrics"| alerts
```

Text description: a VM reads and writes its disks. Operators manage the disks
through a separate privileged path. Snapshots and backups hold copies of disk
data, so they need the same protection. A disk encryption set links disks to a
customer-managed key where one is required.

### Deployment view

**Managed disks platform, deployment view.**
[Source](../../diagrams/managed-disks-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline and protected state"]
  client["External: approved disk import or export client"]
  subgraph sub["Subscription (adopter input)"]
    subgraph region["Primary region (adopter input)"]
      vm["External: virtual machine, zonal where the design needs it"]
      disks["Recommended: LRS or ZRS managed disks"]
      access["Optional: disk access resource, same subscription and region"]
      des["Recommended where required: disk encryption set"]
      backup["External: Backup vault"]
      snaps["Recommended: incremental snapshots"]
      subgraph vnet["Virtual network (external)"]
        pe["Optional: private endpoint for disk import and export"]
      end
    end
  end
  subgraph second["Recovery region (adopter input)"]
    copy["Optional: copied snapshots"]
    replica["Optional: disks replicated by Site Recovery"]
  end

  deploy -->|"deploys and configures"| disks
  vm -->|"attaches"| disks
  disks -.->|"uses"| des
  backup -->|"schedules"| snaps
  disks -->|"snapshot"| snaps
  snaps -->|"cross-region copy"| copy
  disks -->|"Site Recovery replication"| replica
  client -->|"import or export"| pe
  pe -->|"private link"| access
  access -.->|"controls export of"| disks
```

Text description: disks sit with their VM in the primary region. The private
endpoint serves only disk import and export, not the VM's own disk traffic.
Copies in a second region are optional and need their own recovery design.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| MD-D1 | S-REQ-001 | Use Premium SSD for OS disks by default, and choose Premium SSD, Premium SSD v2 or Ultra for data disks from measured need. Allow Standard SSD where lower performance and a lower VM SLA are acceptable. | Recommended; [D-TYP], [D-WAF] | TBD |
| MD-D2 | S-REQ-002 | Enable encryption at host on new VMs; use customer-managed keys only for a documented requirement; deny export unless needed. Customer-managed keys add an outage dependency. | Recommended; [D-ENCO], [D-SSE], [D-RIE] | TBD |
| MD-D3 | S-REQ-003 | Protect by the consistency the application needs, and test the restore. A replica or snapshot alone is not a recovery test. | Recommended; [D-BDR], [D-BKM] | TBD |
| MD-D4 | S-REQ-004, 005 | Size from benchmarks of disk and VM limits together; check compatibility and rollback before resizing or converting. | Recommended; [D-MET], [D-CONV] | TBD |
| MD-D5 | S-REQ-001, 003 | Use zone-redundant storage (ZRS) where a disk must survive a zone failure and its type supports it; otherwise rely on application replication across zonal disks. ZRS adds write latency and does not cover loss of a region. | Recommended; [D-RED], [D-BDR] | TBD |
| MD-D6 | S-REQ-005, 006 | Set the delete behaviour explicitly on every attachment, and lock disks that hold data. Locks add a step to authorised removal and have [limits](#identity-and-access). | Recommended; [D-DEL], [D-WAF], [D-LOCK] | TBD |

Microsoft recommends using only Ultra Disk, Premium SSD v2 or Premium SSD for OS
and data disks to get the highest SLA [D-WAF]. Ultra Disk and Premium SSD v2
cannot be OS disks [D-TYP], so MD-D1 deviates only where Standard SSD is
allowed.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason |
| --- | --- | --- | --- |
| [Elastic SAN](azure-elastic-san-platform.md) | S-REQ-001, 004; MD-D1 | Many large, I/O-heavy workloads | Can cost less [D-OV]; adds iSCSI and network design |
| Shared disk | S-REQ-001, 003; MD-D5 | Clustered application with a cluster manager | Cluster manager is required; no host caching [D-SH] |
| Ephemeral OS disk | S-REQ-001; MD-D1 | Stateless VMs that are rebuilt | Not designed here; verify support and behaviour |
| ADE | S-REQ-002; MD-D2 | None for new work | Retiring, and blocks other options |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Disk types and limits

From [D-TYP]. Check the page for the target region and VM size.

| Type | Maximum size (GiB) | Maximum MB/s | Maximum IOPS | OS disk |
| --- | --- | --- | --- | --- |
| Ultra Disk | 65,536 | 10,000 | 400,000 | No |
| Premium SSD v2 | 65,536 | 2,000 | 80,000 | No |
| Premium SSD | 32,767 | 900 | 20,000 | Yes |
| Standard SSD | 32,767 | 750 | 6,000 | Yes |
| Standard HDD | 32,767 | 500 | 2,000; 3,000 only with performance plus | Yes, retiring |

- An OS disk is limited to 4,095 GiB, and an MBR partition table limits use to
  2 TiB [D-OV].
- Ultra Disk has no Azure Compute Gallery, ZRS, availability set or caching
  support, and can only be created empty [D-TYP].
- Premium SSD v2 cannot be used with Azure Compute Gallery and has no host
  caching [D-V2].
- In most regions with availability zones, Premium SSD v2 attaches only to zonal
  VMs [D-V2]. A subset of those regions lets a non-zonal disk attach to a
  non-zonal VM, which starts a background copy of up to 24 hours [D-V2]. Until
  it ends [D-V2]:
  - the disk cannot be resized or its customer-managed key changed;
  - attaching to a running VM might fail;
  - restarting a stopped or deallocated VM might fail, so do not stop or
    deallocate the VM without accepting that risk.
- The default capacity quota is 100 TiB per region per subscription, stated
  separately for Ultra Disk and Premium SSD v2 [D-TYP].
- A subscription can have up to 50,000 disks of each type per region [D-OV].
- Performance plus applies to disks of 513 GiB or larger and can only be enabled
  at creation [D-PP].

### Redundancy, zones and regions

- Locally redundant storage (LRS) keeps three copies in one data centre. ZRS
  replicates synchronously across three zones and is offered only for Premium
  SSD and Standard SSD [D-RED]. ZRS adds write latency [D-RED].
- Stated durability is 11 nines for LRS and 12 nines for ZRS [D-RED]. Disks are
  designed for 99.999% availability [D-OV]; this is not an SLA, and SLA terms
  were not checked.
- If a zone failure affects a VM using ZRS disks, data disks can be force
  detached and used elsewhere. Force detach does not support OS disks [D-RED].
- Zone resilience for the VM itself is in preview; Microsoft says not to use it
  for production VMs [D-RED].
- ZRS does not protect against a regional outage [D-BDR].
- For LRS disks, Site Recovery can provide cross-zone recovery, but not a zero
  recovery point objective [D-RED].
- **Microsoft recommends** ZRS, especially for disks shared between VMs [D-WAF].

### Shared disks

- Shared disks need a cluster manager. Supported types are Ultra Disk, Premium
  SSD v2, Premium SSD and Standard SSD, without host caching [D-SH].
- Across zones, Premium SSD and Standard SSD can be shared only with ZRS. Ultra
  Disk and Premium SSD v2 cannot be shared across zones [D-SH].

### Encryption

- Server-side encryption is always on, but does not encrypt temporary disks or
  disk caches [D-ENCO].
- Version 5 and later VM sizes encrypt their temporary disks and, where used,
  ephemeral OS disks automatically [D-SSE].
- Encryption at host also encrypts temporary disks and caches, and data flows
  encrypted to the storage clusters. The temporary disk uses a platform-managed
  key only [D-ENCO].
- Enabling it on an existing VM needs the VM deallocated and reallocated.
  Support by VM size varies by region and generation [D-SSE].
- **Microsoft recommends** encryption at host for new VMs, or confidential VM OS
  disk encryption for confidential computing workloads [D-ENCO]. Confidential VM
  design is not covered here.
- The disk encryption overview shows server-side encryption alone as "Unhealthy"
  in Defender for Cloud [D-ENCO].

### Customer-managed keys

Use them only where [GR-002](../../guardrails/GR-002-encryption-and-tls.md)
calls for them.

- The key is an RSA 2048, 3072 or 4096-bit key in Key Vault or Managed HSM in
  the disk's region [D-SSE]. Soft delete and purge protection are required
  [D-CMK].
- The disk encryption set, VM, disks and snapshots must be in the same region
  and subscription [D-CMK]. The key vault can be in another subscription in the
  same region [D-SSE].
- Disks, snapshots and images encrypted with customer-managed keys cannot move
  between subscriptions. Moving to another resource group needs the attached VM
  deallocated [D-SSE].
- **Microsoft recommends** automatic rotation to the latest key version. Keep
  the old and new versions enabled until re-wrapping completes [D-SSE].
- A disk using a disk encryption set is not eligible for the AKS Backup vault
  tier [D-AKSB].
- Enabling it on an existing disk needs the VM stopped [D-CMK].
- With incremental snapshots, customer-managed keys cannot later be disabled on
  the disk or its snapshots [D-SSE].
- Double encryption is not available for Ultra Disk or Premium SSD v2 [D-SSE].

See the
[secrets and key management platform](../security/secrets-key-management-platform.md)
for key ownership and recovery.

### Network and import or export

- There is no private endpoint for the VM-to-disk data path. Disk Private Link
  controls import and export only and does not affect a VM's access to attached
  disks [D-PL]. Do not draw a disk attachment as a private endpoint.
- Setting `NetworkAccessPolicy` to `DenyAll` prevents export [D-RIE].
  **Recommended:** make that the default, except for AKS disks that need vault
  tier backup. Only disks of 1 TB or less with public network access enabled,
  Microsoft Entra data access authentication disabled and no disk encryption set
  are eligible [D-AKSB]. **Inference:** `DenyAll` counts as restricted access, so
  it makes a disk ineligible.
- Private import and export uses a disk access resource in the disk's region and
  subscription, with at most 100 concurrent disks or snapshots. A disk cannot be
  uploaded to with both a disk access resource and a disk encryption set [D-PL].
- A built-in policy, "Configure managed disks to disable public network access",
  exists [D-RIE]. This repository does not assign it.

### Identity and access

- Withhold `Microsoft.Compute/disks/beginGetAccess/action`,
  `Microsoft.Compute/snapshots/beginGetAccess/action` and the matching
  `endGetAccess` actions from anyone who must not export data [D-RIE].
- Entra data access authentication needs the "Data Operator for managed disks"
  role or a custom role [D-AAD]. Check the protection limitation above first.
- **Microsoft recommends** against shared access signature (SAS) tokens; if
  used, set expiry to 60 days or less [D-WAF].
- **Microsoft recommends** a Resource Manager lock on the disk [D-WAF].
- Locks apply to management-plane operations only, so they do not protect data
  written inside a disk [D-LOCK].
- Backups fail with a cannot-delete lock on the resource group that Azure Backup
  creates [D-LOCK]. **Recommended:** lock the disk resource, not Azure Backup's
  restore point resource group.

### Backup and recovery

Choose by the consistency needed [D-BDR]:

| Method | Consistency | Notes |
| --- | --- | --- |
| Snapshot of a running VM | Might contain partial operations; disks may be captured at different times | Not enough for multi-disk applications |
| VM restore points | Application-consistent snapshots of all managed disks; the Microsoft table shows application consistency for Windows and file system consistency for Linux | Add application quiescing on Linux where needed |
| Azure Disk Backup | Crash-consistent | Limits below |
| Azure VM Backup | Application-consistent, including data disks | Use to restore a whole VM, a file or folder, or to a secondary region |

Azure Disk Backup limits [D-BKM]:

- operational tier only: backups are not copied to the vault;
- ADE disks cannot be protected;
- no restore to the original location and no multi-disk point in time;
- retention up to 1 year or 450 disk snapshots, with vault and disk in the same
  region;
- hourly backup for Premium SSD v2 and Ultra Disk is every 12 hours only, or
  daily;
- restoring a disk that uses a customer-managed key needs the key active and
  accessible;
- no cross-subscription restore for disks using customer-managed keys through a
  disk encryption set;
- **deleting a backup instance deletes all its backup data**.

For AKS persistent disks, use Azure Backup for AKS [D-BKM]. Its vault tier has
[eligibility limits](#network-and-import-or-export) that export denial or a disk
encryption set can break.

Incremental snapshots:

- use ZRS automatically where available, otherwise LRS [D-SNAP];
- are limited to 500 per disk and 7 per disk per 5 minutes [D-SNAP];
- can be copied to another region [D-BDR];
- cannot be moved to another subscription or resource group [D-SNAP];
- for Ultra Disk and Premium SSD v2, cannot be used until the background copy
  finishes unless instant access is enabled, allow at most 3 pending copies and
  fail if the disk is resized during a copy [D-SNAP].

Instant access lasts 60 to 300 minutes. Until the copy ends, those snapshots do
not protect against disk failure [D-IA].

Disks created from snapshots might perform worse for a time while data hydrates
[D-IA]. Include this in recovery time estimates.

### Performance, resize and conversion

- Benchmark disk and VM limits together; either can cap throughput [D-MET].
- Back up data before expanding a disk [D-EXP].
- Online expansion is supported only for data disks [D-EXP].
- For a Standard HDD, Standard SSD or Premium SSD disk of 4 TiB or less,
  deallocate the VM and detach the disk before expanding beyond 4 TiB. One
  already larger than 4 TiB can be expanded without deallocating [D-EXP].
- Online expansion of Ultra Disk and Premium SSD v2 is documented for VMs using
  NVMe controllers [D-EXP].
- Ultra Disk and Premium SSD v2 allow four performance changes in 24 hours;
  creating a Premium SSD v2 disk counts as one [D-TYP].
- Premium SSD offers on-demand bursting from P30; smaller sizes list a
  30-minute burst [D-TYP].
- Changing disk type needs a restart and is limited to twice a day [D-CONV].
- Converting to Premium SSD v2 does not work for OS disks; disable caching,
  bursting, double encryption and Site Recovery first. It cannot be switched
  directly back to another type [D-CONV].
- Before converting to Premium SSD v2, also [D-CONV]:
  - switch a VM with Azure Backup to the Enhanced backup policy;
  - detach a shared disk from all VMs;
  - note that only 512-byte sector size results, and disks created from an
    Azure Compute Gallery image cannot be converted.
- Until that conversion completes, performance is degraded and the
  customer-managed key cannot be changed [D-CONV].
- In most cases Ultra Disk cannot be converted to or from another type
  [D-CONV].

### Monitoring

- Alert on "Data Disk IOPS Consumed Percentage"; at 100% the application is I/O
  capped. Also watch VM caps such as "VM Uncached IOPS Consumed Percentage"
  [D-MET].
- Latency metrics are in preview and do not cover disks on VMs using the NVMe
  disk controller [D-MET].
- **Microsoft recommends** analysing metrics and creating alerts [D-WAF]. No
  Microsoft thresholds were found; set them from the workload.

### Lifecycle and deletion

The deletion page conflicts with itself [D-DEL]. It says the portal sets a new
OS disk to delete with the VM by default (an existing OS disk defaults to
detach), and that disks of Flexible scale sets default to `Delete`. It also says
VMs created with the CLI default to detaching the OS disk, and its FAQ says disk
data is not automatically deleted. **Recommended:** set `deleteOption`
explicitly on every OS and data disk and check it in review (MD-D6).

Shared disks cannot be set to `Delete`. Use force delete only when you do not
intend to reuse the virtual hard disks [D-DEL].

Detached disks keep charging [D-DEL]. **Microsoft recommends** searching for
unattached disks [D-WAF].

### Cost drivers

- Provisioned size, rounded up to an offered size [D-TYP].
- For Ultra Disk and Premium SSD v2: capacity, IOPS and throughput. Premium
  SSD v2 includes 3,000 IOPS and 125 MB/s without extra charge [D-TYP].
- Transactions on Standard disks [D-TYP].
- A reservation fee on an Ultra-capable VM with no Ultra Disk attached [D-TYP].
- An extra charge per VM mount for shared Premium SSD; none for shared Ultra
  Disk or Premium SSD v2 [D-SH].
- Snapshots, billed on used size [D-SNAP]; instant access adds storage and
  restore fees [D-IA].
- One-year reservations exist for Premium SSD P30 to P80 [D-TYP].

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| Delete with VM | Same page gives differing defaults [D-DEL] | Set `deleteOption` explicitly |
| Instant access snapshots | [D-NEW] calls it public preview; [D-IA] shows no preview label | General availability unverified |
| Not checked | Site Recovery support matrix, encryption at host support by VM size and region, SLA terms, policy definition IDs, Terraform provider coverage | Verify before use |

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Managed disks | Block storage; S-REQ-001, 004 | VM attachment, management plane | Platform and compute; no component |
| Disk encryption set and key | Customer-managed encryption; S-REQ-002 | Key Vault or Managed HSM | Security; unverified |
| Disk access | Private import and export; S-REQ-002 | Private endpoint and DNS | Network; unverified |
| Restore points, snapshots, backup | Recovery; S-REQ-003 | Azure Backup, Site Recovery | Recovery owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, provider registration, state | Enterprise supplies scope; platform sets standards | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Disk, snapshot and export roles | Identity team assigns; platform reviews | Untested |
| Networking | Private endpoint and DNS for import and export only | Network owner supplies | Untested |
| Governance | Export policy, tags, locks, exceptions | Governance and security decide | No assignment |
| Monitoring | Metrics, alerts, incident routing | Operations supplies; consumer supplies contacts | No alerts mapped |

## Security and threat model

Assets are disk data, snapshots, restore points, export tokens and keys. Trust
boundaries are operator to management plane, VM to disk, and disk to export,
backup and key services. Guest permissions are the consumer's. No formal threat
model or risk acceptance exists.

| Threat or risk ID | Requirement and guardrail | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| MD-T1: unauthorised export, snapshot or attachment | S-REQ-002; GR-001, GR-002 | Deny export, restrict access actions; compute and security | Denied export test missing | Privileged roles remain; TBD |
| MD-T2: inconsistent restore or unavailable key | S-REQ-003; GR-002 | Application-consistent protection, key protection and alerts; data, recovery and security | Full restore and key recovery tests missing | Key loss stops VMs; TBD |
| MD-T3: disk or backup data deleted | S-REQ-003, 005 | Explicit `deleteOption`, locks, restricted backup instance deletion; platform | Delete test missing | Privileged error remains; TBD |
| MD-T4: ADE disks fail to unlock after retirement | S-REQ-003, 005 | Inventory and rebuild before 15 September 2028; compute and security | Inventory missing | Open until migrated |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| No managed disk pattern exists | All of [platform design](#platform-design) | S-REQ-001–006 | Engineering owner to define |
| [Private Key Vault](../../patterns/security/private-key-vault.md) | [Customer-managed keys](#customer-managed-keys) | S-REQ-002 | Disk encryption set integration not verified |

## Well-Architected Framework and evidence

Microsoft publishes a Well-Architected service guide for Azure Disk Storage
[D-WAF]. This table is a platform-level reading of it and the product pages, not
a certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | S-REQ-003; MD-D3, D5 | Redundancy by failure type; tested restore | ZRS limited to two types; objectives unknown |
| Security | S-REQ-002; MD-D2 | Encryption at host, export denied, restricted roles | Keys add an outage dependency; no threat model |
| Cost Optimization | S-REQ-004; MD-D1, D4 | Size to demand; find unattached disks and old snapshots | Standard SSD trades VM SLA for cost |
| Operational Excellence | S-REQ-005; MD-D6 | Explicit lifecycle settings, monitored retirements | No component or runbooks |
| Performance Efficiency | S-REQ-004; MD-D4 | Benchmark disk and VM limits together | No measurements |

**Microsoft recommends** enabling Microsoft Defender for Cloud [D-WAF]; plan
choice belongs to the security platform.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check type, VM size, zone, encryption registration and protection | Supply I/O, size, classification and recovery needs | No runbook |
| Operations | Watch caps, capacity, backup jobs, keys and unattached disks | Application consistency and restore validation | Thresholds TBD |
| Change and transition | Plan resize, conversion and ADE migration with rollback points | Test application and accept downtime | Some conversions cannot be reversed directly |
| Exceptions and deprecation | Track retirements and export exceptions | Risk owner accepts | None approved |
| Offboarding | Remove access, locks, disks, snapshots and backup instances only with authority | Data owner authorises retention and disposal | No runbook |

## Deployment and guardrails

This repository has no managed disk module, pattern, deployment root or
Terragrunt unit. Azure Verified Module and provider coverage were not checked.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| S-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | None in this repository; built-in policy noted above | Export denial; network and policy owners |
| S-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None | Encryption at host and key controls; security and policy owners |
| S-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for disks or snapshots | Tags, including snapshots created by tools; governance owner |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Review readiness | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Disk standards, key model, threat model and responsibilities | Architecture, security and operations; open |
| Deployable | Component, controls, tests and runbooks at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised restore, export denial and alert tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm disk standards, recovery targets, retention and owners.
- [ ] Check disk type, zone and encryption at host support for region and VM size.
- [ ] Test denied export and role assignments.
- [ ] Restore a multi-disk application and a key.
- [ ] Check `deleteOption` and locks on a test VM.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| MD-OPEN-001 | MD-D1–D5 | Attachment, encryption and recovery split not agreed | Compute, data and security owners | Open |
| MD-OPEN-002 | S-REQ-006 | Provider, module, root and control coverage unverified | Engineering owner | Open |
| MD-OPEN-003 | MD-D2, MD-T4 | ADE, Standard HDD OS disk and unmanaged disk inventory | Compute and security owners | Open |
| MD-OPEN-004 | MD-D3 | No recovery objectives or restore evidence | Recovery and consumer owners | Open |
| MD-OPEN-005 | MD-T1–T4 | No threat model or risk acceptance | Security owner | Open |

## Related artefacts and sources

- Reference architectures:
  [virtual machines](../compute/azure-virtual-machine-platform.md),
  [Azure Backup](../management/azure-backup-platform.md),
  [Site Recovery](../management/azure-site-recovery-platform.md),
  [Elastic SAN](azure-elastic-san-platform.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide and ADR: none for managed disks.

Microsoft Learn sources, checked 2026-12-08:

- [D-OV] — [Managed disks overview](https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview)
- [D-TYP] — [Disk types](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-types)
- [D-RED] — [Disk redundancy](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-redundancy)
- [D-ENCO] — [Disk encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)
- [D-SSE] — [Server-side encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption)
- [D-EAH] — [Enable encryption at host](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal)
- [D-CMK] — [Enable customer-managed keys](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-customer-managed-keys-portal)
- [D-MIG] — [Migrate from Azure Disk Encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate)
- [D-PL] — [Private links for disk import and export](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-private-links-for-import-export-portal)
- [D-RIE] — [Restrict import and export](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview)
- [D-AAD] — [Secure disk upload and download](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-secure-upload-download)
- [D-SNAP] — [Incremental snapshots](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-incremental-snapshots)
- [D-IA] — [Instant access snapshots](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-instant-access-snapshots)
- [D-BDR] — [Backup and disaster recovery for disks](https://learn.microsoft.com/en-us/azure/virtual-machines/backup-and-disaster-recovery-for-azure-iaas-disks)
- [D-BKM] — [Disk Backup support matrix](https://learn.microsoft.com/en-us/azure/backup/disk-backup-support-matrix)
- [D-EXP] — [Expand disks](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/expand-disks)
- [D-CONV] — [Convert disk types](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-convert-types)
- [D-V2] — [Deploy Premium SSD v2](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-deploy-premium-v2)
- [D-SH] — [Shared disks](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-shared)
- [D-PP] — [Performance plus](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-performance)
- [D-MET] — [Disk metrics](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-metrics)
- [D-DEL] — [Delete a VM and attached resources](https://learn.microsoft.com/en-us/azure/virtual-machines/delete)
- [D-HDD] — [Standard HDD OS disk retirement](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-hdd-os-retirement)
- [D-UNM] — [Unmanaged disks retirement](https://learn.microsoft.com/en-us/azure/virtual-machines/unmanaged-disks-deprecation)
- [D-NEW] — [What's new in disk storage](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-whats-new)
- [D-WAF] — [Well-Architected guide for Azure Disk Storage](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-disk-storage)
- [D-LOCK] — [Lock resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
- [D-AKSB] — [AKS Backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix)
