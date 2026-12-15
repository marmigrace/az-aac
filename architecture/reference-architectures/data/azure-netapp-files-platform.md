---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure NetApp Files platform reference architecture

This design is for teams that plan to run Azure NetApp Files as a shared file
platform. It is a draft that has not been deployed or tested. Use it if you need
more than a general file share gives: see [Applicability](#applicability).

1. Read [data loss and irreversible choices](#data-loss-and-irreversible-choices).
2. Make [decisions NF-D1 to NF-D9](#variants-and-key-decisions).
3. Follow the [first deployment](#first-deployment) steps.

## Terraform coverage

The [module](../../../infra/terraform/modules/data/netapp-files/README.md) and [example](../../../infra/terraform/examples/netapp-files/README.md) include an optional `volume_profile` input. Create an account and pool first. After the directory owner prepares Kerberos, add NFSv4.1 volumes, restricted exports and daily vaulted backups. Check subnet delegation, mount permissions and a restore before use.

The profile covers one configuration. The service owner still needs to verify the deployed controls and recovery steps.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.3, replaces 0.2 |
| Domain | Data, with networking, identity, security and management dependencies |
| Owner | File platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-12. Checked delegated networking, backup and failback constraints. No live service test or formal approval. |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [INTRO] link to the pages listed under
[sources](#related-artefacts-and-sources).

## Problem

Some applications need file storage with more throughput or lower latency than
a general file share gives. Others need NFS and SMB access to the same data. A
shared file platform concentrates data and identity dependencies. Several of its
settings cannot be changed after creation.

NFS (Network File System) and SMB (Server Message Block) are file protocols.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| High-performance or dual-protocol file storage | NF-SRC-003, [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md) | Selection request, not an approved requirements record |
| Irreversible settings and destructive operations | [DEL], [REVERT], [POOL] | Product behaviour |
| Controlled network paths | GR-001 | Repository guardrail |
| Encryption and identity | GR-002 | Repository guardrail |
| Cost metadata | GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- performance is provisioned and measured per volume
- clients keep NFS or SMB interfaces
- snapshots, backup and replication are planned per failure scenario.

## Scope

### Applicability

Azure NetApp Files is a Microsoft file storage service offering SMB, NFS and an
object REST API. It is used for file sharing, home directories, databases and
high-performance computing [INTRO].

This repository's
[storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md)
chooses it in these cases:

- high throughput and low latency
- migration from an on-premises NetApp system
- SMB and NFS access to the same data.

Otherwise it starts with [Azure Files](azure-files-platform.md). That is a
repository choice. No Microsoft statement of when not to use the service was
checked.

The service does not provide internet access and supports IPv4 only [NET].

Region, service level, capacity, protocols, targets and owners are adopter
inputs.

### Inclusions

NetApp accounts, capacity pools, volumes, delegated subnets, protocols,
directory integration, encryption, snapshots, backup, replication, monitoring
and operating boundaries.

### Exclusions

Application and database design, data migration and Active Directory design.
The object REST API, cache volumes and Microsoft Entra Kerberos authentication
for SMB (preview since September 2026) are not assessed [NEW], [ENTRA].

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Policy controls and remaining volume profiles (candidate account/pool module exists) | NF-OPEN-002 | Engineering role, TBD |
| Targets and owner assignments (standard and resource-coverage entries exist) | NF-OPEN-003 | Architecture role, TBD |
| Threat model | NF-REQ-002, NF-OPEN-004 | Security role, TBD |
| Failover and restore exercises | NF-REQ-003, NF-OPEN-005 | Operations role, TBD |
| Assess elastic and zone-redundant service level, cool access, object API, ransomware protection and Microsoft Entra Kerberos (preview) | NF-OPEN-006 | Architecture role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Applications mount volumes with NFSv3, NFSv4.1, SMB 3.0 or 3.1.1, or dual protocol (NFS and SMB on one volume) [INTRO]. Another page says SMB 2.1 and 3.1 [PROTO]. Eligible consumers TBD. | Platform and consumer owners. Agreement unverified. |
| Variants and prerequisites | Delegated subnet. Active Directory for SMB, NFSv4.1 Kerberos and dual protocol [AD], apart from the unassessed preview above. Consumers supply protocol, identity mapping, capacity, throughput, classification and recovery needs. | Platform owner. Inputs unverified. |
| Service expectations | Availability, support hours, RPO (recovery point objective) and RTO (recovery time objective) TBD. No commitment. | Platform owner. Agreement unverified. |
| Ownership and boundaries | Platform operates accounts, pools, volumes, protection and alerts. Consumers own file permissions, application consistency and recovery acceptance. Directory team owns Active Directory. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. Each
refines the [shared baseline](selection-platform-common.md) requirement shown.
Use the [NetApp Files standard](../../standards/netapp-files.md) for the provisioning requirements.

| Source ID | Source | Verification status |
| --- | --- | --- |
| NF-SRC-001 | Service introduction, [INTRO] | Read 2026-12-08. Check not recorded |
| NF-SRC-002 | Dual-protocol permissions, [DUAL] | Read 2026-12-08. Check not recorded |
| NF-SRC-003 | [Shared baseline](selection-platform-common.md), S-REQ-001 to S-REQ-006 | Selection request, not a signed requirements record |
| NF-SRC-004 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here |
| NF-SRC-005 | Other Microsoft Learn pages listed under sources | Read 2026-12-08. Check not recorded. Not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| NF-REQ-001 | Offer file protocols that actual clients can use (S-REQ-001, NF-SRC-001, 002) | Mount and permission tests per protocol | NF-D1 | Client test missing |
| NF-REQ-002 | Limit access and network paths, and encrypt (S-REQ-002, NF-SRC-004) | Allowed and denied access tested | NF-D2, D6, D8, D9 | Access tests missing |
| NF-REQ-003 | Recover after deletion, corruption, zone or region loss (S-REQ-003) | RPO, RTO and retention TBD | NF-D3, D5 | Restore exercise missing |
| NF-REQ-004 | Meet capacity and performance needs and attribute cost (S-REQ-004, NF-SRC-004) | Workload profile and GR-003 values TBD | NF-D4, D8 | Load test missing |
| NF-REQ-005 | Detect capacity, throttling and protection failures (S-REQ-005) | Thresholds and response times TBD | NF-D7 | Alert test missing |
| NF-REQ-006 | Trace implementation and controls before promotion (S-REQ-006) | Component, controls and tests at a recorded revision | [Deployment](#deployment-and-guardrails) | Candidate component exists. Live verification remains open |

## Diagrams

These design examples show proposed paths. Solid arrows show the main
relationships. Dashed arrows show optional choices. The adopting team
assigns ownership. Version 0.3, 12 December 2026. See the
[decisions](#variants-and-key-decisions) and
[ADR (architecture decision record) catalogue](../../standards/decisions/README.md).

### Context and logical view

The management path controls capacity. The file protocol and permissions control access to data.
[Source](../../diagrams/netapp-files-platform-logical.mmd).

```mermaid
flowchart TB
  operator["Platform operator"] -->|"Azure role assignment permits management"| account["NetApp account"]
  account -->|"Contains"| pool["Capacity pool"]
  pool -->|"Allocates capacity"| vol["Volume"]
  client["Authorised client"] -->|"NFS or SMB"| vol
  vol -->|"Capture changes"| snap["Volume snapshots"]
  snap -->|"Back up"| backup["Regional backup vault"]
  vol -.->|"Asynchronous replication"| replica["Replica volume"]
```

Clients mount volumes that sit in a capacity pool under a
NetApp account. Operators manage resources through Azure role-based access
control (RBAC), which is separate from file permissions. Snapshots stay with the
volume. Backups and replicas are separate copies.

### Deployment view

Clients use a delegated subnet address. The optional replica needs its own network and capacity.
[Source](../../diagrams/netapp-files-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph primary["Primary region"]
    subgraph vnet["Client virtual network"]
      host["Application host"]
      subgraph subnet["Delegated subnet"]
        endpoint["Volume mount address"]
      end
    end
    source["Source volume"]
    vault["Backup vault"]
    host -->|"NFS or SMB"| endpoint
    endpoint -->|"File access"| source
    source -->|"Regional backup"| vault
  end
  subgraph other["Optional recovery region"]
    replica["Destination volume"]
    client["Recovery host"]
    client -->|"Mount after failover"| remote["Mount address in delegated subnet"]
    remote -->|"File access"| replica
  end
  source -.->|"Replicate changes"| replica
```

Volume endpoints take addresses from a delegated subnet.
Replicas are optional volumes in another zone or region. Cross-zone replication
needs the source volume to be in a zone [AZ]. The backup vault is regional.

For cross-region replication, the remote region needs a NetApp account [REPL].
**Inference:** it also needs its own network and capacity pool for the
destination volume. For SMB, dual protocol and Kerberos volumes, it also needs
domain controllers, DNS and an Active Directory connection on that account
[ADS].

## Variants and key decisions

The approver of every decision is an adopter input.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NF-D1 | NF-REQ-001 | Choose one protocol per volume unless clients must share data. For dual protocol, fix the security style (UNIX or NTFS permissions) and identity mapping first. Dual protocol adds directory dependencies. | Recommended. [DUAL], [AD] | TBD |
| NF-D2 | NF-REQ-002 | Encrypt in transit: SMB3 encryption, or NFSv4.1 with `krb5p`. Treat NFSv3 as an exception. Where LDAP is used with Active Directory Domain Services (AD DS), enable LDAP over TLS. Do not enable it with Microsoft Entra Domain Services. Encryption may cost performance (unmeasured) and Kerberos adds DNS and directory work. | Recommended. [ENCR], [KRB], GR-002 | TBD |
| NF-D3 | NF-REQ-003 | Combine snapshots, vaulted backup and replication. None covers every failure. Each adds cost and restricts some operations. | Recommended, following [WAF]. [BKUP], [REL] | TBD |
| NF-D4 | NF-REQ-004 | Size pools from measured capacity and throughput. Start with [automatic QoS](#hierarchy-service-levels-and-limits) on the lowest of Standard, Premium or Ultra that meets the load. Know which choices are [permanent](#data-loss-and-irreversible-choices). Cost follows what is provisioned. | Recommended. [SL], [POOL], [COST] | TBD |
| NF-D5 | NF-REQ-003 | Use zone placement only where zone resilience is required, with the zone declared from creation and replacement blocked. Microsoft advises against zones for Terraform-managed volumes, so record this deviation. | Recommended. [AZ], [REL] | TBD |
| NF-D6 | NF-REQ-002 | Use platform-managed keys unless a documented requirement needs customer-managed keys. Customer keys make data access depend on Key Vault. | Recommended. [CMK], GR-002 | TBD |
| NF-D7 | NF-REQ-005 | Alert on capacity, inodes, throttling, replication health and backup state for every volume, and on [risky management changes](#monitoring-and-alerts). Volumes do not grow by themselves. | Recommended. [METR] | TBD |
| NF-D8 | NF-REQ-002, 004 | Set the [sharing boundary](#sharing-and-tenancy) before onboarding a second consumer. More sharing lowers duplication but spreads faults and access. | Recommended. [AD], [POOL], [SUB] | TBD |
| NF-D9 | NF-REQ-002 | Use single encryption by default. Use double encryption for sensitive data [WAF]. It is permanent, needs Standard network features and is not offered with Flexible. It is limited to listed regions and might cost 1-2% performance, depending on the workload [DENC]. Price not checked. | Recommended. [POOL], [DENC] | TBD |

For NF-D3: vault backup protects volumes of at most 100 TiB [LIM]. Confirm that
each large volume is eligible. Above the limit, plan another recovery copy.

No ADR records a NetApp Files decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Azure Files | NF-REQ-001 | Requirements are within its capabilities | Selection guide default. See [Azure Files](azure-files-platform.md). |
| Single volume | NF-REQ-003, NF-D5 | Loss of a zone is tolerable | **Microsoft states** a single-zone deployment is not enough for high reliability [REL]. |
| Cross-zone replication | NF-REQ-003, NF-D5 | Zone resilience in one region | Second volume and pool. Manual failover [REL]. |
| Cross-region replication, alone or with cross-zone | NF-REQ-003 | Regional recovery | Fixed target pairs. Manual failover [REL]. |
| Cool access | NF-REQ-004, NF-D4 | Data rarely read | Lower capacity cost with transfer charges and possible throughput limits [COOL]. |
| Elastic or zone-redundant service level | NF-REQ-003 | Not offered here | Status, limits and protocols unverified. **Conflict:** [POOL] and [HIER] disagree on its QoS type. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Data loss and irreversible choices

Read these before creating any volume.

- **Deleting a volume with no backup and no replica is unrecoverable.** Its
  snapshots are deleted with it [DEL].
- **Reverting a volume to a snapshot destroys newer data and newer snapshots.**
  It cannot be undone [REVERT].
- **A reverse resync overwrites data on the volume that receives it.** From the
  replica to the source, it replaces source data newer than the last common
  snapshot [DR]. **Inference:** when you resume source-to-replica replication,
  it likewise overwrites newer replica data. Follow the
  [failback steps](#failover-and-failback).
- **A Terraform change can destroy a zonal volume.** Adding the `zone` property
  after creation with a mismatched value can cause loss of data or of the
  volume. Microsoft does not recommend zones for Terraform-managed volumes, and
  requires the property if you use them. **Microsoft recommends**
  `prevent_destroy` [AZ]. **Recommended:** also review plans for replacement.
- **A single-file restore can overwrite live data.** It writes into an existing
  volume and replaces a file with the same path and name [SNAP], [SFR].
- **Deleted backups and snapshots cannot be recovered** [BKDEL], [SNAP].
- **Losing access to a customer-managed key vault stops reads and writes**
  [CMK].
- **A full volume can stop writes and cause backups to fail** [BKREQ].
  Monitor quota and backup status together. Reserve room for changed data
  and confirm a successful backup after increasing a volume quota.

| Fixed once chosen | Consequence |
| --- | --- |
| Manual QoS on a pool | Cannot change back [POOL] |
| Single or double encryption | Cannot change. Double needs Standard network features [POOL] |
| Flexible service level | Existing pools cannot convert, volumes cannot move in or out, and only single encryption is offered [POOL] |
| Availability zone | Cannot be changed or disabled [REL] |
| Dual-protocol security style (UNIX or NTFS) | Cannot be changed [DUAL] |
| Kerberos on a volume | Enablement cannot be changed after creation. The security method (`krb5`, `krb5i`, `krb5p`) can be changed in the export policy [KRB] |
| Customer-managed keys | Cannot revert to platform keys [CMK] |
| Delegated subnet mask | Cannot be altered [SUB] |
| Subscription | Resources cannot be migrated to another [HIER] |

**Conflict:** the Well-Architected guide advises moving a volume into a Flexible
pool [WAF], but [POOL] says that is not possible. Plan for no move.

### First deployment

**Recommended** order. No part of it has been tested. Role names are generic,
and the adopter names the people.

1. Platform owner: record the inputs, owners and decisions NF-D1 to NF-D9.
   Check: each decision has a named approver.
2. Platform engineer: register the `Microsoft.NetApp` resource provider [REG].
   Check: the subscription shows it as registered.
3. Platform owner: request regional capacity quota above the 100 TiB default if
   needed [LIM]. Check: the quota covers the planned pools.
4. Network team: create the delegated subnet and its security group rules
   [SUB]. See [Network](#network). Check: the subnet shows delegation to
   `Microsoft.NetApp/volumes`.
5. Platform engineer: create the NetApp account in the target region [ACC].
   Check: the account appears in that region.
6. Directory team, for SMB, dual protocol or Kerberos: prepare the account,
   organisational unit (OU), DNS and AES, then create the Active Directory
   connection [AD], [ADS]. Check: the connection is listed on the account.
7. Security team, only for customer-managed keys: prepare the vault, key,
   identity and private endpoint [CMK]. Check: the account's encryption page
   shows the key.
8. Platform engineer: create the capacity pool with the chosen service level,
   QoS and encryption type [POOL]. Check: the pool page shows those values.
9. Platform engineer: create the volume [CREATEV]. Set zone, Kerberos, security
   style and backup setting deliberately, and replace the default export rule.
   Check: an allowed client mounts and a denied client cannot.
10. Operations: configure snapshot and backup policies and any replication
    [BKCFG], [REPL]. Check: a backup completes and replication is healthy.
11. Operations: add alerts, file access logs and delete locks. Check: a test
    alert reaches its owner.
12. Data owner: run the [validation checklist](#validation-checklist). Check:
    restore and failover evidence is recorded.

### Sharing and tenancy

A trust boundary is a set of consumers who may share administrators, identity
and failure impact. **Recommended:** share only within one trust boundary.

| Boundary | What consumers inside it share | Separate it when |
| --- | --- | --- |
| NetApp account | One Active Directory connection [AD] and its customer-managed key setting [CMK] | Consumers need another domain, directory administrators or keys |
| Capacity pool | Service level, QoS type and encryption type [POOL], plus provisioned capacity and, with manual QoS, throughput [HIER] | Consumers need other settings, their own cost line or protection from noisy neighbours |
| Virtual network | One delegated subnet [SUB] and its security group | Consumers must not share a network boundary |

Separate pools make cost easier to allocate but can leave more unused
provisioned capacity. The approver is an adopter input.

### Hierarchy, service levels and limits

A NetApp account is regional. It holds capacity pools, each with one service
level, which hold volumes. A pool with volumes cannot be deleted [HIER].

QoS (quality of service) type sets how a pool gives throughput to volumes.

| QoS type | Behaviour | Choose when |
| --- | --- | --- |
| Automatic | Throughput follows the volume quota [SL]. Can later change to manual [POOL] | Default (**Recommended**) |
| Manual | You assign throughput per volume from the pool [HIER]. Permanent [POOL] | Measured throughput does not follow capacity, or you need Flexible |

| Service level | Throughput [SL] |
| --- | --- |
| Standard | 16 MiB/s per TiB |
| Premium | 64 MiB/s per TiB |
| Ultra | 128 MiB/s per TiB |
| Flexible | Minimum 128 MiB/s per pool, maximum 5 x 128 x pool TiB. New manual QoS pools only |

With automatic QoS, a 100 GiB Premium volume gets 6.25 MiB/s [SL].

| Item | Default limit [LIM] |
| --- | --- |
| Regional capacity per subscription | **100 TiB**, adjustable. Request more before deployment |
| Accounts per region per subscription, and volumes per subscription | 100 and 2,000 |
| Pools per account, and volumes per pool | 100 and 1,000 |
| Pool size | 1 TiB to 2,048 TiB. 4 TiB minimum unless all volumes use Standard network features |
| Regular volume | 50 GiB to 100 TiB |
| Large volume | 50 TiB to 1 PiB, 7.2 PiB on request, and up to 2,400 TiB in breakthrough mode |
| Maximum file | 64 TiB regular, 16 TiB large |
| Directory metadata | 320 MB, about 4 million files |
| Snapshots per volume | 255, not adjustable |
| Export policy rules per volume, and quota rules | 5 and 1,000 |
| Manual QoS throughput | 1 to 4,500 MiB/s regular, 12,800 MiB/s large |
| Backup | 100 TiB per protected volume, 2,000 backup volumes per subscription, 5 manual backups per volume per day |

Breakthrough mode is a large volume option for higher throughput, offered where
dedicated capacity is provisioned [NEW].

**Conflict:** other pages give different volume sizes. [HIER] starts large
volumes at 50 GiB, [COST] gives up to 2 PiB, and [INTRO] lists both 100 GiB and
50 GiB minimums. Design to [LIM] and confirm in the target region.

Volumes and pools can be resized without downtime, pools in 1 TiB steps
[INTRO], [COST]. A service level changes by moving the volume to another pool,
except with Flexible [POOL], [METR]. In Flexible pools, a throughput decrease
waits for a 24-hour cool-down [POOL].

### Network

- Volumes need a subnet delegated to `Microsoft.NetApp/volumes`. Only one
  delegated subnet is allowed per virtual network. With more, new volume
  creation fails [SUB].
- Usable addresses are 11 in a /28, 59 in a /26 and 251 in a /24.
  **Microsoft recommends** at least /25 for SAP and /26 otherwise [SUB], [NET].
- Standard network features are the set that supports the controls below. Since
  July 2026, only Standard is available for new or modified volumes. Existing
  Basic volumes continue to operate. Check network features before a change [NET].
- Standard features support network security groups (NSGs), user-defined
  routes, connectivity to private and service endpoints, global peering (charged),
  Virtual WAN and ExpressRoute FastPath. Standard V2 NAT Gateway is not
  supported [NET]. Use IPv4. Clients mount the volume at its delegated
  subnet address. Do not create a Private Link endpoint for the mount.
- Load balancers are not supported, nor are Azure policies or an NSG on the
  service network interface. A route's prefix must be equal to or more specific
  than the delegated subnet. Gateway-to-firewall routing needs a specific route
  to the volume address. Peering gives no transit routing [NET].
- **Conflict on peered address space:** [NET] says you must delete the peering
  before expanding it. The virtual network page says peered address spaces can
  change without downtime, followed by a peering sync [PEER]. Confirm with
  Microsoft before deleting any peering.
- **Recommended:** apply [GR-001](../../standards/all-resources/GR-001-network-isolation.md)
  with an NSG on the delegated subnet and clients, and export policies. Plan
  address space before peering.

**Recommended NSG rules.** Default NSG rules allow all inbound traffic from the
virtual network [NSG]. The `VirtualNetwork` service tag in that rule includes
peered virtual networks and connected on-premises address spaces [TAGS].

1. Allow inbound traffic from named client subnets to these ports.

   | Protocol | Ports |
   | --- | --- |
   | NFSv3 | 111, 635, 2049, 4045, 4046 and 4049 [PROTO] |
   | NFSv4.1 | 2049 (**Inference** from [PROTO]) |
   | SMB | TCP 445 (**Inference**, the cited page lists 445 for directory traffic [ADS]) |

2. With customer-managed keys, allow inbound traffic from the NetApp storage VM
   [CMK]. The pages read do not say how to find its address (NF-OPEN-007).
3. Add an explicit inbound deny after the allow rules.
4. Allow the service to reach DNS and domain controllers on the ports in [ADS],
   including DNS 53, Kerberos 88, LDAP 389, SMB 445 and kpasswd 464.
5. Test mounts, directory access and replication. These rules are untested.

**Recommended export policy baseline** for NFS and dual-protocol volumes:

- A new volume gets a rule that allows `0.0.0.0/0`, read and write, with root
  access on [PERM]. Replace it. Never leave `0.0.0.0/0`.
- Name the client subnets or addresses. The first matching rule wins [PERM].
- Turn root access off unless a documented need exists [PERM]. This option is
  not available for NFSv4.1 Kerberos volumes [EXP].
- Grant read only wherever clients do not write. Keep chown mode `Restricted`.
- **Inference** from [PROTO] and [PERM]: without Kerberos (`AUTH_SYS`), the
  client asserts the user identity. NFSv3 uses numeric IDs, which can make
  spoofing easier [PROTO]. The export policy and NSG are then the main barriers
  (**Inference**).
- For SMB, restrict share permissions too. By default `Everyone` has full
  control on the share [PERM].

### Identity, directory and permissions

Azure RBAC governs management. File access uses Active Directory or LDAP, export
policies and access control lists (ACLs) [INTRO].

- There is one Active Directory connection per NetApp account. Changing it
  disrupts client access, and some options cannot be changed [AD]. The shared
  directory option is superseded [AD].
- Deployment can fail or access can be refused unless [AD]:
  - DNS and an Active Directory site name are supplied
  - the administrator account is not a group managed service account, does not
    have DES set and has a password of at most 64 characters
  - AES-256 is enabled for Windows Server 2025 domain controllers
  - with LDAP signing, every domain controller has A and PTR records
  - LDAP over TLS is not enabled with Microsoft Entra Domain Services.
- A 10-second LDAP timeout can deny access. Renaming the SMB server prefix is
  disruptive [AD].
- In dual-protocol volumes, authentication fails if name mapping cannot be
  performed. NFS access to an NTFS-style volume has no default Windows user. SMB
  falls back to UID 65534. Mapping uses LDAP. The only local users are `root`
  and `nfsnobody`. POSIX ACLs are unsupported, so use NFSv4.x ACLs [DUAL].

**Recommended** for the connection account:

- Use a dedicated account, not a domain administrator.
- Delegate rights on one OU only. It must create computer accounts there. Some
  operations also need modify, delete and encryption type write permissions
  [AD]. If no OU is given, the service uses `CN=Computers` [AD].
- Control password changes and test them, because connection changes are
  disruptive.
- Review the backup policy, security privilege and administrators privilege user
  lists. Backup and administrator entries can override file ACLs. Domain admins
  are added to the administrators list automatically [AD].

### Encryption

- Data is encrypted at rest with FIPS 140-2 AES-256. Double encryption is
  optional [ENCR].
- SMB encryption is optional. When enforced, clients without SMB3 encryption are
  refused [ENCR].
- Kerberos for NFS needs NFSv4.1. `krb5` and `krb5i` do not encrypt data. Only
  `krb5p` does. No in-transit encryption for NFSv3 is documented [ENCR].
- Kerberos needs DNS A and PTR records for clients, the volume endpoint and
  domain controllers [KRB].
- **LDAP search and bind traffic is plain text by default.** With AD DS, enable
  LDAP over TLS (StartTLS on port 389). LDAPS is not supported. LDAP signing
  protects integrity only. Do not enable LDAP over TLS with Microsoft Entra
  Domain Services [ENCR], [AD].
- Replication uses TLS 1.2 [ENCR].
- Weaker authentication types (RC4, DES) cannot be disabled on the service side.
  The documented mitigation is to disable RC4 and DES on the domain controllers.
  AES must then be enabled in Azure NetApp Files. For the RC4 deprecation
  (CVE-2026-20833), the Active Directory connection must use AES-256 [ENCR].
- **Record exceptions to
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md)** for any NFSv3 volume,
  any NFS data path without `krb5p`, any plain-text LDAP path, and the weak
  authentication types that cannot be disabled on the service side.

**Move to AES in this order**, or authentication can fail [AD], [AES]:

1. In Active Directory Group Policy, allow AES-128 and AES-256 for the Azure
   NetApp Files computer object and the clients. Keep RC4 for the transition.
2. Run `gpupdate /force` on the domain controllers and clients, or wait for the
   policy to propagate. Continue only when the new settings are in effect.
3. Enable AES on the connection account (the Active Directory account that the
   connection uses), or it fails authentication. [AD] gives the PowerShell and
   the permissions needed to run it.
4. Enable AES on the Azure NetApp Files Active Directory connection.
5. Run `klist purge` (Windows) or `kdestroy` (Linux) on clients and
   reauthenticate, or wait for existing Kerberos tickets to expire. Tickets
   already issued with RC4 stay RC4. A ticket-granting ticket lasts about 10
   hours by default.
6. Test SMB and NFSv4.1 Kerberos clients. Continue only if they authenticate.
7. Disable RC4 in Group Policy and on the domain controllers. Run
   `gpupdate /force` on the domain controllers and clients, then test again.

**Conflict:** [AD] also says to enable DES in step 1, while [AES] says not to
enable DES. **Recommended:** do not enable it.

Customer-managed keys [CMK]:

- need an RSA key, a vault with soft delete and purge protection, a vault private
  endpoint in the volume's virtual network but a different subnet, Standard
  network features, and get (read), encrypt and decrypt permissions on the key
- need the security group on the volume's delegated subnet to allow incoming
  traffic from the NetApp storage VM
- need the vault access policy model for a system-assigned identity. In the
  portal, a vault using Azure RBAC needs a user-assigned identity
- need the trusted Microsoft services bypass when the vault has public access
  disabled.

Microsoft says not to change the underlying vault or private endpoint after
creation. If the vault becomes inaccessible, access is restored through a
support ticket [CMK].

**Recommended:** use a user-assigned identity with an RBAC vault, consistent with
the [private Key Vault pattern](../../patterns/security/private-key-vault.md),
and record the bypass as that pattern requires.

**Before adopting customer-managed keys**, GR-002 requires these duties to be
documented (**Recommended** content):

| Duty | What to record |
| --- | --- |
| Owner | A key owner role and a recovery owner role. Names are adopter inputs |
| Rotation | Rekey on the NetApp account to a different key in the same vault [CMK]. Automatic key version rotation is unverified |
| Availability | Vault in the account's region [CMKT]. Each replication region configures its own key [CMK] |
| Alerts | Key disabled, near expiry or deleted. Vault permission, network or private endpoint changed |
| Recovery | The volume procedure does not cover key or vault recovery. The key owner must document and rehearse restoration and the Microsoft support request. |

### Protection and recovery

Choose the recovery path according to whether the original volume is available.

![A snapshot can restore a file while the volume exists. A separate backup can restore data to a new volume for validation.](../../diagrams/netapp-restore.drawio.svg)

Restore a test file and a separate volume before setting a recovery target. Record elapsed time, restored permissions and application checks.

[Edit this design example in draw.io](../../diagrams/netapp-restore.drawio). Updated 12 December 2026.

Snapshots and backup:

- Snapshots are part of the volume and deleting one cannot be undone.
  Application consistency needs extra steps [SNAP].
- Vault backups survive volume deletion and are held in zone-redundant storage
  [SNAP]. West US is the exception, with locally redundant storage only [BKREQ].
- A backup vault is required, and restoring a volume creates a new volume in the
  same region. **Do not plan on vault backup for regional recovery** [BKUP].
  **Microsoft recommends** one vault [BKUP].
- **Single-file restore:** choose an existing, empty destination directory
  for a test restore. In the portal, the path cannot be blank. Entering
  `/` selects the original paths and can overwrite live files [SFR].
- Schedule backups on the source. A replication destination supports backup
  only from a manually created snapshot. Take it on the source, wait for
  replication and select the snapshot at the destination [BKREQ].
- Register for large volumes before using their backup capability [BKREQ].
  Backup deletion can block new backups until deletion finishes. Check the
  next recovery point after changing retention.
- With backup enabled, you can revert only to snapshots newer than the latest
  backup snapshot. With replication, only newer than the latest replication
  snapshot [REVERT].
- A short-term clone converts to a regular volume after 32 days, which affects
  cost [SNAP].

Zones and regions [REL]:

- Placement is zonal, with no platform replication between volumes. Zone
  capacity is not guaranteed, and zone placement is not proximity placement
  [REL], [AZ].
- Replication runs every 10 minutes, hourly or daily. 10 minutes is not offered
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

Replication constraints [REPL]: the destination is read-only. SMB needs Active
Directory in both places. Cascading and fan-in are not supported. A source over
95% full risks failure. A volume with an active backup policy cannot be the
destination of a reverse resync.

Custom or Contributor roles may need `Microsoft.NetApp/locations/*` to manage
zones in the Azure portal [AZ].

An April 2026 preview enables backup by default for new volumes, with an opt-out
[NEW]. It needs feature registration [CREATEV]. **Inference:** it would add cost
and apply the revert and replication limits above. Choose the backup setting
explicitly.

#### Restore a volume from backup

**Recommended:** the data owner authorises the restore.

1. Check that the target pool has enough unused capacity. The new quota must be
   at least 20% larger than the backup [RBK].
2. Restore the backup to a new volume in the same NetApp account. You cannot
   overwrite the existing volume. A large volume restores only to a large
   volume, and a regular volume only to a regular volume [RBK].
3. Wait for the restore to finish. The volume cannot be mounted before then
   [RBK].
4. Mount it and have the data owner verify files, permissions and application
   consistency. Success: **Originated from** names the backup and the owner
   accepts the data.

So a regular-volume backup larger than about 83.33 TiB cannot be restored to a
new volume. If backups approach this size, reduce data on the source volume or
plan migration to a large volume before you need to restore [RBK].

#### Failover and failback

These steps have not been tested. **Recommended:** the data owner and
operations lead authorise each direction change.

Failover [DR]:

1. Record the last replicated change and compare it with the agreed recovery
   point. Stop writes to the original volume or isolate the original clients.
   If you cannot prevent two active writers, stop and escalate.
2. On the destination volume, confirm Mirror State is `Mirrored` and
   Relationship Status is `Idle`. Do not break peering if it shows
   `Uninitialized` or `Transferring`.
3. Break the volume replication relationship on the destination. Leave
   virtual network peering in place.
4. Mount the destination and redirect clients. Verify authorised reads and
   writes, denied access and application consistency. Record elapsed time
   and actual data loss against both targets.

Failback [DR]:

1. Confirm which volume holds the good data. The reverse resync overwrites newer
   data on the original source.
2. Keep any newer source data you need: copy it to a separate volume first
   (**Recommended**).
3. Suspend the backup policy on the original source [REPL]. With
   cross-zone-region replication, break and delete the secondary relationship
   first [DR].
4. Select the original source and run **Reverse Resync**. Wait for `Mirrored`
   and `Idle`.
5. Stop clients writing to the replica. Wait for a transfer that completes after
   the stop (**Recommended**).
6. On the destination volume, confirm `Mirrored` and `Idle`, then break
   replication peering.
7. On the destination volume, run **Reverse Resync** to restore the original
   direction. It overwrites newer data on the replica (**Inference**).
8. Remount the source volume for clients. Resume the backup policy [REPL].
   Success: clients write to the source and replication is healthy.
9. With cross-zone-region replication, restore the secondary relationship:
   before deleting the secondary data protection volume, confirm the
   resource ID, preserve any unique data and get approval. Reconfigure
   replication [DR]. Verify both relationships and the next backup.

If the source volume did not survive, allow time for a full transfer to a
new source volume [DR]. Recheck network access and mount paths before use.

To test without breaking replication, create volumes from replicated snapshots,
run the application against them, then delete them. Replication baseline
snapshots cannot be used [DRT]. After a disaster recovery test, delete the
common snapshot manually [DR].

### Cool access

Available on all four service levels, with a coolness period of 2 to 183 days
(default 31). Cool blocks move to an Azure storage account. Metadata stays hot.
With automatic QoS on Premium or Ultra and more than 100 GiB of cool data, the
throughput limit for cool data falls to 16 MiB/s per cool TiB. Pools that had
cool access enabled before this behaviour was introduced keep fixed quotas
instead: 36 MiB/s per TiB for Premium and 68 MiB/s per TiB for Ultra [COOL].

### Monitoring and alerts

- Sources are the activity log, file access logs (SMB, NFSv4.1 and dual
  protocol), metrics and Service Health [MONI], [WAF].
- Watch `Percentage Volume Consumed Size` (includes snapshots) and
  `Volume Inodes Percentage`. Inodes limit how many files a volume can hold.
  `Throughput limit reached` equal to 1 means throttling [METR].
- Replication health and lag metrics are populated on the destination volume,
  not the source [METR].
- For `Is Volume Backup Suspended`, 1 means **not** suspended [METR].
- Latency metrics exclude network latency, and values are five-minute averages
  [METR].
- **Recommended:** alert on replication lag above your threshold. The service
  documents this alert as possible [REL]. Thresholds are adopter inputs.

**Recommended:** enable file access logs on sensitive volumes. NFSv3 is not
supported. Set ACLs or audit entries first. Logging is best-effort, with no
guarantee for audit or compliance. Deleting the diagnostic setting disables the
logs [FAL].

**Recommended:** raise activity log alerts for these changes [ROLES]:

- volume edits, including export policy changes
- volume revert, volume deletion and snapshot deletion
- backup deletion, and replication break, resync or deletion
- NetApp account changes, including the Active Directory connection and keys
- removal of resource locks.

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
| Account, pools and volumes | File service. NF-REQ-001, 004 | NFS, SMB, management API | Platform owner. Profile unverified |
| Delegated subnet and routes | Client path. NF-REQ-002 | Virtual network | Network owner. Unverified |
| Active Directory, LDAP, DNS | Authentication and mapping. NF-REQ-001, 002 | AD connection | Directory owner. Unverified |
| Snapshots, backup, replication | Recovery. NF-REQ-003 | Policies and vault | Platform and data owners. Unverified |
| Metrics, logs and alerts | Detection. NF-REQ-005 | Azure Monitor | Operations owner. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, state | Enterprise supplies scope. Platform requests quota | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates virtual networks and peerings. It does not deploy Azure NetApp Files. |
| Identity | Directory connection, groups, management roles | Directory team operates. Consumers manage file permissions | Untested |
| Networking | Delegated subnet, peering, DNS, routes | Network owner supplies. Consumers state client networks | Untested |
| Governance | Policy, tags, protocol exceptions | Governance and security owners decide | No assignment |
| Monitoring | Alerts, logs, incident routing | Operations supplies. Consumers respond to data faults | [Central monitoring](../../patterns/management/central-monitoring.md) maps no NetApp alerts |

## Security and threat model

Assets are file data, snapshots and backups, the directory connection account,
export policies and ACLs, encryption keys and management roles. Trust boundaries
are client to volume, service to directory and operator to control plane. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| NF-T1: wrong identity mapping or export rules expose data | NF-REQ-002, GR-001, GR-002 | NF-D1 and the export policy baseline. Security and consumer owners | Allowed and denied tests per protocol missing | Acceptance TBD |
| NF-T2: deletion, revert or ransomware destroys data | NF-REQ-003 | NF-D3, resource locks, restricted roles (see below). Data owner | Restore test missing | Changes since the last copy are lost. Acceptance TBD |
| NF-T3: data is read in transit | NF-REQ-002, GR-002 | NF-D2. Security owner | Protocol setting review missing | NFSv3 and non-`krb5p` paths. Acceptance TBD |
| NF-T4: key vault or directory loss stops access | NF-REQ-003 | NF-D6, vault change control. Platform and directory owners | Dependency failure test missing | Acceptance TBD |

What each NF-T2 control covers:

- A delete lock blocks deletion through Azure management. It does not block
  changes, and it does not apply to data written through file protocols [LOCK].
  **Inference:** it does not block a snapshot revert, and does not stop
  ransomware that writes over NFS or SMB.
- **Recommended:** use custom roles to limit
  `Microsoft.NetApp/netAppAccounts/capacityPools/volumes/revert/action`, volume,
  snapshot and backup deletion [ROLES]. Alert on each.
- Residual risk: an identity that can remove locks and delete backups can still
  destroy recovery copies. No immutability protection for backups was assessed.

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network](#network) | NF-REQ-002 | Confirm subnet delegation support |
| [Private Key Vault](../../patterns/security/private-key-vault.md) | [Encryption](#encryption) | NF-REQ-002 | Only with customer keys. Trusted-services bypass needed |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | NF-REQ-005 | NetApp alerts not mapped |
| [Candidate pattern](../../patterns/data/netappfiles-standard.md), guidance | Account and Premium pool, with optional NFSv4.1 volume profile | NF-REQ-001 to 006 | Candidate module, example and mock tests exist. Directory setup, policy controls and Azure proof remain open |

## Well-Architected Framework and evidence

Microsoft publishes a service guide for Azure NetApp Files [WAF]. **Microsoft
recommends**, among other things:

- Standard network features, a sized subnet and export policies
- snapshots with backup and replication
- file access logs, resource locks and custom roles
- SMB3 encryption, NFSv4.1 Kerberos, LDAP over TLS and AES
- double encryption for sensitive data.

LDAP over TLS must not be enabled with Microsoft Entra Domain Services [AD]. SMB
continuous availability applies only to specific applications [REL]. The guide
lists built-in policies for SMB3 encryption, NFSv4.1 Kerberos and avoiding NFSv3
volumes [WAF].

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | NF-REQ-003, NF-D3, D5 | Layered protection, manual failover plan, clients tolerant of maintenance pauses of up to 30 to 45 seconds [REL] | Record the last replicated change and time to resume writes. Targets remain open |
| Security | NF-REQ-002, NF-D2, D6, D8, D9 | Encrypted protocols, export rules, locks | NFSv3 exception. Threat model pending |
| Cost Optimization | NF-REQ-004, NF-D4 | Right-size pools. Assess reservations and cool access | Shared chargeback unagreed |
| Operational Excellence | NF-REQ-005, NF-D7 | Alerts, reviewed plans, change control for the directory connection | No operated runbooks |
| Performance Efficiency | NF-REQ-004, NF-D4 | Match service level and QoS to measured load | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check quota and address space. Create volume, policies, protection and alerts | Supply workload profile and identity mapping. Test mounts | [Candidate runbook](../../runbooks/netapp-files-operations.md), untested |
| Operations | Watch capacity, throttling and protection. Test replicas from snapshots [REL] | Report application impact. Verify restored data | Thresholds TBD |
| Change and transition | Treat directory connection changes as disruptive | Test client behaviour and cutover | No migration plan |
| Exceptions and deprecation | Review protocol exceptions and Basic network feature volumes | Accept risk through the accountable authority | None approved |
| Offboarding | Delete replication before the volume [DEL], [REPL]. Retain backups as agreed | Authorise deletion | Evidence TBD |

## Deployment and guardrails

The candidate [pattern](../../patterns/data/netappfiles-standard.md), [module](../../../infra/terraform/modules/data/netapp-files/README.md), [example](../../../infra/terraform/examples/netapp-files/README.md) and [runbook](../../runbooks/netapp-files-operations.md) exist. Their scope is described below.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| NF-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None for NetApp Files | Delegated subnet rules and export policy checks. Network and policy owners |
| NF-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None for NetApp Files | Protocol and encryption checks. Security and policy owners |
| NF-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for NetApp Files | Tag values and controls. Governance owner |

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

The current [pattern](../../patterns/data/netappfiles-standard.md), [module](../../../infra/terraform/modules/data/netapp-files/README.md), [example](../../../infra/terraform/examples/netapp-files/README.md) and [runbook](../../runbooks/netapp-files-operations.md) are scoped candidates. They create an account and Premium pool, and optionally add second-phase NFSv4.1 Kerberos privacy volumes with restricted exports and daily vaulted backups. Directory preparation and restored-file checks remain external.

The named `ANF_STD_007_privacy` assertion checks planned configuration. It does not establish effective access or recovery in Azure.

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
| Design | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Protocols, permanent choices, recovery, exceptions and threat model | Architecture, security, directory and operations. Open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised mount, denial, restore and failover tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm region features, quota, subnet size and owners.
- [ ] Review every permanent setting before creation.
- [ ] Confirm no export rule allows `0.0.0.0/0`.
- [ ] Confirm plans never replace a volume. Check the declared zone.
- [ ] Test allowed and denied access and encryption per protocol. Pass: only
      named clients and users succeed.
- [ ] Restore a backup. Pass: the data owner accepts it within the agreed RPO
      and RTO.
- [ ] Fail over and back a replica. Pass: clients write at each end in turn,
      replication returns to healthy and no accepted data is lost.
- [ ] Trigger capacity and protection alerts. Pass: the named owner receives
      each one.
- [x] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| NF-OPEN-001 | NF-REQ-001 to 003, NF-D1 to D3 | Protocol, permission and recovery behaviour sourced but not tested | Network, identity and data owners | Open |
| NF-OPEN-002 | NF-REQ-006 | Candidate component exists. Policy and live outcomes remain partial | Engineering owner | Open |
| NF-OPEN-003 | NF-REQ-001 to 006 | Targets and named owners missing (service standard and resource-coverage entries exist) | Architecture and repository owners | Open |
| NF-OPEN-004 | NF-T1 to T4 | Threat model pending, exceptions or risk acceptance | Security owner | Open |
| NF-OPEN-005 | NF-REQ-003 | No restore or failover exercise | Operations owner | Open |
| NF-OPEN-006 | NF-D4 | Elastic service level, newer features and Microsoft Entra Kerberos (preview, prerequisites not assessed) not assessed. Page conflicts unresolved | Architecture and evidence-verifier roles | Open |
| NF-OPEN-007 | NF-REQ-002, NF-D6 | NSG rules untested. Source of the NetApp storage VM address not found | Network owner | Open |

Region-by-region feature availability (other than the double encryption region
list), SLA, prices and Terraform provider support were not checked.

## Related artefacts and sources

- Reference architectures: [Azure Files](azure-files-platform.md),
  [shared baseline](selection-platform-common.md).
- Patterns: [NetApp Files](../../patterns/data/netappfiles-standard.md),
  [virtual network](../../patterns/networking/virtual-network.md),
  [private Key Vault](../../patterns/security/private-key-vault.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Standards for dependencies:
  [virtual network](../../standards/virtual-network.md),
  [Key Vault](../../standards/key-vault.md) and [NetApp Files](../../standards/netapp-files.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001 to GR-012 above and in the [coverage register](../../standards/all-resources/coverage.yaml).
- Service guide: none identified in this repository.

Microsoft Learn sources, read 2026-12-08. The check is not recorded in a claims
file:

- INTRO: [Introduction](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-introduction)
- SL: [Service levels](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-service-levels)
- LIM: [Resource limits](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-resource-limits)
- NET: [Network topologies](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-network-topologies)
- SUB: [Delegate a subnet](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-delegate-subnet)
- HIER: [Storage hierarchy](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-understand-storage-hierarchy)
- POOL: [Create a capacity pool](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-set-up-capacity-pool)
- NEW: [What's new](https://learn.microsoft.com/en-us/azure/azure-netapp-files/whats-new)
- BKUP: [Backup introduction](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-introduction)
- BKREQ: [Backup requirements](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-requirements-considerations)
- BKCFG: [Configure policy-based backups](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-configure-policy-based)
- BKDEL: [Delete backups](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-delete)
- RBK: [Restore a backup to a new volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-restore-new-volume)
- SNAP: [Snapshots introduction](https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-introduction)
- REVERT: [Revert a volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-revert-volume)
- SFR: [Restore a single file from backup](https://learn.microsoft.com/en-us/azure/azure-netapp-files/restore-single-file-backup)
- REG: [Register the NetApp resource provider](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-register)
- ACC: [Create a NetApp account](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-create-netapp-account)
- CREATEV: [Create a volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-create-volumes)
- DEL: [Delete a volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/volume-delete)
- REPL: [Replication requirements](https://learn.microsoft.com/en-us/azure/azure-netapp-files/replication-requirements)
- DR: [Manage disaster recovery](https://learn.microsoft.com/en-us/azure/azure-netapp-files/cross-region-replication-manage-disaster-recovery)
- DRT: [Test disaster recovery](https://learn.microsoft.com/en-us/azure/azure-netapp-files/test-disaster-recovery)
- AZ: [Availability zone volume placement](https://learn.microsoft.com/en-us/azure/azure-netapp-files/manage-availability-zone-volume-placement)
- ENCR: [Data encryption](https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-data-encryption)
- DENC: [Double encryption at rest](https://learn.microsoft.com/en-us/azure/azure-netapp-files/double-encryption-at-rest)
- CMK: [Customer-managed keys](https://learn.microsoft.com/en-us/azure/azure-netapp-files/configure-customer-managed-keys)
- CMKT: [Troubleshoot customer-managed keys](https://learn.microsoft.com/en-us/azure/azure-netapp-files/troubleshoot-customer-managed-keys)
- KRB: [Kerberos encryption](https://learn.microsoft.com/en-us/azure/azure-netapp-files/configure-kerberos-encryption)
- AD: [Active Directory connections](https://learn.microsoft.com/en-us/azure/azure-netapp-files/create-active-directory-connections)
- ADS: [Active Directory site design](https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-guidelines-active-directory-domain-service-site)
- AES: [Understand AES](https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-advanced-encryption-standard)
- ENTRA: [Microsoft Entra Kerberos (preview)](https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-entra-id)
- DUAL: [Dual-protocol permission behaviours](https://learn.microsoft.com/en-us/azure/azure-netapp-files/dual-protocol-permission-behaviors)
- EXP: [Configure an export policy](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-configure-export-policy)
- PERM: [NAS share permissions](https://learn.microsoft.com/en-us/azure/azure-netapp-files/network-attached-storage-permissions)
- PROTO: [NAS protocols](https://learn.microsoft.com/en-us/azure/azure-netapp-files/network-attached-storage-protocols)
- COOL: [Cool access](https://learn.microsoft.com/en-us/azure/azure-netapp-files/cool-access-introduction)
- METR: [Metrics](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-metrics)
- MONI: [Monitor Azure NetApp Files](https://learn.microsoft.com/en-us/azure/azure-netapp-files/monitor-azure-netapp-files)
- FAL: [File access logs](https://learn.microsoft.com/en-us/azure/azure-netapp-files/manage-file-access-logs)
- COST: [Cost model](https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-cost-model)
- REL: [Reliability in Azure NetApp Files](https://learn.microsoft.com/en-us/azure/reliability/reliability-netapp-files)
- WAF: [Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-netapp-files)
- NSG: [Network security groups](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview)
- TAGS: [Azure service tags](https://learn.microsoft.com/en-us/azure/virtual-network/service-tags-overview)
- PEER: [Update a peered address space](https://learn.microsoft.com/en-us/azure/virtual-network/update-virtual-network-peering-address-space)
- LOCK: [Lock Azure resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
- ROLES: [Azure permissions for storage](https://learn.microsoft.com/en-us/azure/role-based-access-control/permissions/storage)

[INTRO]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-introduction
[SL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-service-levels
[LIM]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-resource-limits
[NET]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-network-topologies
[SUB]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-delegate-subnet
[HIER]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-understand-storage-hierarchy
[POOL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-set-up-capacity-pool
[NEW]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/whats-new
[BKUP]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-introduction
[BKREQ]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-requirements-considerations
[BKCFG]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-configure-policy-based
[BKDEL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-delete
[RBK]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-restore-new-volume
[SNAP]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-introduction
[REVERT]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-revert-volume
[SFR]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/restore-single-file-backup
[REG]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-register
[ACC]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-create-netapp-account
[CREATEV]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-create-volumes
[DEL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/volume-delete
[REPL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/replication-requirements
[DR]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/cross-region-replication-manage-disaster-recovery
[DRT]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/test-disaster-recovery
[AZ]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/manage-availability-zone-volume-placement
[ENCR]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-data-encryption
[DENC]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/double-encryption-at-rest
[CMK]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/configure-customer-managed-keys
[CMKT]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/troubleshoot-customer-managed-keys
[KRB]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/configure-kerberos-encryption
[AD]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/create-active-directory-connections
[ADS]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-guidelines-active-directory-domain-service-site
[AES]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-advanced-encryption-standard
[ENTRA]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/understand-entra-id
[DUAL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/dual-protocol-permission-behaviors
[EXP]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-configure-export-policy
[PERM]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/network-attached-storage-permissions
[PROTO]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/network-attached-storage-protocols
[COOL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/cool-access-introduction
[METR]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-metrics
[MONI]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/monitor-azure-netapp-files
[FAL]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/manage-file-access-logs
[COST]: https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-cost-model
[REL]: https://learn.microsoft.com/en-us/azure/reliability/reliability-netapp-files
[WAF]: https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-netapp-files
[NSG]: https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview
[TAGS]: https://learn.microsoft.com/en-us/azure/virtual-network/service-tags-overview
[PEER]: https://learn.microsoft.com/en-us/azure/virtual-network/update-virtual-network-peering-address-space
[LOCK]: https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources
[ROLES]: https://learn.microsoft.com/en-us/azure/role-based-access-control/permissions/storage
