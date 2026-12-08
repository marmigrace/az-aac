---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure NetApp Files platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Data; networking, identity, security and management dependencies |
| Owner | File platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [INTRO] are listed under
[sources](#related-artefacts-and-sources).

## Problem

Some applications need file storage with more throughput or lower latency than
a general file share gives, or need NFS and SMB access to the same data. A
shared file platform concentrates data and identity dependencies, and several of
its settings cannot be changed after creation.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| High-performance or dual-protocol file storage | NF-SRC-003, [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md) | Selection request; not an approved requirements record |
| Irreversible settings and destructive operations | [DEL], [REVERT], [POOL] | Product behaviour |
| Controlled network paths | GR-001 | Repository guardrail |
| Encryption and identity | GR-002 | Repository guardrail |
| Cost metadata | GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- performance is provisioned and measured per volume;
- clients keep NFS or SMB interfaces;
- snapshots, backup and replication are planned per failure scenario.

## Scope

### Applicability

Azure NetApp Files is a Microsoft file storage service offering SMB, NFS and an
object REST API, used for file sharing, home directories, databases and
high-performance computing [INTRO].

This repository's
[storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md)
chooses it for high throughput and low latency, migration from an on-premises
NetApp system, or SMB and NFS access to the same data. Otherwise it starts with
[Azure Files](azure-files-platform.md). That is a repository choice; no
Microsoft statement of when not to use the service was checked.

It does not provide internet access and supports IPv4 only [NET].

Region, service level, capacity, protocols, targets and owners are adopter
inputs.

### Inclusions

NetApp accounts, capacity pools, volumes, delegated subnets, protocols,
directory integration, encryption, snapshots, backup, replication, monitoring
and operating boundaries.

### Exclusions

Application and database design, data migration, Active Directory design, and
the object REST API and cache volume features, which are not assessed.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component, deployment root and controls | NF-OPEN-002 | Engineering role, TBD |
| Requirements register entry | NF-OPEN-003 | Architecture role, TBD |
| Threat model | NF-REQ-002, NF-OPEN-004 | Security role, TBD |
| Failover and restore exercises | NF-REQ-003, NF-OPEN-005 | Operations role, TBD |
| Assess elastic and zone-redundant service level, cool access, object API and ransomware protection | NF-OPEN-006 | Architecture role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Applications mount volumes with NFSv3, NFSv4.1, SMB 3.0 or 3.1.1, or dual protocol [INTRO]. Eligible consumers TBD. | Platform and consumer owners; agreement unverified. |
| Variants and prerequisites | Delegated subnet; Active Directory for SMB, NFSv4.1 Kerberos and dual protocol [AD]. Consumers supply protocol, identity mapping, capacity, throughput, classification and recovery needs. | Platform owner; inputs unverified. |
| Service expectations | Availability, support hours, RPO and RTO TBD; no commitment. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform operates accounts, pools, volumes, protection and alerts. Consumers own file permissions, application consistency and recovery acceptance. Directory team owns Active Directory. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. Each
refines the [shared baseline](selection-platform-common.md) requirement shown.
No requirement register exists for this design; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| NF-SRC-001 | Service introduction, [INTRO] | Checked 2026-12-08 |
| NF-SRC-002 | Dual-protocol permissions, [DUAL] | Checked 2026-12-08 |
| NF-SRC-003 | [Shared baseline](selection-platform-common.md), S-REQ-001 to S-REQ-006 | Selection request; not a signed requirements record |
| NF-SRC-004 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| NF-SRC-005 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08; not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| NF-REQ-001 | Offer file protocols that actual clients can use (S-REQ-001, NF-SRC-001, 002) | Mount and permission tests per protocol | NF-D1 | Client test missing |
| NF-REQ-002 | Limit access and network paths, and encrypt (S-REQ-002, NF-SRC-004) | Allowed and denied access tested | NF-D2, D6 | Access tests missing |
| NF-REQ-003 | Recover after deletion, corruption, zone or region loss (S-REQ-003) | RPO, RTO and retention TBD | NF-D3, D5 | Restore exercise missing |
| NF-REQ-004 | Meet capacity and performance needs and attribute cost (S-REQ-004, NF-SRC-004) | Workload profile and GR-003 values TBD | NF-D4 | Load test missing |
| NF-REQ-005 | Detect capacity, throttling and protection failures (S-REQ-005) | Thresholds and response times TBD | NF-D7 | Alert test missing |
| NF-REQ-006 | Trace implementation and controls before promotion (S-REQ-006) | Component, controls and tests at a recorded revision | [Deployment](#deployment-and-guardrails) | None exists |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
Legend: "Recommended" is proposed here, "Optional" depends on need, "External"
is owned elsewhere; a solid arrow is initiation or flow and a dotted arrow is a
reference or signal. Related: [decisions](#variants-and-key-decisions) and
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**File platform, context and logical view.** Status: recommended, not deployed.
[Source](../../diagrams/netapp-files-platform-logical.mmd).

```mermaid
flowchart LR
  clients["External: NFS and SMB clients"]
  operators["External: operators and deployment pipeline"]
  ad["External: Active Directory, LDAP and DNS"]
  subgraph platform["Trust boundary: shared file platform"]
    account["Recommended: NetApp account"]
    pool["Recommended: capacity pool"]
    volume["Recommended: volumes with export policy or ACLs"]
    snaps["Recommended: snapshots"]
  end
  backup["Recommended: backup vault, same region"]
  replica["Optional: replica volume, another zone or region"]
  keys["Optional: customer-managed key in Key Vault"]
  logs["External: Azure Monitor and alerts"]

  clients -->|"mount: NFS or SMB"| volume
  operators -->|"manage through Azure RBAC"| account
  account -->|"contains"| pool
  pool -->|"contains"| volume
  volume -->|"point-in-time copy"| snaps
  snaps -->|"vaulted backup"| backup
  volume -->|"asynchronous replication"| replica
  account -.->|"AD connection"| ad
  clients -.->|"authenticate and resolve"| ad
  account -.->|"encrypt and decrypt"| keys
  platform -.->|"metrics and logs"| logs
```

Text description: clients mount volumes that sit in a capacity pool under a
NetApp account. Operators manage resources through Azure roles, which are
separate from file permissions. Snapshots stay with the volume; backups and
replicas are separate copies.

### Deployment view

**File platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/netapp-files-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline and protected state"]
  subgraph primary["Primary region (adopter input)"]
    account["Recommended: NetApp account and capacity pool"]
    subgraph vnet["Virtual network (external)"]
      clients["External: client compute"]
      subgraph delegated["Subnet delegated to Microsoft.NetApp/volumes"]
        volume["Recommended: volume; Optional: zone placement"]
        zonecopy["Optional: replica volume in a second zone"]
      end
    end
    vault["Recommended: backup vault"]
    ad["External: domain controllers and DNS"]
  end
  subgraph secondary["Secondary region (adopter input)"]
    remote["Optional: replica volume in a delegated subnet"]
    ad2["External: domain controllers and DNS"]
  end

  deploy -->|"deploys"| account
  deploy -->|"deploys"| volume
  clients -->|"mount"| volume
  account -.->|"provides capacity"| volume
  volume -->|"cross-zone replication"| zonecopy
  volume -->|"cross-region replication"| remote
  volume -->|"backup"| vault
  volume -.->|"SMB, dual protocol and Kerberos"| ad
  remote -.->|"SMB, dual protocol and Kerberos"| ad2
```

Text description: volume endpoints take addresses from a delegated subnet.
Replicas are optional volumes in another zone or region; cross-zone replication
needs the source volume to be in a zone [AZ]. The backup vault is
regional. The remote region needs its own network, capacity pool and, for SMB,
directory access.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NF-D1 | NF-REQ-001 | Choose one protocol per volume unless clients must share data. For dual protocol, fix the security style and identity mapping first. Dual protocol adds directory dependencies. | Recommended; [DUAL], [AD] | TBD |
| NF-D2 | NF-REQ-002 | Encrypt in transit: SMB3 encryption, or NFSv4.1 with `krb5p`. Treat NFSv3 as an exception. Where LDAP is used with AD DS, enable LDAP over TLS; do not enable it with Microsoft Entra Domain Services. Encryption may cost performance (unmeasured) and Kerberos adds DNS and directory work. | Recommended; [ENCR], [KRB], GR-002 | TBD |
| NF-D3 | NF-REQ-003 | Combine snapshots, vaulted backup and replication; none covers every failure. Each adds cost and restricts some operations. | Recommended, following [WAF]; [BKUP], [REL] | TBD |
| NF-D4 | NF-REQ-004 | Size pools from measured capacity and throughput, and choose service level and QoS type knowing which choices are permanent. Cost follows what is provisioned. | Recommended; [SL], [POOL], [COST] | TBD |
| NF-D5 | NF-REQ-003 | Use zone placement only where zone resilience is required, with the zone declared from creation and replacement blocked. Microsoft advises against zones for Terraform-managed volumes, so record this deviation. | Recommended; [AZ], [REL] | TBD |
| NF-D6 | NF-REQ-002 | Use platform-managed keys unless a documented requirement needs customer-managed keys. Customer keys make data access depend on Key Vault. | Recommended; [CMK], GR-002 | TBD |
| NF-D7 | NF-REQ-005 | Alert on capacity, inodes, throttling, replication health and backup state for every volume. Volumes do not grow by themselves. | Recommended; [METR] | TBD |

No ADR records a NetApp Files decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Azure Files | NF-REQ-001 | Requirements are within its capabilities | Selection guide default; see [Azure Files](azure-files-platform.md). |
| Single volume | NF-REQ-003, NF-D5 | Loss of a zone is tolerable | **Microsoft states** a single-zone deployment is not enough for high reliability [REL]. |
| Cross-zone replication | NF-REQ-003, NF-D5 | Zone resilience in one region | Second volume and pool; manual failover [REL]. |
| Cross-region replication, alone or with cross-zone | NF-REQ-003 | Regional recovery | Fixed target pairs; manual failover [REL]. |
| Cool access | NF-REQ-004, NF-D4 | Data rarely read | Lower capacity cost with transfer charges and possible throughput limits [COOL]. |
| Elastic or zone-redundant service level | NF-REQ-003 | Not offered here | Status, limits and protocols unverified. **Conflict:** [POOL] and [HIER] disagree on its QoS type. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Data loss and irreversible choices

Read these before creating any volume.

- **Deleting a volume with no backup and no replica is unrecoverable**; its
  snapshots are deleted with it [DEL].
- **Reverting a volume to a snapshot destroys newer data and newer snapshots**,
  and cannot be undone [REVERT].
- **A Terraform change can destroy a zonal volume.** Adding the `zone` property
  after creation with a mismatched value can cause loss of data or of the
  volume. Microsoft does not recommend zones for Terraform-managed volumes, and
  requires the property if you use them [AZ]. **Recommended:** set
  `prevent_destroy` and review plans for replacement.
- **Restoring a single file from backup writes into an existing volume**, by
  default the original, and overwrites the file at that path [SNAP], [SFR].
- **Losing access to a customer-managed key vault stops reads and writes**
  [CMK].
- **A full volume returns out of space.** Volumes and pools do not grow
  automatically [NEW].

| Fixed once chosen | Consequence |
| --- | --- |
| Manual QoS on a pool | Cannot change back [POOL] |
| Single or double encryption | Cannot change; double needs Standard network features [POOL] |
| Flexible service level | Existing pools cannot convert, volumes cannot move in or out, and only single encryption is offered [POOL] |
| Availability zone | Cannot be changed or disabled [REL] |
| Dual-protocol security style (UNIX or NTFS) | Cannot be changed [DUAL] |
| Kerberos on a volume | Cannot be changed [KRB] |
| Customer-managed keys | Cannot revert to platform keys [CMK] |
| Delegated subnet mask | Cannot be altered [SUB] |
| Subscription | Resources cannot be migrated to another [HIER] |

**Conflict:** the Well-Architected guide advises moving a volume into a Flexible
pool [WAF], but [POOL] says that is not possible. Plan for no move.

### Hierarchy, service levels and limits

A NetApp account is regional. It holds capacity pools, each with one service
level, which hold volumes. A pool with volumes cannot be deleted [HIER].

| Service level | Throughput [SL] |
| --- | --- |
| Standard | 16 MiB/s per TiB |
| Premium | 64 MiB/s per TiB |
| Ultra | 128 MiB/s per TiB |
| Flexible | Minimum 128 MiB/s per pool, maximum 5 x 128 x pool TiB; new manual QoS pools only |

With automatic QoS, throughput follows the volume quota, so a 100 GiB Premium
volume gets 6.25 MiB/s [SL].

| Item | Default limit [LIM] |
| --- | --- |
| Regional capacity per subscription | **100 TiB**, adjustable; request more before deployment |
| Accounts per region per subscription; volumes per subscription | 100; 2,000 |
| Pools per account; volumes per pool | 100; 1,000 |
| Pool size | 1 TiB to 2,048 TiB; 4 TiB minimum unless all volumes use Standard network features |
| Regular volume | 50 GiB to 100 TiB |
| Large volume | 50 TiB to 1 PiB; 7.2 PiB on request; up to 2,400 TiB in breakthrough mode |
| Maximum file | 64 TiB regular, 16 TiB large |
| Directory metadata | 320 MB, about 4 million files |
| Snapshots per volume | 255, not adjustable |
| Export policy rules per volume; quota rules | 5; 1,000 |
| Manual QoS throughput | 1 to 4,500 MiB/s regular, 12,800 MiB/s large |
| Backup | 100 TiB per protected volume; 2,000 backup volumes per subscription; 5 manual backups per volume per day |

**Conflict:** other pages give different volume sizes. [HIER] starts large
volumes at 50 GiB, [COST] gives up to 2 PiB, and [INTRO] lists both 100 GiB and
50 GiB minimums. Design to [LIM] and confirm in the target region.

Volumes and pools can be resized without downtime, pools in 1 TiB steps
[INTRO], [COST]. A service level changes by moving the volume to another pool,
except with Flexible [POOL], [METR]. In Flexible pools, a throughput decrease
waits for a 24-hour cool-down [POOL].

### Network

- Volumes need a subnet delegated to `Microsoft.NetApp/volumes`. Only one
  delegated subnet is allowed per virtual network; with more, new volume
  creation fails [SUB].
- Usable addresses are 11 in a /28, 59 in a /26 and 251 in a /24.
  **Microsoft recommends** at least /25 for SAP and /26 otherwise [SUB], [NET].
- New volumes have used Standard network features only since July 2026; requests
  for Basic are upgraded and existing Basic volumes continue [NET].
- Standard features support network security groups, user-defined routes,
  private endpoints, service endpoints, global peering (charged), Virtual WAN
  and FastPath. Standard V2 NAT Gateway is not supported [NET].
- Load balancers are not supported, nor are Azure policies or a network security
  group on the service network interface. A route's prefix must be equal to or
  more specific than the delegated subnet, gateway-to-firewall routing needs a
  specific route to the volume address, and peering gives no transit routing
  [NET].
- The address space of a peered virtual network cannot be expanded without
  removing the peering [NET].
- **Recommended:** apply [GR-001](../../guardrails/GR-001-network-isolation.md)
  with a security group on the delegated subnet and clients, and export policies.
  Plan address space before peering.

### Identity, directory and permissions

Azure RBAC governs management. File access uses Active Directory or LDAP, export
policies and ACLs [INTRO].

- There is one Active Directory connection per NetApp account. Changing it
  disrupts client access, and some options cannot be changed [AD]. The shared
  directory option is superseded [AD].
- Deployment can fail or access can be refused unless [AD]:
  - DNS and an Active Directory site name are supplied;
  - the administrator account is not a group managed service account, does not
    have DES set and has a password of at most 64 characters;
  - AES-256 is enabled for Windows Server 2025 domain controllers;
  - with LDAP signing, every domain controller has A and PTR records;
  - LDAP over TLS is not enabled with Microsoft Entra Domain Services.
- A 10-second LDAP timeout can deny access, and renaming the SMB server prefix
  is disruptive [AD].
- In dual-protocol volumes, authentication fails if name mapping cannot be
  performed. NFS access to an NTFS-style volume has no default Windows user; SMB
  falls back to UID 65534. Mapping uses LDAP, the only local users are `root`
  and `nfsnobody`, and POSIX ACLs are unsupported (use NFSv4.x ACLs) [DUAL].

### Encryption

- Data is encrypted at rest with FIPS 140-2 AES-256; double encryption is
  optional [ENCR].
- SMB encryption is optional. When enforced, clients without SMB3 encryption are
  refused [ENCR].
- Kerberos for NFS needs NFSv4.1. `krb5` and `krb5i` do not encrypt data; only
  `krb5p` does. No in-transit encryption for NFSv3 is documented [ENCR].
- Kerberos needs DNS A and PTR records for clients, the volume endpoint and
  domain controllers [KRB].
- **LDAP search and bind traffic is plain text by default.** With AD DS, enable
  LDAP over TLS (StartTLS on port 389); LDAPS is not supported. LDAP signing
  protects integrity only. Do not enable LDAP over TLS with Microsoft Entra
  Domain Services [ENCR], [AD].
- Replication uses TLS 1.2 [ENCR].
- Weaker authentication types (RC4, DES) cannot be disabled on the service side.
  The documented mitigation is to disable RC4 and DES on the domain controllers.
  For the RC4 deprecation (CVE-2026-20833), the Active Directory connection must
  use AES-256 [ENCR].
- **Record exceptions to
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md)** for any NFSv3 volume,
  any NFS data path without `krb5p`, any plain-text LDAP path, and the weak
  authentication types that cannot be disabled on the service side.

Customer-managed keys [CMK]:

- need an RSA key, a vault with soft delete and purge protection, a vault private
  endpoint in the volume's virtual network but a different subnet, Standard
  network features, and get (read), encrypt and decrypt permissions on the key;
- need the security group on the volume's delegated subnet to allow incoming
  traffic from the NetApp storage VM;
- a system-assigned identity needs the vault access policy model; in the portal,
  a vault using Azure RBAC needs a user-assigned identity;
- a vault with public access disabled needs the trusted Microsoft services
  bypass;
- Microsoft says not to change the underlying vault or private endpoint after
  creation.

If the vault becomes inaccessible, access is restored through a support ticket
[CMK].

**Recommended:** use a user-assigned identity with an RBAC vault, consistent with
the [private Key Vault pattern](../../patterns/security/private-key-vault.md),
and record the bypass as that pattern requires.

### Protection and recovery

Snapshots and backup:

- Snapshots are part of the volume and deleting one cannot be undone.
  Application consistency needs extra steps [SNAP].
- Vault backups survive volume deletion and are held in zone-redundant storage
  [SNAP].
- A backup vault is required, and restoring a volume creates a new volume in the
  same region. **Do not plan on vault backup for regional recovery** [BKUP].
  **Microsoft recommends** one vault [BKUP].
- **Single-file restore is different:** it writes into an existing volume, by
  default the original, and overwrites [SFR]. Choose the destination
  deliberately.
- With backup enabled, you can revert only to snapshots newer than the latest
  backup snapshot; with replication, only newer than the latest replication
  snapshot [REVERT].
- A short-term clone converts to a regular volume after 32 days, which affects
  cost [SNAP].

Zones and regions [REL]:

- Placement is zonal, with no platform replication between volumes. Zone
  capacity is not guaranteed, and zone placement is not proximity placement
  [REL], [AZ].
- Replication runs every 10 minutes, hourly or daily; 10 minutes is not offered
  for large volumes. Typical RPO is:

| Schedule | Cross-zone | Cross-region |
| --- | --- | --- |
| 10 minutes | 20 minutes | Under 20 minutes |
| Hourly | 2 hours | Under 2 hours |
| Daily | Under 48 hours | Under 48 hours |

- Failover is manual: break peering, mount the destination and redirect clients.
  Failback needs a resync. Suspend the backup policy before a reverse resync
  [REPL].
- Cross-region targets are preselected pairs. Cross-subscription replication
  works only within one Microsoft Entra tenant.

Replication constraints [REPL]: the destination is read-only; SMB needs Active
Directory in both places; cascading and fan-in are not supported; a source over
95% full risks failure; and a volume with an active backup policy cannot be the
destination of a reverse resync.

Custom or Contributor roles may need `Microsoft.NetApp/locations/*` to manage
zones in the Azure portal [AZ].

An April 2026 preview enables backup by default for new volumes, with an opt-out
[NEW]. It needs feature registration [CREATEV]. **Inference:** it would add cost and apply the revert and replication
limits above. Choose the backup setting explicitly.

### Cool access

Available on all four service levels, with a coolness period of 2 to 183 days
(default 31). Cool blocks move to an Azure storage account; metadata stays hot.
With automatic QoS on Premium or Ultra and more than 100 GiB of cool data, the
throughput limit for cool data falls to 16 MiB/s per cool TiB. Pools that had
cool access enabled before this behaviour was introduced keep fixed quotas
instead: 36 MiB/s per TiB for Premium and 68 MiB/s per TiB for Ultra [COOL].

### Monitoring and alerts

- Sources are the activity log, file access logs (SMB, NFSv4.1 and dual
  protocol), metrics and Service Health [MONI], [WAF].
- Watch `Percentage Volume Consumed Size` (includes snapshots) and
  `Volume Inodes Percentage`. `Throughput limit reached` equal to 1 means
  throttling [METR].
- Replication health and lag metrics are populated on the destination volume,
  not the source [METR].
- For `Is Volume Backup Suspended`, 1 means **not** suspended [METR].
- Latency metrics exclude network latency, and values are five-minute averages
  [METR].
- **Microsoft recommends** alerting on replication lag above your threshold
  [REL]. Thresholds are adopter inputs.

### Cost

Billing is for provisioned capacity and throughput, metered hourly on pool size,
not for data stored [COST]. Also count Flexible throughput above 128 MiB/s,
snapshots within volume quota, backup capacity and restores, global peering, and
cool capacity and transfer [COST], [BKUP], [NET], [COOL]. One and three year
reservations exist [WAF] but do not cover cool access [COST].

Cross-zone replication is charged on the destination's provisioned pool size and
tier, with no extra replication charge [REL]. Cross-region replication has two
charges: the destination volume's pool is billed at its normal rate, and data
transferred between regions is metered [COST], [REL]. Prices were not checked.

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Account, pools and volumes | File service; NF-REQ-001, 004 | NFS, SMB, management API | Platform owner; no component |
| Delegated subnet and routes | Client path; NF-REQ-002 | Virtual network | Network owner; unverified |
| Active Directory, LDAP, DNS | Authentication and mapping; NF-REQ-001, 002 | AD connection | Directory owner; unverified |
| Snapshots, backup, replication | Recovery; NF-REQ-003 | Policies and vault | Platform and data owners; unverified |
| Metrics, logs and alerts | Detection; NF-REQ-005 | Azure Monitor | Operations owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, state | Enterprise supplies scope; platform requests quota | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Directory connection, groups, management roles | Directory team operates; consumers manage file permissions | Untested |
| Networking | Delegated subnet, peering, DNS, routes | Network owner supplies; consumers state client networks | Untested |
| Governance | Policy, tags, protocol exceptions | Governance and security owners decide | No assignment |
| Monitoring | Alerts, logs, incident routing | Operations supplies; consumers respond to data faults | [Central monitoring](../../patterns/management/central-monitoring.md) maps no NetApp alerts |

## Security and threat model

Assets are file data, snapshots and backups, the directory connection account,
export policies and ACLs, encryption keys and management roles. Trust boundaries
are client to volume, service to directory and operator to control plane. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| NF-T1: wrong identity mapping or export rules expose data | NF-REQ-002, GR-001, GR-002 | NF-D1; security and consumer owners | Allowed and denied tests per protocol missing | Acceptance TBD |
| NF-T2: deletion, revert or ransomware destroys data | NF-REQ-003 | NF-D3, resource locks, restricted roles; data owner | Restore test missing | Changes since the last copy are lost; acceptance TBD |
| NF-T3: data is read in transit | NF-REQ-002, GR-002 | NF-D2; security owner | Protocol setting review missing | NFSv3 and non-`krb5p` paths; acceptance TBD |
| NF-T4: key vault or directory loss stops access | NF-REQ-003 | NF-D6, vault change control; platform and directory owners | Dependency failure test missing | Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network](#network) | NF-REQ-002 | Confirm subnet delegation support |
| [Private Key Vault](../../patterns/security/private-key-vault.md) | [Encryption](#encryption) | NF-REQ-002 | Only with customer keys; trusted-services bypass needed |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | NF-REQ-005 | NetApp alerts not mapped |
| No NetApp Files pattern exists | Pools, volumes, protection | NF-REQ-001 to 006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes a service guide for Azure NetApp Files [WAF]. **Microsoft
recommends**, among other things, Standard network features, a sized subnet,
snapshots with backup and replication, file access logs, resource locks, custom
roles, export policies, SMB3 encryption, NFSv4.1 Kerberos, LDAP over TLS, AES and
double encryption. SMB continuous availability applies only to specific
applications [REL]. The guide lists built-in policies for SMB3 encryption,
NFSv4.1 Kerberos and avoiding NFSv3 volumes [WAF]. LDAP over TLS must not be
enabled with Microsoft Entra Domain Services [AD].

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | NF-REQ-003, NF-D3, D5 | Layered protection, manual failover plan, clients tolerant of maintenance pauses of up to 30 to 45 seconds [REL] | Objectives missing |
| Security | NF-REQ-002, NF-D2, D6 | Encrypted protocols, export rules, locks | NFSv3 exception; no threat model |
| Cost Optimization | NF-REQ-004, NF-D4 | Right-size pools; assess reservations and cool access | Shared chargeback unagreed |
| Operational Excellence | NF-REQ-005, NF-D7 | Alerts, reviewed plans, change control for the directory connection | No runbooks |
| Performance Efficiency | NF-REQ-004, NF-D4 | Match service level and QoS to measured load | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check quota and address space; create volume, policies, protection and alerts | Supply workload profile and identity mapping; test mounts | No runbook |
| Operations | Watch capacity, throttling and protection; test replicas from snapshots [REL] | Report application impact; verify restored data | Thresholds TBD |
| Change and transition | Treat directory connection changes as disruptive | Test client behaviour and cutover | No migration plan |
| Exceptions and deprecation | Review protocol exceptions and Basic network feature volumes | Accept risk through the accountable authority | None approved |
| Offboarding | Delete replication before the volume [DEL], [REPL]; retain backups as agreed | Authorise deletion | Evidence TBD |

## Deployment and guardrails

This repository has no NetApp Files module, pattern, deployment root or
Terragrunt unit.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| NF-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | None for NetApp Files | Delegated subnet rules and export policy checks; network and policy owners |
| NF-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None for NetApp Files | Protocol and encryption checks; security and policy owners |
| NF-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for NetApp Files | Tag values and controls; governance owner |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Protocols, permanent choices, recovery, exceptions and threat model | Architecture, security, directory and operations; open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised mount, denial, restore and failover tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm region features, quota, subnet size and owners.
- [ ] Review every permanent setting before creation.
- [ ] Confirm plans never replace a volume; check the declared zone.
- [ ] Test allowed and denied access and encryption per protocol.
- [ ] Restore a backup and fail over and back a replica.
- [ ] Trigger capacity and protection alerts.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| NF-OPEN-001 | NF-REQ-001 to 003, NF-D1 to D3 | Protocol, permission and recovery behaviour sourced but not tested | Network, identity and data owners | Open |
| NF-OPEN-002 | NF-REQ-006 | No deployment component or policy coverage | Engineering owner | Open |
| NF-OPEN-003 | NF-REQ-001 to 006 | Targets, owners and register entry missing | Architecture and repository owners | Open |
| NF-OPEN-004 | NF-T1 to T4 | No threat model, exceptions or risk acceptance | Security owner | Open |
| NF-OPEN-005 | NF-REQ-003 | No restore or failover exercise | Operations owner | Open |
| NF-OPEN-006 | NF-D4 | Elastic service level and newer features not assessed; page conflicts unresolved | Architecture and evidence-verifier roles | Open |

Region-by-region feature availability, SLA, prices and Terraform provider
support were not checked.

## Related artefacts and sources

- Reference architectures: [Azure Files](azure-files-platform.md),
  [shared baseline](selection-platform-common.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [private Key Vault](../../patterns/security/private-key-vault.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide: none identified in this repository.

Microsoft Learn sources, checked 2026-12-08:

- [INTRO] — [Introduction](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-introduction)
- [SL] — [Service levels](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-service-levels)
- [LIM] — [Resource limits](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-resource-limits)
- [NET] — [Network topologies](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-network-topologies)
- [SUB] — [Delegate a subnet](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-delegate-subnet)
- [HIER] — [Storage hierarchy](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-understand-storage-hierarchy)
- [POOL] — [Create a capacity pool](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-set-up-capacity-pool)
- [NEW] — [What's new](https://learn.microsoft.com/en-us/azure/azure-netapp-files/whats-new)
- [BKUP] — [Backup introduction](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-introduction)
- [SNAP] — [Snapshots introduction](https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-introduction)
- [REVERT] — [Revert a volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-revert-volume)
- [SFR] — [Restore a single file from backup](https://learn.microsoft.com/en-us/azure/azure-netapp-files/restore-single-file-backup)
- [CREATEV] — [Create a volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-create-volumes)
- [DEL] — [Delete a volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/volume-delete)
- [REPL] — [Replication requirements](https://learn.microsoft.com/en-us/azure/azure-netapp-files/replication-requirements)
- [AZ] — [Availability zone volume placement](https://learn.microsoft.com/en-us/azure/azure-netapp-files/manage-availability-zone-volume-placement)
- [ENCR] — [Data encryption](https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-data-encryption)
- [CMK] — [Customer-managed keys](https://learn.microsoft.com/en-us/azure/azure-netapp-files/configure-customer-managed-keys)
- [KRB] — [Kerberos encryption](https://learn.microsoft.com/en-us/azure/azure-netapp-files/configure-kerberos-encryption)
- [AD] — [Active Directory connections](https://learn.microsoft.com/en-us/azure/azure-netapp-files/create-active-directory-connections)
- [DUAL] — [Dual-protocol permission behaviours](https://learn.microsoft.com/en-us/azure/azure-netapp-files/dual-protocol-permission-behaviors)
- [COOL] — [Cool access](https://learn.microsoft.com/en-us/azure/azure-netapp-files/cool-access-introduction)
- [METR] — [Metrics](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-metrics)
- [MONI] — [Monitor Azure NetApp Files](https://learn.microsoft.com/en-us/azure/azure-netapp-files/monitor-azure-netapp-files)
- [COST] — [Cost model](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-cost-model)
- [REL] — [Reliability in Azure NetApp Files](https://learn.microsoft.com/en-us/azure/reliability/reliability-netapp-files)
- [WAF] — [Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-netapp-files)
