---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Elastic SAN platform reference architecture

This is a draft design for sharing one pool of Azure block storage (a storage
area network, or SAN) across many workloads over iSCSI, a block storage protocol
that runs over the network. Nothing here has been deployed or tested.

- **Is it for you?** Check [applicability](#applicability). It is not for you if
  you must encrypt data in transit and cannot get an exception.
- **What to decide:** the [key decisions](#variants-and-key-decisions) ES-D1 to
  ES-D8.
- **What to do next:** read the [risks](#data-loss-and-deployment-risks), get the
  encryption exception decided, then follow the [build order](#build-order).

## Terraform coverage

The [module](../../../infra/terraform/modules/data/elastic-san/README.md) and [example](../../../infra/terraform/examples/elastic-san/README.md) include an optional `managed_san` input. Use an existing SAN or create a zone-redundant SAN with public access disabled and named volumes. Verify the private endpoint and DNS before connecting clients. The owner must resolve the GR-002 transport exception before use.

The profile covers one configuration. The service owner still needs to verify the deployed controls and recovery steps.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.3; replaces 0.2 |
| Domain | Data (block storage); compute, containers, networking, security and management dependencies |
| Owner | Storage platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-12. Checked backup placement, restore limits, networking and the landing zone root. No live service test or formal approval. |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [E-INTRO] are listed under
[sources](#related-artefacts-and-sources).

This design covers Elastic SAN (Classic) only. Elastic SAN Next Generation is in
**preview**, has different limits and behaviour, and is not covered [E-NEXT].
The deployment guide [E-NEXTC] could not be rechecked. Do not assume an
in-place rollback to Classic. Verify the migration and recovery route first.

## Data loss and deployment risks

Read these before designing or changing anything.

- **Snapshots are deleted with their volume.** They are not durable backups
  [E-SNAP].
- **There is no soft delete** [E-INTRO].
- **Deleting a SAN or volume group deletes its child resources.** A volume force
  delete proceeds even with active iSCSI connections [E-DEL].
- **Deleting a backup instance stops the backup and deletes all its backup
  data** [E-BKM].
- **It is a single-region service** with no built-in cross-region replication or
  failover [E-REL].
- **Redundancy cannot be changed after creation.** A locally redundant (LRS) SAN
  cannot be converted to zone-redundant (ZRS) in place [E-REL].
- **Data in transit is not encrypted** [E-INTRO]. This is a
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) gap that
  needs an approved exception or a different service.
- **iSCSI has no authentication.** The iSCSI password protocol (CHAP) and
  initiator registration are not supported [E-PLAN]. **Inference:** data-path
  access control is network only.
- **Enforcing the CRC integrity check breaks Red Hat family clients.** Fedora and
  its downstream distributions do not support data digests, so connections fail
  [E-NET].
- **A storage service endpoint policy on a client subnet blocks all iSCSI
  connections** [E-NET].
- **A shared volume needs a cluster manager** [E-SHV]. **Inference:** without
  one, concurrent writes risk corruption.
- **A disabled customer-managed key makes data inaccessible** until the key is
  enabled again [E-CMK].
- **Omitting the base size can create a 20 TiB SAN** with Azure CLI extension
  1.3.0 or later, or Az.ElasticSan 1.5.0 or later [E-CREATE]. Always set it. The
  base size is the capacity that also buys performance [E-PLAN].

## Problem

Teams with many block storage workloads may want to buy capacity and performance
once and share it. Without a shared design:

- any host on an allowed network can reach volumes;
- snapshots are mistaken for backups;
- the wrong redundancy is fixed at creation;
- one busy host takes performance from others.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Pooled block storage as a storage guide exception candidate | [Storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md); S-REQ-001 | Recommended for review only; not a default |
| Documented, controlled network paths | [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Repository guardrail |
| Encryption in transit and authenticated access | [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Repository guardrail; gap |
| Cost attribution | [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrail |

## Benefits

Expected, not measured:

- capacity and performance are provisioned once and shared across volumes;
- each VM's disk limits do not cap volume access. VM network bandwidth applies
  instead, along with volume and SAN limits [E-BP], [E-LIM];
- storage operators manage one resource hierarchy.

## Scope

### Applicability

Elastic SAN provides consolidated block storage over iSCSI to VMs, Azure VMware
Solution and Azure Kubernetes Service (AKS). Microsoft says it can be more cost
effective for a large number of I/O-intensive workloads and top-tier databases
[E-INTRO].

It does not fit where:

- encryption in transit is mandatory and no exception will be granted
  (**Inference** from [E-INTRO]);
- the data path needs per-host authentication [E-PLAN];
- a managed file share over SMB or NFS is needed [E-SHV];
- built-in cross-region replication is needed [E-REL].

You supply the region, targets, retention, exception authority and owners.

### Inclusions

- SAN, volume groups and volumes
- redundancy and client connectivity
- network and management access, and encryption
- snapshots and backup
- capacity, performance, monitoring and lifecycle

There is no "pool" resource. The hierarchy is SAN, volume group and volume.

### Exclusions

- VM and cluster design
- host file systems, cluster managers and application consistency
- Azure VMware Solution integration (not checked)
- backup vault design

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| GR-002 exception decision | ES-D2, ES-OPEN-001 | Security role, TBD |
| Policy controls and remaining Terraform profiles (candidate volume-group module exists) | ES-OPEN-002 | Engineering role, TBD |
| Host connection standard and tested runbooks (candidate operations runbook exists) | ES-D4, ES-OPEN-003 | Compute and operations roles, TBD |
| Threat model | ES-T1–T4, ES-OPEN-004 | Security role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | VM and AKS teams consume volumes over iSCSI. One volume group per trust boundary. Supported operating systems TBD. | Platform and consumers; unagreed |
| Variants and prerequisites | Consumer supplies hosts, iSCSI initiator and multipath support, size, I/O, zone, classification and recovery needs. | Consumer owners; unverified |
| Service expectations | Availability, support, recovery objectives and retention TBD. No commitment. | Platform owner; unverified |
| Ownership and boundaries | Platform manages SAN, volume groups, volumes and network rules. Consumers manage hosts, file systems and application consistency. Network, security and recovery teams provide dependencies. | Split unverified |

## Requirements and traceability

The requirement IDs come from the
[shared baseline](selection-platform-common.md). The table adds Elastic SAN
criteria. No separate requirement register exists for Elastic SAN.

| Requirement ID | Elastic SAN need | Target or acceptance criteria | Decisions | Validation and evidence |
| --- | --- | --- | --- | --- |
| S-REQ-001 | Supported hosts, variants and interface | Host support matrix agreed | ES-D1, D5, D8 | Connection test missing |
| S-REQ-002 | Network-only access control, encryption and management roles | Denied access tested; GR-002 exception recorded | ES-D2, D6, D8 | Tests and exception missing |
| S-REQ-003 | Protection against deletion, zone and region loss | Recovery objectives TBD; restore tested | ES-D3, D5, D7 | Restore evidence missing |
| S-REQ-004 | Shared capacity, performance and cost | Demand profile and allocation TBD | ES-D4 | Benchmark missing |
| S-REQ-005 | Safe change and removal | Delete order and runbooks agreed | ES-D4, D5 | Candidate [operations runbook](../../runbooks/elastic-san-operations.md) exists (untested) |
| S-REQ-006 | Implementation and control traceability | Tested revision recorded | Candidate module and pattern | Deployment controls and live outcomes unverified |

| Source ID | Source | Verification status |
| --- | --- | --- |
| ES-SRC-001 | Elastic SAN overview, [E-INTRO] | Read 2026-12-08; no quote record |

The [Elastic SAN standard](../../standards/elastic-san.md) covers the storage service. The [private-volume-group pattern](../../patterns/data/elasticsan-standard.md) covers the current candidate. No adopted Elastic SAN ADR or complete platform model is claimed.
This document records the ES decisions and threats.

## Diagrams

These design examples show proposed paths. Solid arrows show the main
relationships. Dashed arrows show optional choices. The adopting team
assigns ownership. Version 0.3, 12 December 2026. See the
[decisions](#variants-and-key-decisions) and the
[ADR catalogue](../../standards/decisions/README.md).

### Context and logical view

The volume group controls network access. Export a snapshot before deleting its source volume.
[Source](../../diagrams/elastic-san-platform-logical.mmd).

```mermaid
flowchart TB
  client["Host with iSCSI initiator"]
  admin["SAN operator"]
  subgraph san["Elastic SAN Classic"]
    group["Volume group"]
    vol["Volume"]
    snap["Volume snapshot"]
    group -->|"Applies network rules"| vol
    vol -->|"Capture state"| snap
  end
  admin -->|"Configure access"| group
  client -->|"Unencrypted iSCSI over TCP 3260"| vol
  snap -->|"Export outside SAN"| exported["Managed disk snapshot"]
  exported -->|"Restore as"| target["New volume"]
```

Clients reach volumes over unencrypted iSCSI. The volume
group's network rules are the data-path boundary. Operators change the SAN and
its rules through the management plane. Durable copies live outside the SAN.

### Deployment view

This private access design separates the iSCSI path from backup and optional cross-region recovery.
[Source](../../diagrams/elastic-san-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph primary["Primary region and subscription"]
    subgraph network["Virtual network"]
      host["Authorised host"] -->|"iSCSI"| pe["Private endpoint"]
    end
    pe -->|"Private Link"| group["Elastic SAN volume group"]
    group -->|"Volume snapshot export"| snap["Managed disk snapshot"]
    vault["Backup vault"] -->|"Schedule export"| group
  end
  subgraph secondary["Optional recovery region"]
    copy["Snapshot copy"] -->|"Restore to new volume"| dest["Recovery SAN"]
  end
  snap -.->|"Copy after export completes"| copy
```

Clients connect through private endpoints. Backup exports
volumes to managed disk snapshots in the same subscription and region. Copying
those snapshots to another region is a separate step.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| ES-D1 | S-REQ-001 | Use Elastic SAN only after review against [managed disks](azure-managed-disks-platform.md). Pooling can save cost at scale but adds network and host integration. | Recommended; [E-INTRO] | TBD |
| ES-D2 | S-REQ-002 | Use private endpoints, disable public network access, separate trust boundaries into volume groups and restrict sources with network security groups. Requires an approved GR-002 exception for transport. | Recommended; [E-NET], [E-PE] | TBD |
| ES-D3 | S-REQ-003 | Protect volumes outside the SAN with Azure Backup for Elastic SAN or exported snapshots, with host-consistent capture. Keep volumes at 16 TB or less, the backup limit, unless a larger volume has a named alternative protection method. Adds snapshot cost and restores to new volumes only. | Recommended; [E-SNAP], [E-BKO] | TBD |
| ES-D4 | S-REQ-004, 005 | Size base capacity from measured IOPS and throughput, use multipath and plan for shared contention. Over-provisioned base capacity costs more. | Recommended; [E-PLAN], [E-BP] | TBD |
| ES-D5 | S-REQ-001, 003 | Use ZRS for production where the region offers it. Costs more than LRS and adds write latency. Scale limits are lower than LRS in higher-capacity regions only. | Recommended; [E-REL] recommends ZRS for production; [E-LIM] | TBD |
| ES-D6 | S-REQ-002 | Keep platform-managed keys unless a documented requirement calls for customer-managed keys. | Recommended; [E-CMK] | TBD |
| ES-D7 | S-REQ-003 | Decide whether regional recovery is required. If it is, name the copy owner, schedule, alert and recovery SAN approach in [regional recovery](#regional-recovery). | Recommended; [E-REL] | Recovery role, TBD |
| ES-D8 | S-REQ-001, 002 | Enforce CRC per volume group only where every client supports it and the region offers it. See [CRC protection](#crc-protection). | Recommended; [E-NET], [E-CREATE] | TBD |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason |
| --- | --- | --- | --- |
| [Managed disks](azure-managed-disks-platform.md) | S-REQ-001; ES-D1 | Per-VM storage | No iSCSI design; capacity and performance bought per disk |
| LRS SAN | S-REQ-003; ES-D5 | Non-production, or regions or limits that need it | No protection against a zone failure [E-REL] |
| Service endpoints | S-REQ-002; ES-D2 | Private endpoints cannot be used | Needs public network access enabled [E-NET]; exception under GR-001 |
| AKS with a manual iSCSI CSI (storage interface) driver | S-REQ-001 | Static volumes only | Open-source driver without Microsoft support, no dynamic provisioning, read-write-once only [E-AKS] |
| AKS with [Container Storage](azure-container-storage-platform.md) | S-REQ-001 | AKS persistent volumes | See that design |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Build order

**Recommended** order. A scoped module and runbook exist. No pipeline is supplied, and this order
is untested.

1. Security role: record the GR-002 decision. Stop here if it is refused.
2. Storage owner: confirm region, redundancy, [limits](#capacity-tiers-and-limits),
   host operating systems and CRC choice.
3. Storage owner: create a classic SAN with an explicit base size, ZRS or LRS,
   public network access disabled and GR-003 tags [E-CREATE].
4. Storage owner: create one volume group per trust boundary, with the CRC and
   [encryption](#encryption) choices [E-CREATE].
5. Network owner: create and approve the private endpoint, then set up DNS and
   the [network security group](#network) [E-PE].
6. Storage owner: create the volumes. Names are permanent [E-CREATE].
7. Recovery owner: configure backup and, if required, the regional copy.
8. Host owner: [connect the hosts](#host-connections).
9. Operations: add [monitoring](#monitoring), then run the
   [validation checklist](#validation-checklist).

### Capacity, tiers and limits

- SKUs are `Premium_LRS` and `Premium_ZRS` [E-CREATE].
- Capacity is either base or additional. Base capacity adds IOPS and throughput.
  Additional capacity adds neither [E-PLAN]. Each base TiB gives 5,000 IOPS and
  200 MB/s [E-LIM].
- Microsoft's example: 100 TiB that needs 250,000 IOPS and 4,000 MB/s can use
  50 TiB base and 50 TiB additional [E-PLAN].
- **Microsoft recommends** sizing base capacity from the combined peak IOPS and
  throughput of all workloads, with room for growth [E-BP].

| Item | Limit [E-LIM] |
| --- | --- |
| SAN size | Minimum 1 TiB, in 1 TiB steps |
| Volume size | 1 GiB to 64 TiB (backup supports 16 TB or less [E-BKM]) |
| Volume performance | 750 IOPS per GiB up to 80,000; 60 MB/s per GiB up to 1,280 |
| Volume groups per SAN | 200 |
| Volumes per volume group | 1,000 |
| SANs per subscription per region | 5; more by support ticket |

[E-LIM] lists which regions are higher-capacity and which are lower-capacity.
Find your region there before reading this table.

| SAN maximum | Base and additional TiB | IOPS | MB/s |
| --- | --- | --- | --- |
| LRS, higher-capacity regions | 400 and 600 | 2,000,000 | 80,000 |
| LRS, lower-capacity regions | 100 and 100 | 500,000 | 20,000 |
| ZRS | 100 and 200 | 500,000 | 20,000 |

In lower-capacity regions, ZRS matches the LRS IOPS and MB/s limits and allows
more additional capacity [E-LIM].

Region support differs. For example, India South is LRS only, and regions
without zones need CLI or PowerShell [E-CREATE]. Read the list for the target
region.

### Redundancy, zones and regions

- Redundancy applies to the whole SAN [E-PLAN] and is fixed at creation [E-REL].
- A ZRS write succeeds only after all three zones have it [E-PLAN]. ZRS adds
  write latency [E-REL].
- In a ZRS zone failure, private endpoints fail over automatically. With service
  endpoints, the iSCSI initiator might need a restart. In-flight I/O can be
  terminated and must be retried [E-REL].
- LRS is unprotected against zone failure [E-REL].
- On connection loss, iSCSI retries for 90 seconds before terminating. The VM
  does not restart. Sessions also drop and reconnect during maintenance
  [E-NET].
- **Microsoft recommends** placing VMs and the SAN in the same zone [E-BP].

### Network

Access and endpoints:

- Each volume group needs private endpoints or service endpoints [E-PLAN].
  Public access to a volume group is denied by default [E-NET].
- **Microsoft recommends** private endpoints, and disabling public network
  access if only they are used [E-NET].
- Peered and on-premises networks (VPN or ExpressRoute) can have access,
  depending on configuration [E-NET].
- A private endpoint uses up to 20 subnet IP addresses per volume group. Size
  the subnet for this [E-NET].
- If the SAN and private endpoint are in different subscriptions, register
  `Microsoft.ElasticSan` in the endpoint's subscription [E-PE].
- For new service endpoint deployments, use `Microsoft.Storage.Global`. A volume
  group allows 200 virtual network rules [E-NET].
- Subnets and private endpoints in other tenants are allowed [E-NET], [E-PE].
  **Recommended:** require review for any cross-tenant connection.

Restricting sources:

- A private endpoint grants implicit access to all traffic from its subnet
  [E-NET].
- Subnet network policies are disabled by default. Enable them to apply network
  security groups or user-defined routes to the endpoint [E-PE].
- An allow rule alone restricts nothing inside the virtual network. A default
  network security group rule allows inbound virtual network traffic [E-NSG].
- **Recommended:** do not share the endpoint subnet with untrusted hosts. Allow
  TCP 3260 [E-BP] from named client sources, then add a rule below it in priority
  that denies all other inbound traffic. Check the effect on anything else in
  that subnet.

Name resolution:

- Each volume has an iSCSI qualified name (IQN) and a target portal host name.
  `az elastic-san volume show` returns the volume's details [E-WIN].
- The private DNS zone listed for an Elastic SAN `volumegroup` private endpoint
  is `privatelink.blob.core.windows.net`, with public forwarder
  `blob.storage.azure.net` [E-DNS].
- Blob storage uses the same zone name [E-DNS]. The network owner should reuse
  the existing zone and check the effect on other resources.
- From each client network, resolve the target portal host name. **Recommended**
  pass result: a private address in the endpoint subnet. Resolution is untested.

### Identity and access

These roles govern the management plane, not iSCSI.

- Built-in roles include Elastic SAN Owner, Elastic SAN Reader, Elastic SAN
  Volume Group Owner and Elastic SAN Network Admin. Owner and Volume Group Owner
  can change network security settings to unblock data path access [E-ROLE].
- Creating a private endpoint needs Elastic SAN Volume Group Owner. Approving it
  needs the `PrivateEndpointConnectionsApproval/action` permission, which Elastic
  SAN Network Admin includes [E-PE].
- The networking page says clients allowed by network rules must also be granted
  permissions to the volume group [E-NET]. It does not explain how. Do not treat
  this as data-path authorisation.

| Persona | **Recommended** role and scope (untested) |
| --- | --- |
| Storage operator | Elastic SAN Owner on the SAN |
| Volume group administrator | Elastic SAN Volume Group Owner on the volume group |
| Network approver | Elastic SAN Network Admin on the SAN |
| Consumer running a connection script | Elastic SAN Reader on the SAN (**Inference:** the script reads volume details) |

**Inference:** anyone who can change network rules can open the data path, so
restrict and alert on those changes.

### Encryption

- Encryption at rest is always on and cannot be disabled [E-PLAN].
- Encryption in transit is not supported [E-INTRO]. CRC-32C is error detection,
  not encryption [E-NET].

Customer-managed keys are set per volume group. If ES-D6 selects them:

- Give a managed identity the Key Vault Crypto Service Encryption User role on
  the key vault. It needs get, wrap key and unwrap key [E-CMKC].
- A new volume group needs a user-assigned identity. An existing one can use a
  user-assigned or system-assigned identity [E-CMKC].
- The key vault needs soft delete and purge protection [E-CSENC], [E-CMKC]. It
  must be in the same Microsoft Entra tenant [E-CMKC].
- If no key version is specified, Elastic SAN checks for a new one once daily, so
  wait 24 hours before disabling the old version [E-CMK].
- A specified key version never changes by itself. Update the volume group to
  the new version before disabling the old one [E-CMK].
- Key rotation is not currently logged in Elastic SAN's Azure Monitor logs
  [E-CMK].
- **Recommended:** name a key owner who also owns key recovery. Alert on key
  disable, key deletion and removal of the identity's role.
- The key vault network path for Elastic SAN is unverified (ES-OPEN-001).

### CRC protection

CRC protection is a volume group setting. When it is on, Elastic SAN rejects
connections that do not set CRC-32C for header or data digests [E-NET].
**Microsoft recommends** generally enabling it, except for Azure VMware Solution
and for Fedora or its downstream distributions [E-CREATE].

| Clients of the volume group | **Recommended** setting |
| --- | --- |
| Fedora, Red Hat Enterprise Linux, CentOS, Rocky Linux and similar | Off [E-NET] |
| Azure VMware Solution | Off [E-CREATE] |
| Other Linux and Windows | On, after a connection test proves header and data digests work |

- Put hosts that cannot use CRC in a separate volume group.
- Record each host operating system at onboarding.
- CRC protection is not currently available in North Europe and South Central US
  [E-CREATE].
- How to enable digests on Windows was not found in the sources checked.

### Host connections

Rules for every host:

- **Microsoft recommends** 32 sessions per volume with multipath I/O (MPIO) and
  Accelerated Networking [E-BP].
- The Windows initiator allows 256 sessions in total. Reduce sessions per volume
  beyond eight volumes [E-BP].
- A shared volume supports up to 128 sessions, so at 32 sessions per client only
  four clients can connect [E-SHV].
- In clusters, give every node sharing volumes a unique iSCSI initiator name
  [E-BP].
- Volume names are permanent because they form part of the IQN. Volume group
  names are permanent too [E-CREATE]. Agree naming before creation.
- **Microsoft recommends** delayed service start for SQL Server so iSCSI is up
  first [E-BP].

The connection scripts are Microsoft samples hosted on GitHub. Review them before
use.

Linux:

1. Install the iSCSI initiator and multipath packages for your distribution
   [E-LIN].
2. Set `/etc/multipath.conf` to the values under "MPIO, Linux" in [E-BP]. That
   page is newer than [E-LIN] and differs from it. Restart multipath [E-LIN].
3. Before connecting, set `iscsid.conf` as under "iSCSI, Linux" in [E-BP],
   including `node.session.reopen_max = 0`. Do not set the data digest on Red Hat
   family hosts [E-NET].
4. Run the script from "Attach volumes to the client" in [E-LIN].
5. Restart the VM, then set the 30-second timeout on each path device as [E-BP]
   describes.
6. Run `sudo multipath -ll`. It worked if each volume shows the number of
   sessions you asked for [E-LIN].

Windows:

1. Start the `MSiSCSI` service and set it to automatic. Install `Multipath-IO`
   [E-WIN].
2. Run the commands under "MPIO, Windows" and set the registry values under
   "iSCSI, Windows" in [E-BP], including `MaxConnectionRetries`.
3. Run the script under "Manually connect" in [E-WIN]. New VMs can instead use
   the Elastic SAN VM extension [E-WIN].
4. Set `BusyRetryCount` for each Elastic SAN disk [E-BP], then restart the VM.
5. Run `iscsicli SessionList` or `mpclaim -s -d`. It worked if each volume shows
   the number of sessions you asked for [E-WIN].

### Snapshots, backup and recovery

A native snapshot can help recover a volume while the source exists. Deleting the source also removes its native snapshots.

![A native snapshot depends on its source volume. A separate recovery copy must be verified before the source is removed.](../../diagrams/san-recovery.drawio.svg)

Before retiring the volume, restore an independent copy and check the application can read it.

[Edit this design example in draw.io](../../diagrams/san-recovery.drawio). Updated 12 December 2026.

Volume snapshots [E-SNAP]:

- up to 200 per volume, using SAN capacity;
- cannot revert a volume. They create a new volume;
- might be only crash-consistent, so freeze and flush on the host first;
- can be exported to managed disk snapshots. The first snapshot after a resize
  is not incremental and its export might fail.

Azure Backup creates a temporary volume snapshot, exports an independent
managed disk incremental snapshot and removes the temporary snapshot.
The exported snapshot is the recovery point [E-BKO]. Plan for up to 450
recovery points and include managed disk snapshot charges [E-SNAP].

**Check the actual redundancy of the export.** A ZRS SAN alone does not
guarantee a ZRS recovery point. Azure Backup defaults to ZRS for a new
backup instance in a supported region when no previous incremental export
exists for that volume snapshot. Existing instances keep LRS [E-BKO].

**Check delete locks before scheduling backup.** An inherited delete lock
can prevent snapshot cleanup [E-BKO], [E-LOCK]. Microsoft does not identify
the affected resource group on the overview page. Verify the SAN and
snapshot scopes in a test environment. Do not remove a shared lock to
work around a failed job. Agree the lock scope and test both backup
and expiry before accepting the design.

Backup limits [E-BKM]:

- The operational tier stores snapshots outside the vault. Vault immutability,
  soft delete, multi-user authorisation and vault customer-managed keys
  do not apply to these recovery points.
- Schedule daily or weekly backups for volumes of 16 TB or less. Each backup
  instance supports ten on-demand backups and ten restores per day.
- Keep the Backup vault and volume in the same subscription and region.
  The snapshot resource group must be in that subscription too.
- For backup, the vault identity needs Elastic SAN Snapshot Exporter and
  Disk Snapshot Contributor, the latter on the snapshot resource group.
  For restore it needs Reader on that group and Elastic SAN Volume Importer.
- Restore to a new volume in the same or a different subscription. Confirm
  that the receiving SAN and managed disk snapshot share a region [E-SNAP].
- Stop protection and retain the data if recovery points are still needed.
  Deleting a backup instance deletes its backup data.

#### Regional recovery

For regional recovery, export to managed disk snapshots and copy them to another
region [E-REL]. Recovery then creates volumes from managed disk snapshots, which
[E-PLAN] labels **preview** for migration while [E-REL] shows no preview label.
General availability is unverified.

**Recommended**, if ES-D7 requires it:

- Assign responsibility for copying and restoring snapshots. Verify the export
  with `CompletionPercentage` before copying it [E-SNAP].
- Set the schedule from the recovery point objective (RPO), which you supply.
- Alert when a copy is missing or incomplete. A copy is usable only when its
  completion is 100 percent [E-DCOPY].
- Copy only incremental snapshots, in the order they were created [E-DCOPY].
  Confirm that your exports are incremental.
- **Microsoft recommends** considering a SAN deployed in the recovery region
  before a disaster, to reduce recovery time and avoid capacity limits [E-REL].
  Without one, include building the SAN, volume groups, private endpoints and DNS
  in the recovery time objective (RTO), which you supply.

A successful import does not prove the workload can resume. Restored volumes
may be slower during rehydration [E-SNAP]. Reconnect test hosts, verify
application data and measure time to normal throughput. Compare the last
recovered transaction with the RPO. No rehearsal evidence is available.

### Scaling and performance

- When demand exceeds the SAN's performance, it is split evenly [E-PLAN].
- VM disk limits do not apply. VM network bandwidth is the limit [E-BP].
- Autoscale adds additional capacity only and cannot scale down. A SAN can be
  reduced manually, but a volume cannot be made smaller [E-EXP].
- **Recommended:** set an autoscale ceiling and name its owner.

### Monitoring

- Performance metrics exist only at SAN level. There are none for volume groups
  or volumes [E-MET]. Measure per-host performance on the host.
- Metrics include availability, transactions, latency, ingress, egress and
  capacity. IOPS and MB/s must be calculated. Logs are enabled through the
  "Transactions" diagnostic setting configuration [E-MET].
- Microsoft's example alert is average availability below 99.9, checked every 5
  minutes over 1 hour [E-MET]. It is an example, not an agreed objective.
- **Inference:** also alert on free capacity, because snapshots consume it.
- Microsoft does not automatically notify you of a zone failure. Configure
  Service Health alerts [E-REL].
- **Recommended:** add Activity Log alerts for network rule changes, private
  endpoint approvals and deletions, role assignment changes, and deletion of the
  SAN, volume groups or volumes.

### Cost drivers

- The SAN is charged for the capacity you provision, billed hourly [E-PRICE].
- Base TiB costs more than additional TiB [E-LIM]. ZRS costs more than LRS
  [E-REL].
- Autoscale raises provisioned additional capacity and does not lower it [E-EXP].
- Volume snapshots have no separate charge but use capacity [E-SNAP].
- Exported and backup snapshots incur managed disk snapshot charges [E-SNAP],
  [E-BKO]. Elastic SAN backup has no Azure Backup protected instance fee [E-BKO].
- A cross-region managed copy is charged for data transfer and source read
  transactions [E-DCOPY]. The copied snapshots also add storage cost
  (**Inference**).
- A recovery SAN is another provisioned SAN (**Inference**).
- Private endpoint charges were not checked.

### Migration and removal

- Migration options named by Microsoft are Cirrus Data and managed disk
  snapshots. The latter is labelled **preview** [E-PLAN].
- Before removal, confirm retention requirements and stop writes. Export any
  required snapshots and verify a restore from the independent copy. Confirm
  resource IDs and deletion approval. Disconnect clients before deleting
  volumes, the volume group and the SAN [E-DEL].

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| Data digest on Linux | [E-BP] sets CRC32C with no operating system caveat; [E-NET] says Red Hat family connections fail | Do not set it on that family |
| LRS placement | [E-REL] calls LRS nonzonal; [E-CREATE] places an LRS SAN in a chosen zone | Verify in the target region |
| Key management | [E-PLAN] mentions Microsoft-managed keys only; [E-CMK] documents customer-managed keys | Follow [E-CMK] |
| CHAP | The AKS sample enables discovery CHAP [E-AKS]; [E-PLAN] says CHAP is unsupported | Do not rely on CHAP |
| Volume group permissions | [E-NET] wording is unclear | Not treated as a control |
| Multipath settings | [E-LIN] and [E-BP] differ | Use [E-BP] |
| Volumes from managed disk snapshots | [E-PLAN] labels it preview for migration; [E-REL] does not | General availability unverified |
| Not checked | Azure VMware Solution, built-in Elastic SAN policies, SLA terms, Defender coverage, Terraform and module coverage | Verify before use |

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| SAN | Capacity and performance; S-REQ-001, 004 | Azure management plane | Storage owner; profile unverified |
| Volume group | Network and key boundary; S-REQ-002 | Private endpoint, Key Vault | Storage, network and security; unverified |
| Volume | Block device; S-REQ-001, 003 | iSCSI, host multipath | Storage and host owners; unverified |
| Backup and exported snapshots | Durable copies; S-REQ-003 | Azure Backup, managed disks | Recovery owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, SAN quota, state | Enterprise supplies scope. Platform manages the SAN | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates virtual networks and peerings. It does not deploy Elastic SAN. |
| Identity | Management roles above | Identity team assigns; platform reviews | Untested |
| Networking | Private endpoints, [DNS](#network), security groups, TCP 3260 | Network owner supplies; consumers connect hosts | Untested |
| Governance | Tags, delete protection, GR-002 exception | Governance and security decide | None recorded |
| Monitoring | Metrics, logs, Service Health, incident routing | Operations supplies; consumers monitor hosts | No alerts mapped |

## Security and threat model

Assets are volume data, snapshots, exported copies, keys and network rules.
Trust boundaries are operator to management plane, client network to volume
group, and SAN to backup and key services. Shared capacity is not isolation. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and guardrail | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| ES-T1: unauthorised host or exposed block data | S-REQ-002; GR-001, GR-002 | Private endpoints, source restrictions, volume group separation, GR-002 exception; network and security | Denied connection test missing | Any allowed source can connect; traffic unencrypted; TBD |
| ES-T2: lost or inconsistent volumes | S-REQ-003 | External backup, host-consistent capture, restore test; data and host owners | Restore test missing | Data since last backup; TBD |
| ES-T3: SAN or group deleted by mistake or misuse | S-REQ-003, 005 | Restricted delete rights, resource locks tested against [backup](#snapshots-backup-and-recovery) (behaviour with Elastic SAN unverified), separate state; platform | Denied delete test missing | Privileged error remains; TBD |
| ES-T4: data leaves through exported or copied snapshots | S-REQ-002, 003; GR-001, GR-002 | Controls below; recovery and security | Denied export test missing | Anyone with export or snapshot rights can take data outside the volume group's network boundary; TBD |

**Recommended** controls for ES-T4:

- Limit who holds Elastic SAN snapshot export and managed disk snapshot rights,
  and alert on their use and assignment.
- Withhold `Microsoft.Compute/snapshots/beginGetAccess/action` from roles that do
  not need to download snapshots [E-DISKX].
- Set the snapshot network access policy to `DenyAll`, or restrict transfer to
  Private Link [E-DISKX]. Test that backup, restore and regional copy still work.
- Alert on snapshot deletion. Check lock inheritance before relying on snapshot expiry [E-BKO].
- The encryption key choice for exported and copied snapshots is unverified.

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Candidate pattern](../../patterns/data/elasticsan-standard.md), guidance | Scoped private volume group and optional ZRS SAN profile | S-REQ-001–006 | Candidate module, example and mock tests exist. Host setup, policy controls and Azure proof remain open |

## Well-Architected Framework and evidence

The Microsoft
[service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
lists no Elastic SAN guide (checked 2026-12-08). This table uses [E-REL] and the
five pillars. It is not a certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | S-REQ-003; ES-D3, D5, D7 | Verify host reconnection and restore an exported snapshot | Single region. Recovery targets unverified |
| Security | S-REQ-002; ES-D2, D6, D8 | Network isolation, restricted management | No transport encryption or iSCSI authentication |
| Cost Optimization | S-REQ-004; ES-D1, D4 | Size base from performance; allocate shared cost | Allocation model unagreed |
| Operational Excellence | S-REQ-005; ES-D3, D4 | Delete order, naming, host standard | Operating checks unverified |
| Performance Efficiency | S-REQ-004; ES-D4 | Benchmark mixed hosts and contention | No per-volume metrics; no measurements |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Create volume group, network access, volumes and backup | Prove initiator, MPIO and operating system support | [Candidate runbook](../../runbooks/elastic-san-operations.md), untested |
| Operations | Watch SAN capacity, performance, availability and backup jobs | Watch host paths and latency | Thresholds TBD |
| Change and transition | Plan growth, key rotation and migration to a new SAN | Plan reconnection and rollback | Redundancy change needs a new SAN |
| Exceptions and deprecation | Review GR-002 and service endpoint exceptions | Risk owner accepts | None approved |
| Offboarding | Disconnect, then delete in order after retention approval | Data owner authorises and confirms export | [Candidate runbook](../../runbooks/elastic-san-operations.md), untested |

## Deployment and guardrails

The candidate [pattern](../../patterns/data/elasticsan-standard.md), [module](../../../infra/terraform/modules/data/elastic-san/README.md), [example](../../../infra/terraform/examples/elastic-san/README.md) and [runbook](../../runbooks/elastic-san-operations.md) exist. Their scope is described below. Provider and Azure Verified Module coverage were not checked.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| S-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None | Private endpoint and public access controls; network and policy owners |
| S-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None | Transport gap and exception; security and policy owners |
| S-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None | Tags on SAN and exported snapshots; child resource tag support unverified; governance owner |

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

The current [pattern](../../patterns/data/elasticsan-standard.md), [module](../../../infra/terraform/modules/data/elastic-san/README.md), [example](../../../infra/terraform/examples/elastic-san/README.md) and [runbook](../../runbooks/elastic-san-operations.md) are scoped candidates. They cover a private volume group on an existing SAN, or optionally a new ZRS SAN with public access disabled and named volumes. Host multipath, transport exceptions and recovery remain external.

The named `ESAN_STD_002_bind_private_path` assertion checks planned configuration. It does not establish effective access or recovery in Azure.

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
| Review readiness | Selection rationale, requirements and open items | Architecture owner; open |
| Architecture approval | GR-002 exception, threat model, network and recovery design | Architecture, security and operations; open |
| Deployable | Component, controls, tests and runbooks at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised access, failover, restore and load tests | Environment owners; no deployment performed |

## Validation checklist

Each item states the expected result. None has been run.

- [ ] GR-002 decision recorded before any data is stored.
- [ ] Region, redundancy, limits and host support confirmed against [E-LIM] and
      [E-CREATE].
- [ ] The target portal host name resolves to a private address from each client
      network.
- [ ] An allowed host shows the expected number of sessions per volume.
- [ ] An unlisted host in the same network, and one in a peered network, are both
      refused on TCP 3260.
- [ ] A deleted test volume is restored from backup to a new volume. It mounts
      and the data matches.
- [ ] Under load from several hosts, losing one path causes no application I/O
      error.
- [ ] Alerts fire for a test network rule change.
- [ ] If ES-D7 applies, a volume is created in the recovery region from a copied
      snapshot within the RTO.
- [x] Diagrams rendered and reviewed.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| ES-OPEN-001 | ES-D2, ES-D6, ES-T1 | Connectivity, DNS and key vault network path unvalidated; GR-002 encryption-in-transit exception not decided or approved | Host, network and security owners | Open |
| ES-OPEN-002 | ES-D3, S-REQ-006 | Backup and deployment unvalidated; deployment controls unverified | Recovery and engineering owners | Open |
| ES-OPEN-003 | ES-D4, ES-D8 | Candidate operations runbook exists (untested). Host standard, Windows digest setup and alert thresholds missing | Compute and operations owners | Open |
| ES-OPEN-004 | ES-T1–T4 | Threat model pending or risk acceptance; exported snapshot keys unverified | Security owner | Open |
| ES-OPEN-005 | ES-D7 | Regional recovery not designed or tested | Recovery owner | Open |

## Related artefacts and sources

- Reference architectures:
  [managed disks](azure-managed-disks-platform.md),
  [Container Storage](azure-container-storage-platform.md),
  [Azure Backup](../management/azure-backup-platform.md).
- Patterns: [Elastic SAN](../../patterns/data/elasticsan-standard.md).
- Standard: [Elastic SAN](../../standards/elastic-san.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001 to GR-012 above and in the [coverage register](../../standards/all-resources/coverage.yaml).
- Service guide and ADR: none for Elastic SAN.

Microsoft sources, read 2026-12-08. No quotes are recorded or checked by script,
so `sources_checked` is not set.

- E-INTRO: [Elastic SAN introduction](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction)
- E-PLAN: [Plan an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning)
- E-NET: [Networking concepts](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-networking-concepts)
- E-PE: [Configure private endpoints](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-configure-private-endpoints)
- E-DNS: [Private endpoint DNS zone values](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
- E-NSG: [Network security groups](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview)
- E-LIM: [Scale targets](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-scale-targets)
- E-CREATE: [Create an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-create)
- E-BP: [Best practices](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-best-practices)
- E-LIN: [Connect from Linux](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-connect-linux)
- E-WIN: [Connect from Windows](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-connect-windows)
- E-AKS: [Connect from AKS](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-connect-aks)
- E-SHV: [Shared volumes](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-shared-volumes)
- E-SNAP: [Snapshots](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-snapshots)
- E-DEL: [Delete an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-delete)
- E-EXP: [Expand capacity](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-expand)
- E-CMK: [Manage customer-managed keys](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-encryption-manage-customer-keys)
- E-CMKC: [Configure customer-managed keys](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-configure-customer-managed-keys)
- E-CSENC: [Encryption for Elastic SAN with Container Storage](https://learn.microsoft.com/en-us/azure/storage/container-storage/configure-encryption-for-elastic-san)
- E-MET: [Metrics](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-metrics)
- E-REL: [Reliability in Elastic SAN](https://learn.microsoft.com/en-us/azure/reliability/reliability-elastic-san)
- E-BKO: [Azure Backup for Elastic SAN](https://learn.microsoft.com/en-us/azure/backup/azure-elastic-san-backup-overview)
- E-BKM: [Elastic SAN backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-elastic-san-backup-support-matrix)
- E-DCOPY: [Copy an incremental snapshot to another region](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-copy-incremental-snapshot-across-regions)
- E-DISKX: [Restrict managed disk import and export](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview)
- E-ROLE: [Built-in storage roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/storage)
- E-LOCK: [Lock resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
- E-PRICE: [Elastic SAN pricing](https://azure.microsoft.com/pricing/details/elastic-san/)
- E-NEXT: [Elastic SAN Next Generation preview](https://learn.microsoft.com/en-us/azure/storage/elastic-san/next-generation-introduction)
- E-NEXTC: [Deploy Next Generation preview](https://learn.microsoft.com/en-us/azure/storage/elastic-san/next-generation-create)
