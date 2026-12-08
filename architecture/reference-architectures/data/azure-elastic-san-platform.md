---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Elastic SAN platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Data (block storage); compute, containers, networking, security and management dependencies |
| Owner | Storage platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [E-INTRO] are listed under
[sources](#related-artefacts-and-sources).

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
- **Redundancy cannot be changed after creation.** An LRS SAN cannot be
  converted to ZRS in place [E-REL].
- **Data in transit is not encrypted** [E-INTRO]. This is a
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md) gap that needs an
  approved exception or a different service.
- **iSCSI has no authentication.** CHAP and initiator registration are not
  supported [E-PLAN]. **Inference:** data-path access control is network only.
- **Enforcing CRC breaks Red Hat family clients.** Fedora and its downstream
  distributions do not support data digests, so connections fail [E-NET].
- **A storage service endpoint policy on a client subnet blocks all iSCSI
  connections** [E-NET].
- **A shared volume needs a cluster manager** [E-SHV]. **Inference:** without
  one, concurrent writes risk corruption.
- **A disabled customer-managed key makes data inaccessible** until the key is
  enabled again [E-CMK].
- **Omitting the base size can create a 20 TiB SAN** with Azure CLI extension
  1.3.0 or later, or Az.ElasticSan 1.5.0 or later [E-CREATE]. Always set it.

## Problem

Teams with many block storage workloads may want to buy capacity and performance
once and share it. Without a shared design, any host on an allowed network can
reach volumes, snapshots are mistaken for backups, redundancy is fixed wrongly
at creation and one busy host takes performance from others.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Pooled block storage as a storage guide exception candidate | [Storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md); S-REQ-001 | Recommended for review only; not a default |
| Documented, controlled network paths | [GR-001](../../guardrails/GR-001-network-isolation.md) | Repository guardrail |
| Encryption in transit and authenticated access | [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Repository guardrail; gap |
| Cost attribution | [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrail |

## Benefits

Expected, not measured:

- capacity and performance are provisioned once and shared across volumes;
- volume access is not capped by each VM's disk limits; VM network bandwidth
  applies instead, along with volume and SAN limits [E-BP], [E-LIM];
- storage operators manage one resource hierarchy.

## Scope

### Applicability

Elastic SAN provides consolidated block storage over iSCSI to VMs, Azure VMware
Solution and AKS. Microsoft says it can be more cost effective for a large
number of I/O-intensive workloads and top-tier databases [E-INTRO].

It does not fit where:

- encryption in transit is mandatory and no exception will be granted
  (**Inference** from [E-INTRO]);
- the data path needs per-host authentication [E-PLAN];
- a managed file share over SMB or NFS is needed [E-SHV];
- built-in cross-region replication is needed [E-REL].

Region, targets, retention, exception authority and owners are adopter inputs.

### Inclusions

SAN, volume groups and volumes; redundancy; client connectivity; network and
management access; encryption; snapshots and backup; capacity, performance,
monitoring and lifecycle. There is no "pool" resource: the hierarchy is SAN,
volume group and volume.

### Exclusions

VM and cluster design, host file systems, cluster managers, application
consistency, Azure VMware Solution integration (not checked) and backup vault
design.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| GR-002 exception decision | ES-D2, ES-OPEN-001 | Security role, TBD |
| Terraform component and controls | ES-OPEN-002 | Engineering role, TBD |
| Host connection standard and runbooks | ES-D4, ES-OPEN-003 | Compute and operations roles, TBD |
| Threat model | ES-T1–T3, ES-OPEN-004 | Security role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | VM and AKS teams consume volumes over iSCSI. Volume group per trust boundary. Supported operating systems TBD. | Platform and consumers; unagreed |
| Variants and prerequisites | Consumer supplies hosts, initiator and multipath support, size, I/O, zone, classification and recovery needs. | Consumer owners; unverified |
| Service expectations | Availability, support, recovery objectives and retention TBD; no commitment. | Platform owner; unverified |
| Ownership and boundaries | Platform manages SAN, volume groups, volumes and network rules; consumers manage hosts, file systems and application consistency; network, security and recovery teams provide dependencies. | Split unverified |

## Requirements and traceability

The requirement IDs come from the
[shared baseline](selection-platform-common.md). The table adds Elastic SAN
criteria; no separate requirement register exists for Elastic SAN.

| Requirement ID | Elastic SAN need | Target or acceptance criteria | Decisions | Validation and evidence |
| --- | --- | --- | --- | --- |
| S-REQ-001 | Supported hosts, variants and interface | Host support matrix agreed | ES-D1, D5 | Connection test missing |
| S-REQ-002 | Network-only access control, encryption and management roles | Denied access tested; GR-002 exception recorded | ES-D2, D6 | Tests and exception missing |
| S-REQ-003 | Protection against deletion, zone and region loss | Recovery objectives TBD; restore tested | ES-D3, D5 | Restore evidence missing |
| S-REQ-004 | Shared capacity, performance and cost | Demand profile and allocation TBD | ES-D4 | Benchmark missing |
| S-REQ-005 | Safe change and removal | Delete order and runbooks agreed | ES-D4, D5 | Runbooks missing |
| S-REQ-006 | Implementation and control traceability | Tested revision recorded | None yet | No component or controls |

| Source ID | Source | Verification status |
| --- | --- | --- |
| ES-SRC-001 | Elastic SAN overview, [E-INTRO] | Checked 2026-12-08 |

No ADR, pattern or machine-readable traceability model covers Elastic SAN. This
document is the only record of the ES decisions and threats.

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
"Recommended" and "Optional" are proposed here; "External" is owned elsewhere.
A solid arrow is data or configuration flow; a dotted arrow is a reference or
signal. Related: [decisions](#variants-and-key-decisions) and the
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**Elastic SAN platform, context and logical view.**
[Source](../../diagrams/elastic-san-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: operator or pipeline"]
  subgraph hosts["Trust boundary: client network (external)"]
    client["External: VM or AKS node with iSCSI initiator and multipath"]
  end
  subgraph san["Recommended: Elastic SAN"]
    subgraph group["Trust boundary: volume group and its network rules"]
      volumes["Recommended: volumes"]
      snaps["Recommended: volume snapshots, deleted with the volume"]
    end
  end
  vault["External: Key Vault"]
  backup["External: Azure Backup and managed disk incremental snapshots"]
  alerts["External: alerts and incident response"]

  operator -->|"manage SAN, volume groups, volumes and network rules"| san
  client -->|"iSCSI port 3260, not encrypted"| volumes
  volumes -->|"point-in-time copy"| snaps
  backup -->|"export and restore to new volume"| volumes
  group -.->|"optional customer-managed key"| vault
  san -.->|"SAN-level metrics and logs"| alerts
```

Text description: clients reach volumes over unencrypted iSCSI. The volume
group's network rules are the data-path boundary. Operators change the SAN and
its rules through the management plane. Durable copies live outside the SAN.

### Deployment view

**Elastic SAN platform, deployment view.**
[Source](../../diagrams/elastic-san-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline and protected state"]
  subgraph sub["Subscription (adopter input)"]
    subgraph region["Azure region (adopter input)"]
      subgraph vnet["Virtual network (external)"]
        client["External: client VMs, same zone as an LRS SAN"]
        pe["Recommended: private endpoint per volume group"]
      end
      san["Recommended: Elastic SAN, ZRS for production, public access disabled"]
      vault["External: Backup vault, same subscription and region"]
      snaps["Recommended: exported managed disk incremental snapshots"]
    end
  end
  subgraph second["Recovery region (adopter input)"]
    copy["Optional: copied snapshots"]
  end

  deploy -->|"deploys and configures"| san
  client -->|"iSCSI"| pe
  pe -->|"private link"| san
  vault -->|"schedules export"| snaps
  san -->|"export"| snaps
  snaps -->|"cross-region copy"| copy
```

Text description: clients connect through private endpoints. Backup exports
volumes to managed disk snapshots in the same subscription and region. Copying
those snapshots to another region is a separate step.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| ES-D1 | S-REQ-001 | Use Elastic SAN only after review against [managed disks](azure-managed-disks-platform.md). Pooling can save cost at scale but adds network and host integration. | Recommended; [E-INTRO] | TBD |
| ES-D2 | S-REQ-002 | Use private endpoints, disable public network access, separate trust boundaries into volume groups and restrict sources with network security groups. Requires an approved GR-002 exception for transport. | Recommended; [E-NET], [E-PE] | TBD |
| ES-D3 | S-REQ-003 | Protect volumes outside the SAN with Azure Backup for Elastic SAN or exported snapshots, with host-consistent capture. Adds snapshot cost and restores to new volumes only. | Recommended; [E-SNAP], [E-BKO] | TBD |
| ES-D4 | S-REQ-004, 005 | Size base capacity from measured IOPS and throughput, use multipath and plan for shared contention. Over-provisioned base capacity costs more. | Recommended; [E-PLAN], [E-BP] | TBD |
| ES-D5 | S-REQ-001, 003 | Use ZRS for production where the region offers it. Costs more than LRS and adds write latency. Scale limits are lower than LRS in higher-capacity regions only. | Recommended; [E-REL] recommends ZRS for production; [E-LIM] | TBD |
| ES-D6 | S-REQ-002 | Keep platform-managed keys unless a documented requirement calls for customer-managed keys. | Recommended; [E-CMK] | TBD |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason |
| --- | --- | --- | --- |
| [Managed disks](azure-managed-disks-platform.md) | S-REQ-001; ES-D1 | Per-VM storage | No iSCSI design; capacity and performance bought per disk |
| LRS SAN | S-REQ-003; ES-D5 | Non-production, or regions or limits that need it | No protection against a zone failure [E-REL] |
| Service endpoints | S-REQ-002; ES-D2 | Private endpoints cannot be used | Needs public network access enabled [E-NET]; exception under GR-001 |
| AKS with a manual iSCSI CSI driver | S-REQ-001 | Static volumes only | Open-source driver without Microsoft support, no dynamic provisioning, read-write-once only [E-AKS] |
| AKS with [Container Storage](azure-container-storage-platform.md) | S-REQ-001 | AKS persistent volumes | See that design |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Capacity, tiers and limits

- SKUs are `Premium_LRS` and `Premium_ZRS` [E-CREATE].
- Base capacity adds IOPS and throughput; additional capacity adds neither
  [E-PLAN]. Each base TiB gives 5,000 IOPS and 200 MB/s [E-LIM].

| Item | Limit [E-LIM] |
| --- | --- |
| SAN size | Minimum 1 TiB, in 1 TiB steps |
| Volume size | 1 GiB to 64 TiB |
| Volume performance | 750 IOPS per GiB up to 80,000; 60 MB/s per GiB up to 1,280 |
| Volume groups per SAN | 200 |
| Volumes per volume group | 1,000 |
| SANs per subscription per region | 5; more by support ticket |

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
- On connection loss, iSCSI retries for 90 seconds before terminating; the VM
  does not restart. Sessions also drop and reconnect during maintenance
  [E-NET].
- **Microsoft recommends** placing VMs and the SAN in the same zone [E-BP].

### Network

- Each volume group needs private endpoints or service endpoints [E-PLAN].
  Public access to a volume group is denied by default [E-NET].
- **Microsoft recommends** private endpoints, and disabling public network
  access if only they are used [E-NET].
- A private endpoint grants implicit access to all traffic from its subnet
  [E-NET]. Subnet network policies are disabled by default; enable them to apply
  network security groups or user-defined routes [E-PE]. **Recommended:** do not
  share the endpoint subnet with untrusted hosts, and allow TCP 3260 [E-BP] only
  from named client sources.
- Peered and on-premises networks (VPN or ExpressRoute) can have access,
  depending on configuration [E-NET].
- A private endpoint uses up to 20 subnet IP addresses per volume group; size
  the subnet for this [E-PE].
- If the SAN and private endpoint are in different subscriptions, register
  `Microsoft.ElasticSan` in the endpoint's subscription [E-PE].
- For new service endpoint deployments, use `Microsoft.Storage.Global`; a volume
  group allows 200 virtual network rules [E-NET].
- Subnets and private endpoints in other tenants are allowed [E-NET], [E-PE].
  **Recommended:** require review for any cross-tenant connection.

### Identity and access

These roles govern the management plane, not iSCSI.

- Built-in roles include Elastic SAN Owner, Elastic SAN Reader, Elastic SAN
  Volume Group Owner and Elastic SAN Network Admin. Owner can change network
  security settings to unblock data path access [E-ROLE].
- Creating a private endpoint needs Elastic SAN Volume Group Owner; approving it
  needs the `PrivateEndpointConnectionsApproval/action` permission [E-PE].
- The networking page says clients allowed by network rules must also be granted
  permissions to the volume group [E-NET]. It does not explain how. Do not treat
  this as data-path authorisation.

**Inference:** anyone who can change network rules can open the data path, so
restrict and alert on those changes.

### Encryption

- Encryption at rest is always on and cannot be disabled [E-PLAN].
- Customer-managed keys are set per volume group. If no key version is
  specified, Elastic SAN checks for a new one once daily, so wait 24 hours
  before disabling the old version [E-CMK].
- A specified key version never changes by itself. Update the volume group to
  the new version before disabling the old one [E-CMK].
- The key vault needs soft delete and purge protection [E-CSENC].
- Encryption in transit is not supported [E-INTRO]. CRC-32C is error detection,
  not encryption [E-NET].
- **Microsoft recommends** generally enabling CRC protection, except for Azure
  VMware Solution and for Fedora or its downstream distributions [E-CREATE].
- CRC protection is not currently available in North Europe and South Central US
  [E-CREATE].

### Host connections

- **Microsoft recommends** 32 sessions per volume with multipath I/O (MPIO) and
  Accelerated Networking [E-BP].
- The Windows initiator allows 256 sessions in total; reduce sessions per volume
  beyond eight volumes [E-BP].
- A shared volume supports up to 128 sessions, so at 32 sessions per client only
  four clients can connect [E-SHV].
- In clusters, give every node sharing volumes a unique iSCSI initiator name
  [E-BP].
- Apply the initiator retry and timeout settings in [E-BP]: `iscsid` on Linux,
  `MaxConnectionRetries` on Windows, and the MPIO timeouts.
- Use the `multipath.conf` values in [E-BP], which is newer than [E-LIN] and
  differs from it. Do not apply its data digest setting on Red Hat family hosts.
- **Microsoft recommends** delayed service start for SQL Server so iSCSI is up
  first [E-BP].
- Volume names are permanent because they form part of the iSCSI qualified name.
  Volume group names are permanent too [E-CREATE]. Agree naming before creation.

### Snapshots, backup and recovery

Volume snapshots [E-SNAP]:

- up to 200 per volume, using SAN capacity;
- cannot revert a volume; they create a new volume;
- might be only crash-consistent, so freeze and flush on the host first;
- can be exported to managed disk snapshots. The first snapshot after a resize
  is not incremental and its export might fail.

Azure Backup for Elastic SAN exports to managed disk incremental snapshots that
are independent of the SAN lifecycle, with up to 450 recovery points. Snapshots
cannot be deleted while a delete lock is on the resource group; Microsoft says
to disable the lock to use this feature [E-BKO].

**Recommended:** put no delete lock on the resource group that Azure Backup
uses, and test any lock on the SAN against backup before relying on it.
Locks apply to management-plane operations only [E-LOCK]; that page does not
mention Elastic SAN. **Inference:** a lock blocks management deletes but not
iSCSI writes, and a lock inherited from the SAN might affect backup's temporary
volume snapshots.

Backup limits [E-BKM]:

- operational tier only, so no immutability, soft delete, multi-user
  authorisation or vault customer-managed key features;
- daily or weekly backups, restore to an alternate location only;
- volumes of 16 TB or less;
- vault and volumes in the same subscription and region;
- roles used are Elastic SAN Snapshot Exporter, Disk Snapshot Contributor,
  Reader and Elastic SAN Volume Importer;
- deleting a backup instance stops the backup and deletes all backup data.

For regional recovery, export to managed disk snapshots and copy them to another
region [E-REL]. Recovery then creates volumes from managed disk snapshots, which
[E-PLAN] labels preview for migration while [E-REL] shows no preview label.
General availability is unverified.

### Scaling and performance

- When demand exceeds the SAN's performance, it is split evenly [E-PLAN].
- VM disk limits do not apply; VM network bandwidth is the limit [E-BP].
- Autoscale adds additional capacity only and cannot scale down. A SAN can be
  reduced manually, but a volume cannot be made smaller [E-EXP].

### Monitoring

- Performance metrics exist only at SAN level; there are none for volume groups
  or volumes [E-MET]. Measure per-host performance on the host.
- Metrics include availability, transactions, latency, ingress, egress and
  capacity. IOPS and MB/s must be calculated. Logs are enabled through the
  "Transactions" diagnostic setting configuration [E-MET].
- Microsoft's example alert is availability below 99.9, evaluated every 5
  minutes over 1 hour [E-MET]. It is an example, not an agreed objective.
- **Inference:** also alert on free capacity, because snapshots consume it.
- Microsoft does not automatically notify you of a zone failure; configure
  Service Health alerts [E-REL].

### Cost drivers

- Base TiB costs more than additional TiB [E-LIM]; ZRS costs more than LRS
  [E-REL].
- Volume snapshots have no separate charge but use capacity [E-SNAP].
- Exported and backup snapshots incur managed disk snapshot charges [E-SNAP],
  [E-BKO].

### Migration and removal

- Migration options named by Microsoft are Cirrus Data and managed disk
  snapshots; the latter is labelled preview [E-PLAN].
- Remove in this order: disconnect clients, then delete volumes, volume group
  and SAN [E-DEL].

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
| Not checked | Windows connection page, Azure VMware Solution, built-in policies, SLA terms, Defender coverage, Terraform and module coverage | Verify before use |

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| SAN | Capacity and performance; S-REQ-001, 004 | Azure management plane | Storage owner; no component |
| Volume group | Network and key boundary; S-REQ-002 | Private endpoint, Key Vault | Storage, network and security; unverified |
| Volume | Block device; S-REQ-001, 003 | iSCSI, host multipath | Storage and host owners; unverified |
| Backup and exported snapshots | Durable copies; S-REQ-003 | Azure Backup, managed disks | Recovery owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, SAN quota, state | Enterprise supplies scope; platform manages SAN | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Management roles above | Identity team assigns; platform reviews | Untested |
| Networking | Private endpoints, DNS, security groups, TCP 3260 | Network owner supplies; consumers connect hosts | Untested |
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

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| No Elastic SAN pattern exists | All of [platform design](#platform-design) | S-REQ-001–006 | Engineering owner to define |

## Well-Architected Framework and evidence

The Microsoft
[service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
lists no Elastic SAN guide (checked 2026-12-08). This table uses [E-REL] and the
five pillars; it is not a certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | S-REQ-003; ES-D3, D5 | ZRS, multipath, external backup | Single region; objectives unknown |
| Security | S-REQ-002; ES-D2, D6 | Network isolation, restricted management | No transport encryption or iSCSI authentication |
| Cost Optimization | S-REQ-004; ES-D1, D4 | Size base from performance; allocate shared cost | Allocation model unagreed |
| Operational Excellence | S-REQ-005; ES-D3, D4 | Delete order, naming, host standard | No component or runbooks |
| Performance Efficiency | S-REQ-004; ES-D4 | Benchmark mixed hosts and contention | No per-volume metrics; no measurements |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Create volume group, network access, volumes and backup | Prove initiator, MPIO and operating system support | No runbook |
| Operations | Watch SAN capacity, performance, availability and backup jobs | Watch host paths and latency | Thresholds TBD |
| Change and transition | Plan growth, key rotation and migration to a new SAN | Plan reconnection and rollback | Redundancy change needs a new SAN |
| Exceptions and deprecation | Review GR-002 and service endpoint exceptions | Risk owner accepts | None approved |
| Offboarding | Disconnect, then delete in order after retention approval | Data owner authorises and confirms export | No runbook |

## Deployment and guardrails

This repository has no Elastic SAN module, pattern, deployment root or
Terragrunt unit. Provider and Azure Verified Module coverage were not checked.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| S-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | None | Private endpoint and public access controls; network and policy owners |
| S-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None | Transport gap and exception; security and policy owners |
| S-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None | Tags on SAN and exported snapshots; child resource tag support unverified; governance owner |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Review readiness | Selection rationale, requirements and open items | Architecture owner; open |
| Architecture approval | GR-002 exception, threat model, network and recovery design | Architecture, security and operations; open |
| Deployable | Component, controls, tests and runbooks at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised access, failover, restore and load tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Record the GR-002 decision before any data is stored.
- [ ] Confirm region, redundancy, limits and host support.
- [ ] Test allowed and denied connections.
- [ ] Delete a test volume and restore it from backup.
- [ ] Load test several hosts together and test a path failure.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| ES-OPEN-001 | ES-D2, ES-T1 | Connectivity unvalidated; GR-002 encryption-in-transit exception not decided or approved | Host, network and security owners | Open |
| ES-OPEN-002 | ES-D3, S-REQ-006 | Backup and deployment unvalidated; no component or controls | Recovery and engineering owners | Open |
| ES-OPEN-003 | ES-D4 | Host standard, thresholds and runbooks missing | Compute and operations owners | Open |
| ES-OPEN-004 | ES-T1–T3 | No threat model or risk acceptance | Security owner | Open |

## Related artefacts and sources

- Reference architectures:
  [managed disks](azure-managed-disks-platform.md),
  [Container Storage](azure-container-storage-platform.md),
  [Azure Backup](../management/azure-backup-platform.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide and ADR: none for Elastic SAN.

Microsoft Learn sources, checked 2026-12-08:

- [E-INTRO] — [Elastic SAN introduction](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction)
- [E-PLAN] — [Plan an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning)
- [E-NET] — [Networking concepts](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-networking-concepts)
- [E-PE] — [Configure private endpoints](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-configure-private-endpoints)
- [E-LIM] — [Scale targets](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-scale-targets)
- [E-CREATE] — [Create an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-create)
- [E-BP] — [Best practices](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-best-practices)
- [E-LIN] — [Connect from Linux](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-connect-linux)
- [E-AKS] — [Connect from AKS](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-connect-aks)
- [E-SHV] — [Shared volumes](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-shared-volumes)
- [E-SNAP] — [Snapshots](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-snapshots)
- [E-DEL] — [Delete an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-delete)
- [E-EXP] — [Expand capacity](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-expand)
- [E-CMK] — [Manage customer-managed keys](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-encryption-manage-customer-keys)
- [E-CSENC] — [Encryption for Elastic SAN with Container Storage](https://learn.microsoft.com/en-us/azure/storage/container-storage/configure-encryption-for-elastic-san)
- [E-MET] — [Metrics](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-metrics)
- [E-REL] — [Reliability in Elastic SAN](https://learn.microsoft.com/en-us/azure/reliability/reliability-elastic-san)
- [E-BKO] — [Azure Backup for Elastic SAN](https://learn.microsoft.com/en-us/azure/backup/azure-elastic-san-backup-overview)
- [E-BKM] — [Elastic SAN backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-elastic-san-backup-support-matrix)
- [E-ROLE] — [Built-in storage roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/storage)
- [E-LOCK] — [Lock resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
