---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# SQL Server and Oracle Database on Azure VMs platform

## Terraform coverage

The [module](../../../infra/terraform/modules/data/database-engines-on-vms/README.md) and [example](../../../infra/terraform/examples/database-engines-on-vms/README.md) include an optional `host` input. Register an existing Windows SQL Server VM or build a private Linux host for SQL Server or Oracle. Use an approved image and SSH public key. The database owner installs the engine, confirms licensing and tests backup and restore.

The profile covers one configuration. The service owner still needs to verify the deployed controls and recovery steps.

## Document information

Design 0.1, 2026-12-08. Data domain, with compute, networking, security and
management dependencies.

This design covers how to run SQL Server or Oracle Database yourself on Azure
virtual machines (VMs). Use it if you must keep one of these engines and the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
sends you to a VM. You then run the operating system and the database engine.

It is a recommended database operating boundary. It is not a generic VM design,
a workload solution or an approval. The
[VM platform design](../compute/azure-virtual-machine-platform.md) describes
the compute dependency, not database operations or acceptance. The accountable
service owner, baseline and deployment are unverified.

The [example](../../../infra/terraform/examples/database-engines-on-vms/README.md) registers an existing Windows SQL VM or creates one private Linux host.
It installs no database engine, replication or backup. The database owner supplies and verifies those separately.

## What to do next

Follow these steps in order. [Roles](#roles) says what each role provides.

1. Consumer team and licence owner: collect written vendor certification,
   edition, version and licence evidence. Done when each item is on record.
2. Consumer team and database team: choose the engine and check
   [version support](#platform-architecture-and-decisions). Done when the
   version is supported, or SQL Server 2014 or 2016 has a funded Extended
   Security Updates plan. You must upgrade SQL Server 2012 and earlier.
3. Consumer team: state the recovery point objective (RPO, how much data you
   can lose) and recovery time objective (RTO, how long recovery can take).
   Database team: choose [high availability and backup](#availability-and-recovery-options).
4. Database team and compute team: size the VM and disks from measured
   workload. Licence owner confirms before any VM is added or resized.
5. Network team, security team and database team: design the network, access,
   encryption and backup protection. Done when every path and key has an owner.
6. Compute team and database team: build it, using
   [Microsoft deployment guidance](#build-guidance). Done when allowed
   connections work and denied connections fail.
7. Database team and data owner: restore the database on a clean host. Test
   failover if you have a standby. Done when the data owner accepts the result
   against the RPO and RTO.
8. Platform owner and the approvers in
   [operating model and gates](#operating-model-and-gates): accept the service.

**Before you build, know what can lose data:**

- Wrong disk caching, or database files on the temporary disk, can lose or
  corrupt data. See the [data-loss warning](#data-loss-warning-for-sql-server-on-azure-vms).
- A lost encryption certificate or key can make a database and its backups
  unreadable.
- A standby can replay an unwanted change. Keep an independent recovery point and test how to return to it.

## Business need, scope and service contract

The [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
(DBVM-SRC-001) sends you to these options:

- **SQL Server on Azure VMs**: a vendor certifies SQL Server but not SQL
  Managed Instance. It also applies where an existing SQL Server application
  needs features or job steps that fail testing on SQL Managed Instance.
- **Oracle on Azure VMs**: the vendor certifies Oracle only, or existing PL/SQL
  (Oracle's procedural language) has no funded rebuild.

The 2026-12-08 request (DBVM-SRC-002) selects both for coverage, not deployment
or exception acceptance. Application and data design remain with consumers.

If you need Oracle Real Application Clusters (RAC, several instances sharing
one database) or Exadata (Oracle's database hardware), get a separate review.
Oracle RAC is not certified or supported on Azure VMs, as stated for Oracle
Database Enterprise Edition in the
[Oracle VM reference architectures](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture).
RAC is supported on Exadata in Oracle AI Database@Azure, formerly Oracle
Database@Azure
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)).
See the [Oracle Database@Azure design](oracle-database-at-azure-platform.md).

| Element | Recommendation, dependencies and gap |
| --- | --- |
| Consumers and interfaces | Consumer teams request database instances on VMs, with administrative and SQL or Oracle client access. Engine, operating system (OS) and client versions, eligibility and interface contracts are unagreed. |
| Prerequisites | Consumer team supplies vendor certification, edition, version, extensions, workload and recovery profile, data classification and licence evidence. Database and compute teams verify supported VM, disk, region, OS and network combinations. |
| Expectations | Availability, RPO, RTO, support, capacity, retention and onboarding targets are unverified. No service commitment is made. |
| Ownership | See [roles](#roles). Microsoft supplies Azure infrastructure. Database vendor support and the split of escalations must be agreed. Exact hand-offs and support contracts are unverified. |

### Roles

The adopting organisation names the people. These splits are recommendations.

| Role | Provides or does |
| --- | --- |
| Consumer team | Certification, requirements, schema, data correctness, application jobs and recovery acceptance |
| Database team | Engine installation, patching, backup, high availability, monitoring, jobs, capacity and integrity |
| Compute team | VM, OS, disks, host operation and health |
| Network team | Network paths, name resolution and egress |
| Security team | Access, secrets, keys, audit and threat review |
| Licence owner | Licence position and contract terms |
| Data owner | RPO and RTO agreement, data classification, retention and deletion authority |
| Platform owner | Design review and service ownership decisions |
| Engineering, operations and policy teams | Deployability, runbooks, and automated and Azure Policy controls |

## Requirements and traceability

The selection guide (DBVM-SRC-001) and request (DBVM-SRC-002) are sources for
scope, not approved numerical targets. Repository controls are DBVM-SRC-003:
[GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
Apply the [SQL Server and Oracle on VMs standard](../../standards/database-engines-on-vms.md) to the selected engine alongside
the [Virtual Machines standard](../../standards/virtual-machines.md).

All decisions are recommendations. This is the local source of truth for its
IDs at v0.1. Repository revision, shared machine-readable model, owner and
acceptance evidence are unverified.

| Requirement | Source, design and control | Acceptance and verification gap |
| --- | --- | --- |
| DBVM-REQ-001: establish vendor-compatible engine and OS boundary | DBVM-SRC-001, DBVM-SRC-002. DBVM-DEC-001. | Consumer and database teams provide written certification and test inventory. |
| DBVM-REQ-002: secure client, admin, backup and inter-node flows | DBVM-SRC-003. DBVM-DEC-002, GR-001, GR-002. | Network and security teams test permitted and denied paths, TLS, credentials and encryption. |
| DBVM-REQ-003: protect and recover databases, not just VM disks | DBVM-SRC-001, DBVM-SRC-002. DBVM-DEC-003, GR-002. | Data owner and database team agree RPO and RTO and test a database-consistent restore. |
| DBVM-REQ-004: plan capacity, licence and cost | DBVM-SRC-001, DBVM-SRC-003. DBVM-DEC-004, GR-003. | Licence owner verifies before VM addition or resize. Load, tags and allocation are unverified. |
| DBVM-REQ-005: operate engine and lifecycle with evidence | DBVM-SRC-002. DBVM-DEC-005. | Engineering and operations teams deliver pattern, runbooks, change and controls. All are absent. |

## Platform architecture and decisions

Recommended host and database boundaries, guidance 0.2, updated 13 December 2026. The database platform architect owns this view.
[Editable Mermaid source](../../diagrams/database-engines-on-azure-vms-platform-logical.mmd) and [standalone SVG](../../diagrams/database-engines-on-azure-vms-platform-logical.svg). The view describes the proposed design.
Solid arrows show initiated flows. Dashed arrows show optional replication.

```mermaid
flowchart TB
  accTitle: Database engines on Azure virtual machines
  accDescr: Proposed private VM boundary with database and persistent disks. Database-aware backup, key and identity access, monitoring and optional engine standby are separate external dependencies.
  client["External: approved database clients"]
  admin["External: privileged operators"]
  subgraph host["Recommended: private VM boundary"]
    engine["SQL Server or Oracle engine"]
    disks["Persistent data and log disks"]
    engine -->|"Database data and log writes"| disks
  end
  backup["External: separately protected backup destination"]
  keys["External: protected keys and identity"]
  logs["External: approved monitoring"]
  standby["Optional: separately designed engine standby"]
  client -->|"Authorised encrypted listener"| engine
  admin -->|"Controlled host and engine administration"| engine
  engine -->|"Database-aware backup"| backup
  engine -->|"Approved key and identity access"| keys
  engine -->|"Audit and health signals"| logs
  engine -.->|"Engine-supported replication"| standby
```

Choose the engine, operating system and supported HA design separately. Private DNS and network rules must cover each listener and administrator path.
VM management privileges can confer database administration. Separate backup and key permissions from routine host access.
The single-host Terraform profile creates empty disks. It does not implement the engine, backup, monitoring or optional standby shown here.

Clients connect through a controlled network path and database authentication to
an engine on the VM. Privileged operators use a separate management path.
Database-aware backup writes to an agreed recovery destination. Monitoring and
audit events go to enterprise services. Optional replication crosses a
separately approved inter-node path. Platform and enterprise dependencies,
routes, placement and ownership are not evidenced.

| Decision | Requirements | Recommendation and trade-off |
| --- | --- | --- |
| DBVM-DEC-001 | DBVM-REQ-001 | SQL Server VM: inventory edition, collation, SQL Server Agent jobs, integrations and compatibility. Assess the SQL IaaS Agent extension (registers the SQL Server VM with Azure management features) and supported image and licence choices. Do not assume registration alone configures backups or high availability. [SQL Server on Azure VMs overview](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/sql-server-on-azure-vm-iaas-what-is-overview). |
| DBVM-DEC-001 | DBVM-REQ-001 | Oracle VM: confirm Oracle and application vendor support for edition, OS, VM, features and version. Inventory PL/SQL, scheduler, integrations and licensing. Assess database-aware backup and recovery, and supported high availability, separately. Oracle RAC is not certified or supported on Azure VMs (applies to Enterprise Edition). [Oracle VM reference architectures](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture). |
| DBVM-DEC-002 | DBVM-REQ-002 | Private by default, with separate management, client, replication and backup paths. See [access, secrets and encryption](#access-secrets-and-encryption). Public access or unsupported controls need a documented, approved exception with an expiry. |
| DBVM-DEC-003 | DBVM-REQ-003, DBVM-REQ-005 | Database team designs engine-consistent full and log backups, retention, recovery sequencing, isolation and restore verification, not only VM snapshots. Add a standby only where RPO and RTO need it. See [availability and recovery options](#availability-and-recovery-options). More nodes increase complexity and cost. Replication is not protection from logical corruption. |
| DBVM-DEC-004 | DBVM-REQ-004 | Size CPU, memory, disk latency, disk operations per second (IOPS) and storage growth from measured workload. Include VM, storage, backup, standby and licences. Verify the Oracle per-vCPU position before resizing, as the guide requires. The licence owner must confirm contract terms rather than assume a universal formula. |
| DBVM-DEC-005 | DBVM-REQ-005 | Coordinate OS, engine and application patch windows, dependency order, rollback and restore. The database team owns engine service, jobs, capacity and integrity. The compute team owns OS and VM health. Product and vendor responsibilities require agreement. |

### SQL Server support lifecycle

This applies to DBVM-DEC-001. Require a supported version. Otherwise:

| Version | Position on 2026-12-08 | What to do |
| --- | --- | --- |
| SQL Server 2016 | Extended support ended on 14 July 2026 ([lifecycle](https://learn.microsoft.com/en-us/lifecycle/products/sql-server-2016)). | Upgrade now, or subscribe to Extended Security Updates (ESUs). They are not free on Azure VMs. Subscribe when you register with the SQL IaaS Agent extension. |
| SQL Server 2014 | Extended support has ended. The last listed ESU year ends in July 2027 ([lifecycle](https://learn.microsoft.com/en-us/lifecycle/products/sql-server-2014)). | Upgrade, or use ESUs, which are free on Azure VMs. Plan the upgrade before ESUs end. |
| SQL Server 2012 and earlier | ESUs are not offered. | Upgrade. |

ESUs add no new features and are released only if needed for critical security
vulnerabilities
([Extended Security Updates](https://learn.microsoft.com/en-us/sql/sql-server/end-of-support/sql-server-extended-security-updates)).
See also
[end of support options](https://learn.microsoft.com/en-us/sql/sql-server/end-of-support/sql-server-end-of-support-overview).

### Data-loss warning for SQL Server on Azure VMs

This applies to DBVM-DEC-001, DBVM-DEC-003 and DBVM-DEC-004
([SQL Server VM storage best practices](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/performance-guidelines-best-practices-storage)).

- Set host caching on log disks to `None`. `Read-only` or `Read/Write` caching
  on a log disk risks breaking ACID (atomic, consistent, isolated, durable)
  durability.
- Set host caching on data file disks to `Read-only`, or `None` where the disk
  does not support caching. Never use `Read/Write`, which risks data integrity.
- Stop the SQL Server service and related services before you change a disk
  cache setting. The change detaches and reattaches the disk.
- Do not put user database files, transaction log files or anything you must
  keep on the temporary disk. `tempdb` is a separate case that the page covers.

We also recommend keeping Oracle data and log files off the temporary disk. The
cited page covers SQL Server only.

### Availability and recovery options

Azure restarting or healing a VM does not guarantee your SLA, RPO or RTO. The
database can fail while the VM is healthy
([SQL Server business continuity](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/business-continuity-high-availability-disaster-recovery-hadr-overview)).
The availability zones and any secondary region are inputs from the adopting
organisation.

SQL Server options come from that page. Oracle options come from the
[Oracle VM reference architectures](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture),
which apply to Enterprise Edition. Oracle Standard Edition options are
unverified.

The SQL Server high availability and backup guidance here is for SQL Server on
Windows VMs. Options for SQL Server on Linux VMs are unverified.

| Failure | SQL Server options | Oracle options |
| --- | --- | --- |
| VM or database instance | Always On availability group (replica copies of databases). Failover cluster instance (FCI, one instance on shared storage). | Data Guard (standby copy of the database). |
| Availability zone | Availability group replicas in different zones. | Data Guard across zones, optionally with Fast-Start Failover (automatic failover). GoldenGate (transaction replication) needs application design for two-way use. |
| Region | Availability group replica in another region, log shipping, backups copied to another region, or Azure Site Recovery. | Data Guard standby in another region. GoldenGate. |
| Deletion or logical corruption | Restore to a usable backup or a point covered by the transaction log chain. | For Oracle 19c, recover a backup to the chosen time with Recovery Manager (RMAN) and the required redo. |

Recommended starting position, not approved:

- One VM with tested restore, only if the RPO and RTO allow the outage.
- Otherwise, a SQL Server availability group across zones. It needs Windows
  Server Failover Clustering, and the cited design uses an Active Directory
  domain.
- Otherwise, Oracle Data Guard across zones.
- Add a second region only where a region loss is in scope.
- Pick an FCI only where you need instance-level protection and can run shared
  storage.

For the chosen version, test clustering, fencing (stopping a failed node from
writing), quorum (the votes that keep a cluster running), client routing and
failover.

| Backup method | When to pick it |
| --- | --- |
| SQL Server: Azure Backup for SQL Server in VMs | Recommended start. Central policy, point-in-time restore, long retention and log backups up to every 15 minutes. Disable Automated Backup first. |
| SQL Server: Automated Backup (SQL IaaS Agent extension) to a storage account | Simple scheduled backups without long-term retention policy. It does not delete old backup files for you. |
| SQL Server: native backup to Blob Storage or attached disks | You manage schedule, storage and protection yourself. |
| Oracle: RMAN to Azure Blob Storage or Azure Files | Recommended start where it finishes inside the backup and restore targets. |
| Oracle: application-consistent snapshots with Azure Backup or Azure NetApp Files | Very large databases. Online backup needs archive log mode. |
| Oracle: application-consistent snapshots from non-Microsoft Azure Marketplace storage, such as Silk | The database already uses that storage for its throughput and IOPS needs. |

For SQL Server, the database recovery model determines which times you can restore.
Full recovery needs an unbroken log backup chain through the target time. With
simple recovery you can restore a full or differential backup. With bulk-logged
recovery, a log backup containing bulk-logged changes cannot be stopped partway.
[SQL Server restore and recovery](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/restore-and-recovery-overview-sql-server).

For Oracle 19c, test that RMAN can restore a backup from before the target and
apply the required redo. Record the recovered application transaction and elapsed time.
[Oracle RMAN point-in-time recovery](https://docs.oracle.com/en/database/oracle/oracle-database/19/bradv/rman-performing-flashback-dbpitr.html).

Sources:
[SQL Server VM backup and restore](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/backup-restore)
and
[Oracle backup strategies](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-database-backup-strategies).
Check version and edition support for the method you choose.

**Protect backups from your own administrators.** A compromised database or VM
administrator must not be able to delete or encrypt the backups.

- Give backup management to an identity separate from database and VM
  administrators.
- With Azure Backup, use soft delete, and consider immutable vaults and
  multi-user authorisation (a second person approves destructive actions).
  Support varies by vault, workload and region. **Locked immutability cannot be
  reversed**
  ([secure Azure Backup](https://learn.microsoft.com/en-us/azure/backup/secure-backup)).
- For backups in storage you manage, require immutable or separately
  administered storage. Test that the database VM identity cannot delete them.
- Never restore a SQL Server backup from an untrusted source. It can take over
  the instance and the VM
  ([SQL Server VM security](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/security-considerations-best-practices)).

**Keep the encryption keys, or lose the data.** For SQL Server transparent data
encryption (TDE), back up the certificate and private key as soon as you enable
it. Without them you cannot open the database on another server
([TDE](https://learn.microsoft.com/en-us/sql/relational-databases/security/encryption/transparent-data-encryption)).
Keep certificates for as long as you keep the backups they encrypt. We recommend
the same protected, separate copy for an Oracle wallet (unverified). Test a
restore on a clean host using only those copies.

### Access, secrets and encryption

These are recommendations for DBVM-DEC-002.

Network:

- No public IP address on database VMs. Deny inbound traffic from the internet,
  including database and management ports.
- Administer through a private management path, such as Azure Bastion.
- Allow only required ports between management, client, replication and backup
  segments. Restrict egress.
- GR-001's private endpoint default applies only to supporting services, such
  as backup storage and key services. Test their DNS resolution. VMs need
  controlled connectivity rather than an assumed database private endpoint.

Identity, secrets and audit:

- Apply least privilege to every database, OS and Azure identity.
- Use managed identities where the workload and target support them. Otherwise
  keep credentials in an approved managed secret store, with least privilege,
  rotation and monitoring (GR-002).
- Disable or restrict built-in administrator accounts. Microsoft recommends not
  using or enabling the SQL Server `sa` login
  ([SQL Server VM security](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/security-considerations-best-practices)).
- Separate VM administrators from database administrators.
- Treat Azure roles that can run commands on the VM as database access. Virtual
  Machine Contributor and higher can use
  [Run Command](https://learn.microsoft.com/en-us/azure/virtual-machines/windows/run-command),
  which runs scripts as System on Windows.
- Send engine audit logs to a destination that database administrators cannot
  alter.

Encryption:

- Encrypt traffic in transit and data at rest. Define key rotation and recovery.
- **Do not use Azure Disk Encryption.** It retires on 15 September 2028, and
  disks using it then fail to unlock after a reboot. Migrate existing ADE VMs
  and their backups before then. A VM that has, or ever had, ADE cannot enable
  encryption at host, so plan new disks, new VMs and downtime. The SQL Server
  VM security page still suggests ADE, so do not follow that part.
- Evaluate encryption at host, engine encryption such as TDE, and backup
  encryption. See the
  [VM design on disk encryption](../compute/azure-virtual-machine-platform.md#disk-encryption)
  for how to enable encryption at host and migrate.

### Build guidance

Building is manual. Microsoft publishes a
[SQL Server on Azure VMs quickstart](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/sql-vm-create-portal-quickstart)
and an
[Oracle Database on an Azure VM quickstart](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-database-quick-create).

**Do not copy their network settings.** Both set up public access: the SQL
Server one selects public internet connectivity, and the Oracle one creates a
public IP and opens database and management ports. The Oracle one also uses a
sample password. Apply [access, secrets and encryption](#access-secrets-and-encryption)
instead.

Managed SQL alternatives may reduce OS and engine operations but must pass
compatibility checks. A VM is not automatically cheaper or supported. Product
behaviour and support claims without a cited source are **unverified**. Obtain
written vendor certification.

## Security and threat model

Assets include database contents, logs, backups, privileged accounts and keys.
Client, management, backup, replication and telemetry paths cross trust
boundaries. Formal threat review and acceptance are missing.

| Risk | Requirement and recommended mitigation | Evidence and residual risk |
| --- | --- | --- |
| DBVM-RISK-001: privileged or network compromise | DBVM-REQ-002. GR-001, GR-002. Security and database teams restrict access and protect credentials. | Access, port and TLS tests absent. Residual risk owner unverified. |
| DBVM-RISK-002: corruption, backup or key loss | DBVM-REQ-003. GR-002. Database team and data owner protect keys and test the recovery chain. | Restore and key recovery evidence absent. Data loss remains possible. |
| DBVM-RISK-003: unsupported patch, licence or high availability design | DBVM-REQ-001, DBVM-REQ-004, DBVM-REQ-005. Database team, compute team and licence owner validate vendor support and change sequence. | Vendor evidence, failure test and risk acceptance absent. |
| DBVM-RISK-004: ransomware or a compromised administrator deletes or encrypts backups | DBVM-REQ-002, DBVM-REQ-003. Security and database teams separate backup administration and protect against deletion. | Deletion tests absent. Residual risk owner unverified. |

## Well-Architected assessment

| Pillar | Requirement and trade-off or gap |
| --- | --- |
| Reliability | DBVM-REQ-003: test database recovery and high availability separately from VM restart. Failover complexity and recovery targets are unverified. |
| Security | DBVM-REQ-002: engine, OS, secrets and backups enlarge the customer-managed attack surface. Complete threat and patch reviews. |
| Cost Optimization | DBVM-REQ-004: assess compute, disk, standby, backup and vendor licensing. Resizing may alter licence exposure. |
| Operational Excellence | DBVM-REQ-005: coordinate engine, OS, backup, jobs and vendor escalation. Runbooks and ownership are missing. |
| Performance Efficiency | DBVM-REQ-004: benchmark database input and output, log latency, memory and concurrency. VM sizing alone is insufficient. |

## Patterns, deployment and guardrails

The [module](../../../infra/terraform/modules/data/database-engines-on-vms/README.md) and [example](../../../infra/terraform/examples/database-engines-on-vms/README.md) provide two bounded profiles.
Windows mode registers an existing SQL VM. Linux mode creates a private host, NIC, NSG and empty data/log disks.
Keep the existing registration state move. Use separate state for a new Linux host, rather than switching an existing registration to host mode.
Use the [operations runbook](../../runbooks/database-engines-on-vms-operations.md) for host and engine checks.
[Mock plans](../../../infra/terraform/modules/data/database-engines-on-vms/tests/baseline.tftest.hcl) and hosting assertions do not prove installed engines, licences, HA, backups or recovery.
The [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) runs a networking subset and does not compose this database service.
Cross-domain composition belongs there, not in sibling modules.

This repository has no Checkov, OPA or Azure Policy control for database VMs.
The [coverage register](../../standards/all-resources/coverage.yaml) has no
entry for them. Whether your environment assigns its own policy is unverified.

| Trace | Checkov | OPA and unit tests | Azure Policy and assignment | Action |
| --- | --- | --- | --- | --- |
| DBVM-REQ-002, GR-001 | None in this repository. | None in this repository. | No definition here. Live assignment unverified. | Network and policy teams verify all paths, including replication and backup. |
| DBVM-REQ-002, DBVM-REQ-003, GR-002 | None in this repository. | None in this repository. | No definition here. Live assignment unverified. | Security and policy teams verify engine, disk, backups and transport. |
| DBVM-REQ-004, GR-003 | None in this repository. | None in this repository. | No definition here. Live assignment unverified. | Policy team and platform owner verify effective tags and billing allocation. |

Configuration and mock assertions exist for the bounded profiles above. No live host, engine or policy-enforcement evidence is established.

## Operating model and gates

- **Onboarding:** database team reviews vendor and licence evidence, network,
  recovery and engine inventory. Consumer team tests its application.
- **Operations:** compute team monitors VM, OS and storage. Database team
  monitors engine, jobs, backup, replication, integrity and capacity. Consumer
  team validates recovered data.
- **Changes:** database and compute teams stage and test engine and OS patches,
  coordinate maintenance and vendor support, and define rollback triggers.
  Irreversible engine changes may require restoring a tested backup.
- **Exceptions:** document scope, risk, compensation, accountable approval and
  expiry.
- **Offboarding:** get data owner authorisation first, for export, retention,
  deletion, key and access removal and licence disposition. Deleting backup data
  or encryption keys can make recovery impossible. Deleting a VM can also delete
  its disks.

Runbooks, contracts and approvals are missing.

Recommended gates, subject to owner agreement:

1. Platform owner reviews the design.
2. Architecture, security, engineering and operations teams separately approve
   the design and threat model.
3. Engineering, security and operations teams verify deployability, controls and
   runbooks.

Environment authorisation and actual verification are separate. No gate has
evidence of acceptance.

| Open item | Owner and action |
| --- | --- |
| DBVM-OPEN-001 | Consumer team, platform owner and licence owner confirm certification, contract, requirements, targets and support split. |
| DBVM-OPEN-002 | An evidence reviewer and the database team check primary sources, supported versions, regional availability, high availability, backup and licensing. Behaviour without a cited source is unverified. |
| DBVM-OPEN-003 | Security, compute and database teams complete threat model, flow, restore, high availability and patch tests and residual risk acceptance. |
| DBVM-OPEN-004 | Engineering, policy and operations teams coordinate patterns, control lifecycle, deployment roots, diagrams and separate gate reviews. |

### Validation checklist

- [ ] Agree source requirements, contract, engine and OS support and licence evidence.
- [ ] Complete threat, path, backup, failover and engine recovery tests.
- [ ] Verify implementation and guardrail lifecycle with engineering and policy teams.
- [ ] Agree runbooks, diagrams and separate gate acceptances.

## Drafting and provenance

The selection guide, template, register, guardrails and related data designs
were read in drafting. Cited Microsoft Learn pages were opened on 2026-12-08.
No independent source review has been recorded. The repository link check
(`scripts/check_links.py`) was run. No automated claim check, control test,
deployment or Azure verification was performed.
