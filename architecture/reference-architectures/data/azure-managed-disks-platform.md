---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure managed disks platform reference architecture

This is a draft design for Azure managed disks, the block storage volumes that
Azure manages for virtual machines (VMs). It is for platform and VM teams who
set or use disk standards. It is not for file shares.

1. Read the [data loss and deployment risks](#data-loss-and-deployment-risks).
2. Make the [decisions](#variants-and-key-decisions): disk type, encryption,
   export, redundancy, recovery and deletion behaviour.
3. Follow the [first deployment order](#first-deployment-order). Nothing here has
   been verified end to end. A scoped Terraform candidate exists, as described below.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.3. Replaces draft 0.2 and outline 0.1 |
| Domain | Data (block storage), with compute, security, networking and management dependencies |
| Owner | Compute or storage platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-12. Checked zone recovery, snapshots, backup limits and the landing zone root. No live service test or formal approval. |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [D-OV] are listed under
[sources](#related-artefacts-and-sources).

## Data loss and deployment risks

Read these before designing or changing anything.

- **A disabled, deleted or expired customer-managed key stops VMs.** VMs with OS
  or data disks using the key shut down automatically. Disk input and output
  (I/O) generally starts to fail one hour after. The VMs will not boot until the
  key is enabled again or you assign a new key [D-SSE]. See
  [key loss recovery](#key-loss-alerts-and-recovery).
- Moving to another Microsoft Entra tenant might also stop customer-managed keys
  working [D-SSE].
- When rotating a key, keep the old and new key versions enabled until
  re-wrapping completes [D-SSE].
- **Azure Site Recovery does not apply key changes to a protected VM.** This
  includes automatic or manual rotation, a new key URL and a new disk encryption
  set. Disable and re-enable replication to use the new configuration [D-ASRK].
  Agree how to protect the workload during the gap. Verify a new recovery
  point and test access to the target key before relying on the replica.
- **Azure Disk Encryption (ADE) retires on 15 September 2028.** After that,
  disks it encrypted fail to unlock after a VM reboot. Backups of ADE VMs must
  be migrated too [D-ENCO].
- **Leaving ADE is a rebuild** with new disks, new VMs and downtime [D-MIG].
  Follow [leaving ADE](#leaving-azure-disk-encryption).
- **ADE history blocks other options.** A VM that has or ever had ADE cannot use
  encryption at host [D-EAH]. A disk currently or previously encrypted with ADE
  cannot use customer-managed keys [D-SSE].
- **Disks can be deleted with their VM.** Defaults differ by tool. See
  [lifecycle and deletion](#lifecycle-and-deletion) [D-DEL].
- **Disks cannot be shrunk.** Trying might lose data [D-EXP].
- **The local temporary disk is not durable.** Data might be lost during
  maintenance, redeployment or when the VM is stopped [D-OV].
- **Microsoft Entra data access authentication removes protection options.**
  Azure Backup and Site Recovery do not currently support disks secured this way
  [D-AAD].
- **Standard HDD as an OS disk retires on 8 September 2028.** Azure automatically
  converts remaining OS disks to Standard SSD [D-HDD]. Budget for the change.
  Migrate in a planned window to avoid an unexpected interruption. Data disks
  are outside this retirement.
- **Encryption at host needs subscription registration** of
  `Microsoft.Compute/EncryptionAtHost` before deployment [D-EAH].

### Leaving Azure Disk Encryption

To find ADE-encrypted VMs and scale set instances, use the Microsoft sample
scripts [D-ADES]. No method was found here to list VMs that had ADE in the past.

Before any case, back up the data. Test on a non-production VM if possible, and
record the VM configuration [D-MIG].

**Windows VMs, and Linux VMs where only data disks are encrypted** [D-MIG]:

1. Disable ADE.
2. Confirm inside the guest that decryption has finished. On Windows,
   `manage-bde -status` shows every volume "Fully Decrypted". On Linux,
   `cryptsetup status` and `lsblk` show no active encrypted mappings. Portal
   status is not proof.
3. Create each new disk with the **upload** method: create an empty disk for
   upload, 512 bytes larger than the source, then copy the data into it with
   AzCopy. A snapshot or a disk copy keeps the ADE flag, so do not use them.
4. Create a new VM from the new disks with encryption at host.
5. Check `securityProfile.encryptionAtHost`, the applications and the data.
6. Only then delete the original VM and disks.

**Linux VMs with an encrypted OS disk** [D-MIG]:

1. Do not try to disable ADE. Azure does not support it on a Linux OS disk.
2. Create a new VM with a new OS disk and encryption at host.
3. Copy the data and configuration to it, then test.
4. Only then remove the original VM.

Remove a domain-joined VM from the domain before you delete it [D-MIG].
**Inference:** the upload method needs access that a `DenyAll` network access
policy refuses, so plan an approved, temporary change.

## Problem

Teams that run virtual machines need block storage that survives host failure,
performs as the application expects and can be restored. Without a shared
design:

- teams choose disk types by habit;
- one encryption option blocks another later;
- teams mistake snapshots for tested backups;
- disks are deleted or left unattached by accident.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable block storage for virtual machines | S-REQ-001, [shared baseline](selection-platform-common.md) | Recommended. Not an approved requirements record |
| ADE, Standard HDD OS disk and unmanaged disk retirements | [D-ENCO], [D-HDD], [D-UNM] | Product retirements |
| Controlled export paths | [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Repository guardrail |
| Encryption and authenticated access | [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Repository guardrail |
| Cost attribution | [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrail |

Unmanaged disks retired on 31 March 2026 [D-UNM].

## Benefits

Expected, not measured:

- VM teams choose from a short, supported set of disk configurations;
- teams decide encryption, export and deletion behaviour before data arrives;
- teams test restores at the level the application needs.

## Scope

### Applicability

Managed disks are block storage volumes that Azure manages for use with Azure
VMs [D-OV]. They fit OS disks and per-VM or clustered data disks.

They are not a file share: shared disks have no managed file system accessed
over SMB or NFS [D-SH]. For many large, input and output heavy workloads,
Microsoft says [Azure Elastic SAN](azure-elastic-san-platform.md) can be more cost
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

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Guardrail controls and remaining disk profiles (candidate data-disk module exists) | MD-OPEN-002 | Engineering role, TBD |
| ADE and Standard HDD OS disk inventory and migration | MD-D2, MD-OPEN-003 | Compute and security roles, TBD |
| Restore test and verified runbook (candidate operations runbook exists) | MD-D3, MD-OPEN-004 | Recovery role, TBD |
| Threat model | MD-T1–T4, MD-OPEN-005 | Security role, TBD |
| Regional recovery and failback design | MD-D3, MD-OPEN-006 | Recovery role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | VM teams request OS and data disks. The interface is block storage attached to a VM, managed through the Azure management plane. | Platform and VM owners. Unagreed |
| Variants and prerequisites | The consumer supplies VM size, I/O profile, size and growth, classification, zone and recovery needs. Offered disk types TBD. | Consumer owners. Inputs unverified |
| Service expectations | Support hours, recovery point objective (RPO), recovery time objective and retention TBD. No commitment. | Platform owner. Unverified |
| Ownership and boundaries | The platform owner sets disk standards. The compute owner attaches disks and runs the guest. The consumer owns consistency and data validation. Key and recovery teams run their services. | Split unverified |

## Requirements and traceability

The requirement IDs come from the
[shared baseline](selection-platform-common.md). The table adds the disk
criteria. No separate requirement register exists for managed disks.

| Requirement ID | Disk-specific need | Target or acceptance criteria | Decisions | Validation and evidence |
| --- | --- | --- | --- | --- |
| S-REQ-001 | Supported disk types, redundancy and attachment | Support matrix agreed | MD-D1, D5 | Deployment test missing |
| S-REQ-002 | Encryption, keys, export and management access | Allowed and denied access tested | MD-D2 | Access tests missing |
| S-REQ-003 | Failure, backup and restore | Recovery objectives TBD. Restore tested | MD-D3, D5 | Restore evidence missing |
| S-REQ-004 | Performance, capacity and cost | Workload profile and budget TBD | MD-D4 | Benchmark missing |
| S-REQ-005 | Safe change, resize and deletion | Runbooks agreed | MD-D4, D6 | Candidate [operations runbook](../../runbooks/managed-disks-operations.md) exists (untested) |
| S-REQ-006 | Implementation and control traceability | Tested revision recorded | MD-D6 | Candidate component exists. Controls and live outcomes remain partial |

| Source ID | Source | Verification status |
| --- | --- | --- |
| MD-SRC-001 | Managed disks overview, [D-OV] | Checked 2026-12-08 |
| MD-SRC-002 | Disk encryption overview, [D-ENCO] | Checked 2026-12-08 |

The [managed-disk pattern](../../patterns/data/disks-managed.md) and its requirement dispositions cover a narrow data-disk candidate.
No adopted architecture decision record (ADR) or complete machine-readable platform model is claimed. Apply the [Managed Disks standard](../../standards/managed-disks.md) alongside GR-001 to GR-003.
This document records the MD decisions and threats.

## Diagrams

These design examples show proposed paths. Solid arrows show the main
relationships. Dashed arrows show optional choices. The adopting team
assigns ownership. Version 0.3, 12 December 2026. See the
[decisions](#variants-and-key-decisions) and the
[ADR catalogue](../../standards/decisions/README.md).

### Context and logical view

The VM uses its attached disks directly. Administrators control export separately.
[Source](../../diagrams/managed-disks-platform-logical.mmd).

```mermaid
flowchart TB
  vm["Virtual machine"]
  admin["Disk administrator"]
  subgraph storage["Managed disk resources"]
    disk["OS and data disks"]
    snap["Incremental snapshots"]
  end
  vm -->|"Block reads and writes"| disk
  admin -->|"Manage attachment and export policy"| disk
  disk -->|"Capture disk state"| snap
  disk -.->|"Customer-managed encryption"| des["Disk encryption set"]
  des -->|"Use key"| key["Key Vault or Managed HSM"]
  snap -->|"Restore as"| newdisk["New disk"]
```

A VM reads and writes its disks. Operators manage the disks
through a separate privileged path. Snapshots and backups hold copies of disk
data, so they need the same protection. A disk encryption set links disks to a
customer-managed key where one is required.

### Deployment view

The private endpoint is for approved transfers. The recovery region needs a separate copy.
[Source](../../diagrams/managed-disks-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph primary["Primary region"]
    subgraph vnet["Virtual network"]
      client["Transfer client"]
      pe["Private endpoint"]
    end
    access["Disk access resource"]
    disk["Managed disk"]
    snap["Incremental snapshot"]
    client -->|"Approved import or export"| pe
    pe -->|"Private Link"| access
    access -->|"Restrict transfer path"| disk
    disk -->|"Snapshot"| snap
  end
  subgraph recovery["Optional recovery region"]
    copy["Snapshot copy"]
    target["Recovered disk"]
    copy -->|"Create"| target
  end
  snap -.->|"Copy across regions"| copy
```

Disks sit with their VM in the primary region. The private
endpoint serves only disk import and export, not the VM's own disk traffic.
Copies in a second region are optional and need their own
[regional recovery](#regional-recovery) design. With customer-managed keys, Site
Recovery needs a disk encryption set in that region.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| MD-D1 | S-REQ-001 | Use Premium SSD for OS disks by default. Choose data disks with the table below. Allow Standard SSD where lower performance and a lower VM service level agreement (SLA) are acceptable. | Recommended. [D-TYP], [D-WAF] | TBD |
| MD-D2 | S-REQ-002 | Enable encryption at host on new VMs. Use customer-managed keys only for a documented requirement, because they add an outage dependency. Deny export unless needed. | Recommended. [D-ENCO], [D-SSE], [D-RIE] | TBD |
| MD-D3 | S-REQ-003 | Protect by the consistency the application needs, and test the restore. A replica or snapshot alone is not a recovery test. | Recommended. [D-BDR], [D-BKM] | TBD |
| MD-D4 | S-REQ-004, 005 | Size from benchmarks of disk and VM limits together. Check compatibility and rollback before resizing or converting. | Recommended. [D-MET], [D-CONV] | TBD |
| MD-D5 | S-REQ-001, 003 | Use zone-redundant storage (ZRS) where a disk must survive a zone failure and its type supports it. Otherwise rely on application replication across zonal disks. ZRS adds write latency and does not cover loss of a region. | Recommended. [D-RED], [D-BDR] | TBD |
| MD-D6 | S-REQ-005, 006 | Set the delete behaviour explicitly on every attachment, and lock disks that hold data. Locks add a step to authorised removal and have [limits](#identity-and-access). | Recommended. [D-DEL], [D-WAF], [D-LOCK] | TBD |

**Recommended** data disk choice for MD-D1, from the
[disk types and limits](#disk-types-and-limits):

| Type | Choose when | Do not choose when |
| --- | --- | --- |
| Premium SSD | Benchmarked need fits within 20,000 IOPS (I/O operations per second) and 900 MB/s, or you need ZRS or host caching | Need exceeds those maximums |
| Premium SSD v2 | You need to set IOPS and throughput separately, or need up to 80,000 IOPS and 2,000 MB/s | You need an OS disk, ZRS, host caching or Azure Compute Gallery, or the VM's zone setup does not support it |
| Ultra Disk | Need exceeds Premium SSD v2 maximums | You need an OS disk, ZRS, caching, availability sets or Azure Compute Gallery |

Microsoft recommends using only Ultra Disk, Premium SSD v2 or Premium SSD for OS
and data disks to get the highest SLA [D-WAF]. Ultra Disk and Premium SSD v2
cannot be OS disks [D-TYP]. MD-D1 deviates from this advice only where Standard
SSD is allowed.

MD-D5 also deviates from [Microsoft's ZRS advice](#redundancy-zones-and-regions).
It asks for ZRS only where a disk must survive a zone failure, because ZRS adds
write latency and applications may replicate their own data. The cost difference
was not checked.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason |
| --- | --- | --- | --- |
| [Elastic SAN](azure-elastic-san-platform.md) | S-REQ-001, 004, MD-D1 | Many large, I/O-heavy workloads | Can cost less [D-OV]. Adds iSCSI and network design |
| Shared disk | S-REQ-001, 003, MD-D5 | Clustered application with a cluster manager | A cluster manager is required. No host caching [D-SH] |
| Ephemeral OS disk | S-REQ-001, MD-D1 | Stateless VMs that are rebuilt | Not designed here. Verify support and behaviour |
| ADE | S-REQ-002, MD-D2 | None for new work | Retiring, and blocks other options |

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
| Standard HDD | 32,767 | 500 | 2,000, or 3,000 only with performance plus | Yes, retiring |

- An OS disk is limited to 4,095 GiB. A master boot record (MBR) partition table
  limits use to 2 TiB [D-OV].
- Ultra Disk has no Azure Compute Gallery, ZRS, availability set or caching
  support, and can only be created empty [D-TYP].
- Premium SSD v2 cannot be used with Azure Compute Gallery and has no host
  caching [D-V2].
- In most regions with availability zones, Premium SSD v2 attaches only to zonal
  VMs [D-V2].
- A subset of those regions lets a non-zonal disk attach to a non-zonal VM. This
  starts a background copy of up to 24 hours [D-V2]. Until it ends [D-V2]:
  - a non-zonal disk created from a snapshot, including an instant access
    snapshot, cannot be attached to a non-zonal VM;
  - the disk cannot be resized or its customer-managed key changed;
  - attaching to a running VM might fail;
  - restarting a stopped or deallocated VM might fail, so do not stop or
    deallocate the VM without accepting that risk.
- The default capacity quota is 100 TiB per region per subscription, stated
  separately for Ultra Disk and Premium SSD v2 [D-TYP].
- A subscription can have up to 50,000 disks of each type per region [D-OV].
- Performance plus is an option that raises performance limits. It applies to
  disks of 513 GiB or larger and can only be enabled at creation [D-PP].

### Redundancy, zones and regions

- Locally redundant storage (LRS) keeps three copies in one data centre. ZRS
  replicates synchronously across three zones and is offered only for Premium
  SSD and Standard SSD [D-RED]. ZRS adds write latency [D-RED].
- Stated durability is 11 nines for LRS and 12 nines for ZRS [D-RED].
- Disks are designed for 99.999% availability [D-OV]. This is not an SLA, and SLA
  terms were not checked.
- If a zone failure affects a VM using ZRS disks, use the
  [recovery path for the attachment type](https://learn.microsoft.com/en-us/azure/reliability/reliability-storage-disk).
  For a non-shared data disk, isolate the failed writer before forcing a
  detach. Attach to a replacement VM in a healthy zone and check the file
  system and application data. Force detach does not support OS disks [D-RED].
  For a shared disk, test cluster failover to a VM already attached in a
  different zone. Verify that only the intended node can write.
- Zone resilience for the VM itself is in preview. Microsoft says not to use it
  for production VMs [D-RED].
- ZRS does not protect against a regional outage [D-BDR].
- For LRS disks, Site Recovery can provide cross-zone recovery, but not a zero
  RPO [D-RED].
- **Microsoft recommends** ZRS, especially for disks shared between VMs [D-WAF].

### Regional recovery

Not designed in detail. **Recommended** minimum before you rely on a second
region:

1. Choose the method: copied incremental snapshots, Azure VM Backup restore to a
   secondary region, or Site Recovery replication [D-BDR]. Cross-region copy of
   VM restore points is labelled preview in the comparison table [D-BDR].
2. With customer-managed keys and Site Recovery, create the disk encryption sets
   in the target subscription and region before you enable replication. Each
   needs Get, Wrap Key and Unwrap Key access to a key vault in that region
   [D-ASRK]. Key needs for copied snapshots were not checked.
3. Restore in this order: keys and encryption sets, then disks, then VMs, then
   application checks.
4. Test the failover and record the time taken.

To fail back with Site Recovery, first commit the failover (status "Failover
committed") and confirm the primary region is available [D-REPR]. Then reprotect
the VMs in the secondary region, wait for replication, and fail over to the
primary region. Failed-over VMs are unprotected until you reprotect them
[D-REPR]. The failback runbook is open (MD-OPEN-006).

### Shared disks

- Shared disks need a cluster manager. Supported types are Ultra Disk, Premium
  SSD v2, Premium SSD and Standard SSD, without host caching [D-SH].
- Across zones, Premium SSD and Standard SSD can be shared only with ZRS. Ultra
  Disk and Premium SSD v2 cannot be shared across zones [D-SH].
- For shared Premium SSD and Standard SSD, Azure Backup is available through
  Azure Disk Backup [D-SH]. It is crash-consistent [D-BDR] and takes no
  multi-disk point in time [D-BKM]. **Inference:** do not plan on Azure VM
  Backup for these disks.
- For those two types, Site Recovery is supported only in certain scenarios
  [D-SH]. Check its shared disk support matrix.
- **Recommended:** plan application-level backup for clusters.

### Encryption

- Server-side encryption (SSE) is always on, but does not encrypt temporary disks
  or disk caches [D-ENCO].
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

Use them only where [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md)
calls for them. A disk encryption set is the Azure resource that links disks to
your key.

- The key is an RSA 2048, 3072 or 4096-bit key in Key Vault or Managed HSM
  (hardware security module) in the disk's region [D-SSE]. Soft delete and purge
  protection are required [D-CMK].
- The disk encryption set, VM, disks and snapshots must be in the same region
  and subscription [D-CMK]. The key vault can be in another subscription in the
  same region [D-SSE].
- Give the disk encryption set's managed identity `get`, `wrapkey` and
  `unwrapkey` on the key. In Key Vault, **Recommended:** assign Key Vault Crypto
  Service Encryption User [D-ROLE]. In Managed HSM, use Managed HSM Crypto
  Service Encryption User [D-HSMR].
- If the key vault firewall is on, allow trusted Microsoft services. This lets
  Azure Disk Storage with a disk encryption set reach the vault. It still needs
  the permissions above. If the vault's public network access is set to "Secure
  by perimeter", the bypass is overridden. Trusted services are then blocked
  unless an explicit perimeter access rule admits them [D-KVNET]. Managed HSM
  networking was not checked.
- Disks, snapshots and images encrypted with customer-managed keys cannot move
  between subscriptions. Moving to another resource group needs the attached VM
  deallocated [D-SSE].
- **Microsoft recommends** automatic rotation to the latest key version. Keep
  the old and new versions enabled until re-wrapping completes [D-SSE]. For VMs
  protected by Site Recovery, see the
  [replication warning](#data-loss-and-deployment-risks).
- A disk using a disk encryption set is not eligible for the vault tier of Azure
  Backup for Azure Kubernetes Service (AKS) [D-AKSB].
- Enabling it on an existing disk needs the VM stopped [D-CMK].
- If a disk has incremental snapshots, customer-managed keys cannot later be
  disabled on the disk or its snapshots [D-SSE].
- Double encryption is not available for Ultra Disk or Premium SSD v2 [D-SSE].

See the
[secrets and key management platform](../security/secrets-key-management-platform.md)
for key ownership and recovery.

### Key loss alerts and recovery

**Recommended** alerts, owned by the security and operations roles:

- key near expiry and key expired, using Key Vault events [D-KVEV];
- key disable or delete, and vault access changes, using Key Vault logging
  [D-KVLOG] and the activity log.

To recover:

1. Restore access: recover a soft-deleted key, enable a disabled key, fix the
   permissions or network rule, or assign a new key [D-SSE], [D-CMK].
2. Start the VMs. They will not boot before the key is usable [D-SSE].
3. Check that the VMs run and the application data is correct.

This sequence has not been tested.

### Network and import or export

The disk access resource restricts transfers. The running application uses the disk attached to its virtual machine.

![A virtual machine uses an attached disk for normal I/O. Import or export clients use a disk access resource and private endpoint.](../../diagrams/disk-access.drawio.svg)

Test transfer restrictions from an authorised client and a client outside the permitted network. Check disk attachment permissions separately.

[Edit this design example in draw.io](../../diagrams/disk-access.drawio). Updated 12 December 2026.

- There is no private endpoint for the VM-to-disk data path. Disk Private Link
  controls import and export only and does not affect a VM's access to attached
  disks [D-PL]. Do not draw a disk attachment as a private endpoint.
- Each disk and each snapshot has its own `NetworkAccessPolicy`. Setting it to
  `DenyAll` prevents export of that resource [D-RIE].
- **Recommended:** make `DenyAll` the default on every disk and snapshot. Change
  it only for an approved need:
  - Private import or export through a disk access resource.
  - An approved temporary upload or export, for example when leaving ADE.
  - The AKS vault tier exception below.
- Private import and export uses a disk access resource in the disk's region and
  subscription, with at most 100 concurrent disks or snapshots. A disk cannot be
  uploaded to with both a disk access resource and a disk encryption set [D-PL].
- A built-in policy, "Configure managed disks to disable public network access",
  exists [D-RIE]. This repository does not assign it.

**Exception: AKS disks that need vault tier backup.** The vault tier accepts a
disk only if all of these are true [D-AKSB]:

- it is 1 TB or smaller;
- public network access is enabled;
- Microsoft Entra data access authentication is disabled;
- it has no disk encryption set.

A backup instance supports up to 100 disks [D-AKSB]. A successful operational
backup does not prove every disk reached the vault. Larger disks can be skipped.
Compare the recovery point inventory with the persistent volumes in use.

Only the first successful backup in a 24-hour period qualifies for vault transfer.
Allow for up to 24 hours of data loss in the primary region and 36 hours in the
paired region. The latter needs geo-redundant vault storage and Cross Region
Restore. The AKS support matrix excludes Terraform deployment of vault tier
backup [D-AKSB]. Check this before selecting an implementation path.

**Design assumption:** treat `DenyAll` as restricted network access. Verify
eligibility on a representative disk before committing to the vault tier.

**Recommended** for each such disk:

- record a [GR-001](../../standards/all-resources/GR-001-network-isolation.md)
  exception with reason, approver, compensating controls and expiry;
- restrict the `beginGetAccess` actions and alert on their use.

To keep `DenyAll`, use the operational tier only. Its snapshots are not protected
by soft delete and can be permanently deleted [D-AKSB].

### Identity and access

- Withhold `Microsoft.Compute/disks/beginGetAccess/action`,
  `Microsoft.Compute/snapshots/beginGetAccess/action` and the matching
  `endGetAccess` actions from anyone who must not export data [D-RIE].
- **Recommended:** also limit who can write disks, snapshots, restore points and
  VMs. These rights allow copies or attachment to another VM. Disks can be
  created from disk restore points, with a SAS to the data [D-BDR]. The exact
  operation names were not verified.
- Microsoft Entra data access authentication needs the "Data Operator for managed
  disks" role or a custom role [D-AAD]. Check its
  [protection limitation](#data-loss-and-deployment-risks) first.
- **Microsoft recommends** against shared access signature (SAS) tokens. If
  used, set expiry to 60 days or less [D-WAF].
- **Microsoft recommends** a Resource Manager lock on the disk [D-WAF].
- Locks apply to management-plane operations only, so they do not protect data
  written inside a disk [D-LOCK].
- For Azure VM Backup, a delete lock on the restore point resource group
  can prevent cleanup and cause backup failures [D-LOCK]. Apply the lock to
  the intended disk and test backup expiry as well as creation.

### Backup and recovery

Choose by the consistency needed [D-BDR]. **Crash-consistent** means the data as
it would be after a power loss. **File system-consistent** means the files are
consistent but the application may need repair. **Application-consistent** means
the application also saved its pending work first. To **quiesce** an application
is to pause its writes for that.

| Method | Consistency | Notes |
| --- | --- | --- |
| Snapshot of a running VM | Might contain partial operations. Disks may be captured at different times | Not enough for multi-disk applications |
| VM restore points | Windows: application-consistent. Linux: file system-consistent [D-BDR] | Covers all managed disks on the VM. Quiesce Linux applications where needed |
| Azure Disk Backup | Crash-consistent | Limits below |
| Azure VM Backup | Windows: application-consistent if all Volume Shadow Copy Service (VSS) writers succeed. Linux: file system-consistent unless your pre and post scripts are configured and succeed [D-VMB] | Includes data disks. Use to restore a whole VM, a file or folder, or to a secondary region. Can fall back to crash-consistent [D-VMB] |

Azure Disk Backup limits [D-BKM]:

- operational tier only: backups are not copied to the vault;
- ADE disks cannot be protected;
- no restore to the original location and no multi-disk point in time;
- retention up to 1 year or 450 disk snapshots, whichever comes first, and the
  policy limits total backups to 420;
- the vault and disk must be in the same region. The snapshot resource group
  must share the disk's subscription. You cannot change that group on an
  existing backup instance. Restore creates a disk in the snapshot region
  even if you use another subscription [D-BKM]. This cannot recover a
  region on its own.
- for Premium SSD v2 and Ultra Disk, the only schedules are every 12 hours or
  daily;
- restoring a disk that uses a customer-managed key needs the key active and
  accessible;
- no cross-subscription restore for disks using customer-managed keys through a
  disk encryption set;
- to stop protection while retaining recovery points, choose the retain-data
  option. **Deleting a backup instance deletes all its backup data** [D-BKM].

For AKS persistent disks, use Azure Backup for AKS [D-BKM]. Its vault tier has
[eligibility limits](#network-and-import-or-export) that export denial or a disk
encryption set can break.

The first incremental snapshot is a full copy. Later snapshots keep changes
[D-SNAP]. Instant
access is an option for Ultra Disk and Premium SSD v2 snapshots that makes them
usable before the background copy finishes. Incremental snapshots:

- use ZRS automatically where available, otherwise LRS [D-SNAP];
- are limited to 500 per disk and 7 per disk per 5 minutes [D-SNAP];
- can be copied to another region [D-BDR];
- cannot be moved to another subscription or resource group [D-SNAP];
- for Ultra Disk and Premium SSD v2, cannot be used until the background copy
  finishes unless instant access is enabled [D-SNAP];
- for those two types, allow at most 3 pending copies and fail if the disk is
  resized during a copy [D-SNAP].

Instant access lasts 60 to 300 minutes. Until the copy ends, those snapshots do
not protect against disk failure [D-IA]. If instant access expires first, wait
for the copy to finish. An instant access snapshot can create only Ultra Disk
or Premium SSD v2 disks no larger than the snapshot [D-IA].

Disks created from snapshots might perform worse for a time while data hydrates,
which means it is still being copied in [D-SNAP]. Include this, and the
[non-zonal Premium SSD v2 attach block](#disk-types-and-limits), in recovery time
estimates.

### Performance, resize and conversion

- Benchmark disk and VM limits together. Either can cap throughput [D-MET].
- Back up data before expanding a disk [D-EXP].
- Online expansion is supported only for data disks [D-EXP].
- For a Standard HDD, Standard SSD or Premium SSD disk of 4 TiB or less,
  deallocate the VM and detach the disk before expanding beyond 4 TiB. One
  already larger than 4 TiB can be expanded without deallocating [D-EXP].
- Online expansion of Ultra Disk and Premium SSD v2 is documented for VMs using
  NVMe controllers [D-EXP]. Wait for any background copy to finish before
  expanding either type. Confirm the guest sees the new size, then extend
  the partition and file system as needed.
- Ultra Disk and Premium SSD v2 allow four performance changes in 24 hours.
  Creating a Premium SSD v2 disk counts as one [D-TYP].
- Premium SSD offers on-demand bursting from P30. Smaller sizes list a 30-minute
  burst [D-TYP].
- Changing disk type needs a restart and is limited to twice a day [D-CONV].
- Converting to Premium SSD v2 does not work for OS disks. Disable caching,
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

Performance:

- Alert on "Data Disk IOPS Consumed Percentage". At 100% the application is I/O
  capped. Also watch VM caps such as "VM Uncached IOPS Consumed Percentage"
  [D-MET].
- Latency metrics are in preview and do not cover disks on VMs using the NVMe
  disk controller [D-MET].
- **Microsoft recommends** analysing metrics and creating alerts [D-WAF]. No
  Microsoft thresholds were found. Set them from the workload.

Security, change and recovery, all **Recommended**:

- [key alerts](#key-loss-alerts-and-recovery);
- export access grants (`beginGetAccess`);
- disk or snapshot deletion, lock removal and backup instance deletion;
- failed backup jobs and unhealthy replication.

Operation names other than `beginGetAccess`, and the alert configuration, were
not verified (MD-OPEN-007).

### Lifecycle and deletion

The deletion page conflicts with itself [D-DEL]:

- it says the portal sets a new OS disk to delete with the VM by default, while
  an existing OS disk defaults to detach;
- it says disks of Flexible scale sets default to `Delete`;
- it also says VMs created with the CLI default to detaching the OS disk;
- its FAQ says disk data is not automatically deleted.

**Recommended:** set `deleteOption` explicitly on every OS and data disk and
check it in review (MD-D6).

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
- An extra charge per VM mount for shared Premium SSD. None for shared Ultra
  Disk or Premium SSD v2 [D-SH].
- Snapshots, billed on used size [D-SNAP]. Instant access adds storage and
  restore fees [D-IA].
- One-year reservations exist for Premium SSD P30 to P80 [D-TYP].
- Not priced or checked here: ZRS against LRS, Azure Backup, Site Recovery,
  cross-region snapshot copy and data transfer, private endpoints and key
  operations.

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| Delete with VM | Same page gives differing defaults [D-DEL] | Set `deleteOption` explicitly |
| Instant access snapshots | [D-NEW] calls it public preview. [D-IA] shows no preview label | General availability unverified |
| Backup of shared disks | [D-SH] names Premium SSD and Standard SSD. [D-BKM] names only shared Premium SSD | Confirm Standard SSD support before use |
| Not checked | Site Recovery support matrix, encryption at host support by VM size and region, SLA terms, policy definition IDs, Terraform provider coverage | Verify before use |

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Managed disks | Block storage, S-REQ-001, 004 | VM attachment, management plane | Platform and compute. Candidate component described below |
| Disk encryption set and key | Customer-managed encryption, S-REQ-002 | Key Vault or Managed HSM | Security. Unverified |
| Disk access | Private import and export, S-REQ-002 | Private endpoint and DNS | Network. Unverified |
| Restore points, snapshots, backup | Recovery, S-REQ-003 | Azure Backup, Site Recovery | Recovery owner. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, provider registration, state | Enterprise supplies scope. Platform sets standards | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates virtual networks and peerings. It does not deploy managed disks. |
| Identity | Disk, snapshot and export roles | Identity team assigns. Platform reviews | Untested |
| Networking | Private endpoint and DNS for import and export only | Network owner supplies | Untested |
| Governance | Export policy, tags, locks, exceptions | Governance and security decide | No assignment |
| Monitoring | Metrics, alerts, incident routing | Operations supplies. Consumer supplies contacts | No alerts mapped |

## Security and threat model

Assets are disk data, snapshots, restore points, export tokens and keys. Trust
boundaries are operator to management plane, VM to disk, and disk to export,
backup and key services. Guest permissions are the consumer's. No formal threat
model or risk acceptance exists.

| Threat or risk ID | Requirement and guardrail | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| MD-T1: unauthorised export, snapshot or attachment | S-REQ-002, GR-001, GR-002 | Deny export on disks and snapshots, restrict access and write actions, alert. Compute and security | Denied export, snapshot and attach tests missing | Privileged roles remain. TBD |
| MD-T2: inconsistent restore or unavailable key | S-REQ-003, GR-002 | Application-consistent protection, key protection and alerts. Data, recovery and security | Full restore and key recovery tests missing | Key loss stops VMs. TBD |
| MD-T3: disk or backup data deleted | S-REQ-003, 005 | Explicit `deleteOption`, locks, restricted backup instance deletion, alerts. Platform | Delete test missing | Privileged error remains. TBD |
| MD-T4: ADE disks fail to unlock after retirement | S-REQ-003, 005 | Inventory and rebuild before 15 September 2028. Compute and security | Inventory missing | Open until migrated |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Candidate pattern](../../patterns/data/disks-managed.md), guidance | Scoped empty Premium ZRS data-disk profile | S-REQ-001–006 | Candidate module, example and mock tests exist. VM attachment, policy controls and Azure proof remain open |
| [Private Key Vault](../../patterns/security/private-key-vault.md) | [Customer-managed keys](#customer-managed-keys) | S-REQ-002 | Disk encryption set integration not verified in the pattern |

## Well-Architected Framework and evidence

Microsoft publishes a Well-Architected service guide for Azure Disk Storage
[D-WAF]. This table is a platform-level reading of it and the product pages, not
a certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | S-REQ-003, MD-D3, D5 | Match redundancy to the failure. Rehearse a restore | ZRS limited to two types. Recovery time and data loss untested |
| Security | S-REQ-002, MD-D2 | Encryption at host, export denied, restricted roles | Keys add an outage dependency. Threat model pending |
| Cost Optimization | S-REQ-004, MD-D1, D4 | Size to demand. Find unattached disks and old snapshots | Standard SSD trades VM SLA for cost |
| Operational Excellence | S-REQ-005, MD-D6 | Explicit lifecycle settings, monitored retirements | Candidate component and runbook exist. Operations remain untested |
| Performance Efficiency | S-REQ-004, MD-D4 | Benchmark disk and VM limits together | No measurements |

**Microsoft recommends** enabling Microsoft Defender for Cloud [D-WAF]. Plan
choice belongs to the security platform.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Follow the [first deployment order](#first-deployment-order) | Supply I/O, size, classification and recovery needs | [Candidate runbook](../../runbooks/managed-disks-operations.md), untested |
| Operations | Watch caps, capacity, backup jobs, replication, keys and unattached disks | Application consistency and restore validation | Thresholds TBD |
| Change and transition | Plan resize, conversion and ADE migration with rollback points | Test application and accept downtime | Some conversions cannot be reversed directly |
| Exceptions and deprecation | Track retirements and export exceptions | Risk owner accepts | None approved |
| Offboarding | Remove access, locks, disks, snapshots and backup instances only with authority | Data owner authorises retention and disposal | [Candidate runbook](../../runbooks/managed-disks-operations.md), untested |

## Deployment and guardrails

The candidate [pattern](../../patterns/data/disks-managed.md), [module](../../../infra/terraform/modules/data/managed-disks/README.md), [example](../../../infra/terraform/examples/managed-disks/README.md) and [runbook](../../runbooks/managed-disks-operations.md) exist. Their scope is described below. Azure Verified Module and provider coverage were not checked.

### First deployment order

**Recommended** order. Owners are proposed roles, not appointments. The [candidate runbook](../../runbooks/managed-disks-operations.md) exists and is untested.

| Step | Owner | It worked when |
| --- | --- | --- |
| 1. Agree disk type, size, zone, classification and recovery needs | Consumer and platform | The inputs are recorded |
| 2. Check region, zone, VM size and quota support | Platform | All chosen options are supported |
| 3. Register `Microsoft.Compute/EncryptionAtHost` | Subscription owner | The feature shows as registered |
| 4. Check any reused VM or disk for [ADE history](#leaving-azure-disk-encryption) | Compute | No current or past ADE use is known |
| 5. Only for customer-managed keys: create the vault, key and disk encryption set, then grant [access](#customer-managed-keys) | Security | The set reports no missing key permission |
| 6. Create the VM and disks with encryption at host, `DenyAll`, `deleteOption` and tags | Compute | `securityProfile.encryptionAtHost` is true and the settings read back as chosen |
| 7. Lock disks that hold data | Platform | The lock is listed on the disk |
| 8. Configure protection and alerts | Recovery and operations | The first backup job succeeds and a test alert arrives |
| 9. Test a restore | Recovery and consumer | The application accepts the restored data |

### Guardrail coverage

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| S-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None in this repository. Built-in policy noted above | Export denial. Network and policy owners |
| S-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None | Encryption at host and key controls. Security and policy owners |
| S-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for disks or snapshots | Tags, including snapshots created by tools. Governance owner |

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Conditional on keys, secrets, certificates and protected state. Security owners verify custody, rotation and recovery for each dependency. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to disk, volume and recovery copies. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Conditional on client or appliance images. Compute owners verify image provenance, support, patching and vulnerability findings. This profile does not create a guest image. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to disk, volume and recovery copies. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Current candidate delivery scope

The current [pattern](../../patterns/data/disks-managed.md), [module](../../../infra/terraform/modules/data/managed-disks/README.md), [example](../../../infra/terraform/examples/managed-disks/README.md) and [runbook](../../runbooks/managed-disks-operations.md) are scoped candidates. They create an empty Premium ZRS data disk with export denied. VM attachment, host encryption and recovery remain external.

The named `MDISK_STD_001_deny_disk_export` assertion checks planned configuration. It does not establish effective access or recovery in Azure.

Follow the pattern requirement dispositions and numbered runbook checks. Keep unperformed client, denial, telemetry, performance and recovery checks open.

| Profile | Implementation boundary |
| --- | --- |
| Base | The linked module creates only its stated service resources. |
| Optional | Follow the example for any optional profile. Reassess its dependencies and plan separately. |
| Environment | Operators verify the full consumer path and recovery outcome. No new Azure evidence is claimed. |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Review readiness | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Disk standards, key model, threat model and responsibilities | Architecture, security and operations. Open |
| Deployable | Component, controls, tests and runbooks at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised restore, export denial and alert tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm disk standards, recovery targets, retention and owners.
- [ ] Check disk type, zone and encryption at host support for region and VM size.
- [ ] Test denied export, snapshot and attach, and role assignments.
- [ ] Restore a multi-disk application and a key.
- [ ] Test the key, deletion and backup failure alerts.
- [ ] If a second region is used, test failover and failback.
- [ ] Check `deleteOption` and locks on a test VM.
- [x] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| MD-OPEN-001 | MD-D1–D5 | Attachment, encryption and recovery split not agreed | Compute, data and security owners | Open |
| MD-OPEN-002 | S-REQ-006 | Provider, module, root and control coverage unverified | Engineering owner | Open |
| MD-OPEN-003 | MD-D2, MD-T4 | ADE, Standard HDD OS disk and unmanaged disk inventory | Compute and security owners | Open |
| MD-OPEN-004 | MD-D3 | No recovery objectives or restore evidence | Recovery and consumer owners | Open |
| MD-OPEN-005 | MD-T1–T4 | Threat model pending or risk acceptance | Security owner | Open |
| MD-OPEN-006 | MD-D3 | Regional recovery order, key needs for copied snapshots and failback not designed or tested | Recovery and security owners | Open |
| MD-OPEN-007 | MD-T1–T3 | Alert operation names and configuration not verified | Operations and security owners | Open |

## Related artefacts and sources

- Reference architectures:
  [virtual machines](../compute/azure-virtual-machine-platform.md),
  [Azure Backup](../management/azure-backup-platform.md),
  [Site Recovery](../management/azure-site-recovery-platform.md),
  [Elastic SAN](azure-elastic-san-platform.md).
- Pattern: [Managed Disks](../../patterns/data/disks-managed.md).
- Standard: [Managed Disks](../../standards/managed-disks.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001 to GR-012 above and in the [coverage register](../../standards/all-resources/coverage.yaml).
- Repository service guide and ADR: none for managed disks.

Microsoft Learn sources, read 2026-12-08 and not checked by script:

- D-OV: [Managed disks overview](https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview)
- D-TYP: [Disk types](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-types)
- D-RED: [Disk redundancy](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-redundancy)
- D-ENCO: [Disk encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)
- D-SSE: [Server-side encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption)
- D-EAH: [Enable encryption at host](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal)
- D-CMK: [Enable customer-managed keys](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-customer-managed-keys-portal)
- D-MIG: [Migrate from Azure Disk Encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate)
- D-PL: [Private links for disk import and export](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-private-links-for-import-export-portal)
- D-RIE: [Restrict import and export](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview)
- D-AAD: [Secure disk upload and download](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-secure-upload-download)
- D-SNAP: [Incremental snapshots](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-incremental-snapshots)
- D-IA: [Instant access snapshots](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-instant-access-snapshots)
- D-BDR: [Backup and disaster recovery for disks](https://learn.microsoft.com/en-us/azure/virtual-machines/backup-and-disaster-recovery-for-azure-iaas-disks)
- D-BKM: [Disk Backup support matrix](https://learn.microsoft.com/en-us/azure/backup/disk-backup-support-matrix)
- D-EXP: [Expand disks](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/expand-disks)
- D-CONV: [Convert disk types](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-convert-types)
- D-V2: [Deploy Premium SSD v2](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-deploy-premium-v2)
- D-SH: [Shared disks](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-shared)
- D-PP: [Performance plus](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-performance)
- D-MET: [Disk metrics](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-metrics)
- D-DEL: [Delete a VM and attached resources](https://learn.microsoft.com/en-us/azure/virtual-machines/delete)
- D-HDD: [Standard HDD OS disk retirement](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-hdd-os-retirement)
- D-UNM: [Unmanaged disks retirement](https://learn.microsoft.com/en-us/azure/virtual-machines/unmanaged-disks-deprecation)
- D-NEW: [What's new in disk storage](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-whats-new)
- D-WAF: [Well-Architected guide for Azure Disk Storage](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-disk-storage)
- D-LOCK: [Lock resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
- D-AKSB: [AKS Backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix)
- D-ASRK: [Site Recovery with customer-managed keys](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-enable-replication-cmk-disks)
- D-REPR: [Site Recovery reprotect](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-reprotect)
- D-VMB: [Azure VM backup overview](https://learn.microsoft.com/en-us/azure/backup/backup-azure-vms-introduction)
- D-KVNET: [Key Vault trusted services](https://learn.microsoft.com/en-us/azure/key-vault/general/overview-vnet-service-endpoints)
- D-ROLE: [Disk encryption set key role (Azure Red Hat OpenShift guide)](https://learn.microsoft.com/en-us/azure/openshift/howto-byok)
- D-HSMR: [Encryption at host with CLI, Managed HSM role](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/disks-enable-host-based-encryption-cli)
- D-KVEV: [Key Vault events](https://learn.microsoft.com/en-us/azure/event-grid/event-schema-key-vault)
- D-KVLOG: [Key Vault logging](https://learn.microsoft.com/en-us/azure/key-vault/general/howto-logging)
- D-ADES: [Azure Disk Encryption sample scripts](https://learn.microsoft.com/en-us/azure/virtual-machines/windows/disk-encryption-sample-scripts)
