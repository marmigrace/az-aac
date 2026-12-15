---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Database Migration Service platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Data, with dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

## Business need and platform outcome

This design describes a shared capability for moving databases to Azure with
Azure Database Migration Service (DMS). It is for platform, data and
application teams who plan such a move. The network, permission and cutover
design covers SQL Server sources only.

A reusable migration capability is recommended for teams that move supported
database sources to Azure data platforms. It is a transition capability, not a
data replication, backup or recovery service.

No requirement source is recorded for this platform (DM-OPEN-007). The
selection request behind the [shared baseline](selection-platform-common.md)
covers only the analytics and storage guides, so it does not request a
migration service. No business case, source estate, target estate, funding or
approval evidence has been supplied.

## Start here

This is the order to follow. Roles are recommended, not accepted. Use the [migration runbook](../../runbooks/database-migration-service-operations.md) with the Microsoft procedure for your exact target:

| Target | Microsoft procedure |
| --- | --- |
| Azure SQL Database | [Offline tutorial][sqldb] |
| SQL Server on Azure VMs | [Online tutorial][vm-on] or [offline tutorial][vm-off] |
| SQL Managed Instance | [SQL Server migration in Azure Arc][arc-mi]. Compare it with DMS first (DM-D1). |

1. Data architect: confirm source, target and mode in
   [Supported scenarios](#supported-scenarios). Done when the scenario is listed
   and DM-D1 is recorded.
2. Database owner: assess compatibility and run the checks in
   [Read before designing](#read-before-designing). Done when each blocker has an
   action.
3. Identity team and database owners: grant the
   [roles and logins](#security-and-threat-model). Done when each login connects
   with only those grants. Those cover the DMS route only. For the Azure Arc
   route, use the permissions on the preparation page for your method:
   [Managed Instance link][arc-link-prep] or
   [Log Replay Service][arc-lrs-prep] (DM-OPEN-009).
4. Network team: request the [network flows](#network-flows). Done when each
   path passes a connection test. Those flows cover the DMS route only. For the
   Azure Arc route, use the preparation page for your method, linked in step 3.
   The Managed Instance link page lists its ports. The full set of Log Replay
   Service paths is unverified (DM-OPEN-009).
5. Platform:
   - DMS route: create the migration service by following the procedure above.
     Done when the service appears in the resource group and region you chose.
   - Azure Arc route: enable the source SQL Server by Azure Arc, or register it
     with Azure Arc ([Arc migration][arc-mi]). Done when you can open the
     instance's **Database migration** pane.
6. Platform:
   - DMS route: if the path needs it, install and register the integration
     runtime from the service's **Integration runtime** page. Done when the
     portal shows the node ([online tutorial][vm-on]).
   - Azure Arc route: prepare the environment for Managed Instance link or Log
     Replay Service ([Arc migration][arc-mi]). Done when that method's
     preparation steps are complete.
7. All teams: rehearse with representative data. Done when timing,
   [acceptance checks](#how-to-tell-the-migration-worked) and rollback have
   results.
8. Data owner: run the production migration and cutover.
   - DMS route: follow [cutover](#backup-prerequisites-and-cutover). Done when
     the status is Succeeded and the acceptance checks pass.
   - Azure Arc route: start from the **Database migration** pane. At cutover:
     1. Stop application writes ([Log Replay Service][lrs],
        [Managed Instance link migration][link-mig]).
     2. For Log Replay Service, upload the last log backup and confirm it is
        restored ([Log Replay Service][lrs]). For Managed Instance link, confirm
        there is no replication lag ([Arc migration][arc-mi]).
     3. When the status shows **Ready for cutover**, select **Cutover**
        ([Arc migration][arc-mi]). Done when the acceptance checks pass.
9. Platform and database owners: clean up (DM-D3). Done when each temporary
   grant, key, file and network opening is confirmed removed.

## Applicability and boundaries

Use for planned migrations whose source, target and mode appear in
[Supported scenarios](#supported-scenarios). PostgreSQL, MySQL, MongoDB and
Oracle sources are listed for selection only. They need their own network flows,
permissions and cutover design (DM-OPEN-011).

This design does not cover:

- compatibility assessment and remediation
- application changes
- login and job migration
- target platform design
- ongoing replication.

Plan those separately. Downtime tolerance, migration window, region and
acceptance criteria are inputs the adopting organisation supplies.

Assume shared identity, connectivity, DNS, governance and monitoring services
can be provided. Their owners and readiness are unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Application and database teams request a migration of a listed source and target. Operating tool and API versions TBD. | Platform and consumer roles. Agreement unverified. |
| Variants and prerequisites | SQL migration service, or the instance-based service for non-SQL sources only. Source version, target, mode, network path, permissions and backup location are inputs. | Platform. Confirm per migration. |
| Expectations | Support hours, throughput, downtime, rollback window and charge allocation are unagreed. | Service and business owners. |
| Responsibilities | Platform provides the service, runtime, paths and access. Consumers own compatibility remediation, backups, data validation, cutover and rollback decisions. | Responsibility agreement unverified. |

## Terms and service names

| Name used here | What it is | Use it? |
| --- | --- | --- |
| Azure Database Migration Service (DMS) | The product name. It covers more than one resource type. | See the next rows. |
| SQL migration service | Resource type `Microsoft.DataMigration/sqlMigrationServices` ([template reference][tmpl-sql]). It currently supports SQL modernisation to Azure ([overview][overview]). | Yes, for SQL Server sources. |
| Instance-based service | Resource type `Microsoft.DataMigration/services`, an instance joined to a virtual network subnet ([template reference][tmpl-svc]). | Only for non-SQL sources. Do not use it for SQL Server sources. |
| DMS (classic) | The older service, retired for SQL Server scenarios from 15 March 2026 ([retirement notice][classic]). Which resource type it covers is unverified (DM-OPEN-005). | Not for SQL Server. |

| Term | Meaning |
| --- | --- |
| Offline migration | Application downtime starts when the migration starts ([DMS FAQ][faq]). |
| Online migration | Downtime is limited to the cutover at the end ([DMS FAQ][faq]). |
| Cutover | The point where applications move from the source to the target. |
| Self-hosted integration runtime (runtime) | Software you install on your own Windows computer so DMS can reach your data. Download it and get its key from the migration service ([runtime guide][shir]). |
| Data factory endpoint | The Azure address the runtime connects to. Each migration service creates a data factory ([SQL Database migration][sqldb]). |
| Log Replay Service | A SQL Managed Instance migration method that restores backups from Blob Storage continuously ([Arc migration][arc-mi]). |
| Managed Instance link | A SQL Managed Instance migration method that uses real-time replication ([Arc migration][arc-mi]). |
| Transparent data encryption (TDE) | SQL Server encryption of database files and backups, protected by a certificate or key. |

Runtime host requirements ([Data Factory runtime guide][adf-shir]):

- 64-bit Windows 10, Windows 11 or Windows Server 2016 to 2025, with .NET
  Framework 4.7.2 or later. A domain controller is not supported.
- Recommended minimum of 4 cores at 2 GHz, 8 GB of RAM and 80 GB of free disk.
- Administrator rights to install it, and a power plan that does not hibernate.

Install it on a computer separate from the source SQL Server, but close to it
([runtime guide][shir]).

## Read before designing

These points can lose data, force a restart or invalidate a plan.

- Stop application writes at the right point, or changes can be lost or mixed.
  See [Backup prerequisites and cutover](#backup-prerequisites-and-cutover).
- Database Migration Service (classic) is retired for SQL Server scenarios from
  15 March 2026 ([retirement notice][classic]).
- Azure Data Studio was retired on 28 February 2026, and target-specific tools
  replace its Azure SQL migration extension ([Data Studio retirement][ads]).
  Remove both from old runbooks.
- Computed columns are not migrated to Azure SQL Database
  ([SQL Database migration][sqldb]). Before migrating, list them and plan how
  to create them on the target.
- In Azure SQL Database migrations, `NULL` values in columns that have default
  constraints arrive as the default value ([SQL Database migration][sqldb]).
  Reconcile values, not only row counts.
- Data migration to Azure SQL Database continues after schema migration errors,
  unless the errors affect table objects. Tables with large blob columns can
  fail on timeouts ([SQL Database migration][sqldb]).
- Online migration to SQL Managed Instance does not support the `sql_variant`
  data type ([online known issues][mi-issues]). Before choosing online mode,
  search the source for columns of that type.
- Log Replay Service limits apply to SQL Managed Instance migrations that use
  it, including through Azure Arc. Stopping the migration deletes the restoring
  database, so it cannot be resumed. A job is cancelled automatically after 30
  days ([Log Replay Service][lrs]). Starting a Log Replay Service migration job
  in Azure Arc automatically creates a DMS migration job
  ([Arc troubleshooting][arc-lrs]). Whether these limits apply to an online
  migration started directly in DMS is unverified (DM-OPEN-010).
- During migration to SQL Managed Instance, non-critical updates are held for up
  to 36 hours. After that, or for a critical update, a disrupted migration
  resets to a full restore ([online known issues][mi-issues]).
- PostgreSQL online migration does not process table DDL (schema change)
  statements. Updates and deletes on tables without a primary key give
  unpredictable results ([PostgreSQL known issues][pg-issues]).
- Deleting a migration service instance deletes customer data immediately,
  except service logs, which are kept for six months ([DMS FAQ][faq]). Export
  results first.

## Requirements and traceability

These are design requirements, not approved enterprise obligations. They reuse
the S-REQ items of the [shared baseline](selection-platform-common.md) as a
checklist only. Those items are not evidence of a request for this platform.

| ID | Requirement and checklist item | Response | Acceptance and validation |
| --- | --- | --- | --- |
| DM-REQ-001 | Migrate a confirmed source, target and mode (S-REQ-001). | DM-D1 | Scenario confirmed and rehearsed. No evidence. |
| DM-REQ-002 | Limit access and network paths, and protect migration data (S-REQ-002, GR-001, GR-002). | DM-D2, DM-D3, DM-D6 | Allowed and denied access tested. No evidence. |
| DM-REQ-003 | Meet downtime and data correctness needs, with a rollback point (S-REQ-003). | DM-D4, DM-D5 | Reconciliation and rollback rehearsal. No evidence. |
| DM-REQ-004 | Plan capacity, duration and cost attribution (S-REQ-004, GR-003). | DM-D4 | Rehearsal timing and tag values. No evidence. |
| DM-REQ-005 | Operate, monitor and decommission each migration (S-REQ-005). | DM-D3, DM-D5 | Runbooks and cleanup record. No evidence. |
| DM-REQ-006 | Trace implementation and controls before promotion (S-REQ-006). | [Deployment](#deployment-and-guardrails) | Candidate MySQL migration pattern, module, example and mock tests exist. SQL Server automation, Azure proof and automated guardrail controls remain missing. |

DM-D records below are local recommendations, not ADRs (architecture decision
records).

## Supported scenarios

Choose the service from [Terms and service names](#terms-and-service-names).

### SQL Server sources

The [DMS FAQ][faq] lists SQL Server 2008 and later as source versions. The tool and method can narrow this range. For an Arc-managed migration to SQL Managed Instance, use the version and edition checks in DM-D1.

| Target | Offline | Online |
| --- | --- | --- |
| Azure SQL Database | Supported ([scenario status][status]) | Not available ([SQL Database migration][sqldb]) |
| SQL Managed Instance | Supported ([scenario status][status]) | Supported ([scenario status][status]) |
| SQL Server on Azure VMs | Supported ([scenario status][status]) | Supported ([scenario status][status]) |

For SQL Managed Instance, Microsoft's list of migration tutorials points to SQL
Server migration in Azure Arc, not to a DMS tutorial ([runtime guide][shir]).
Arc offers Managed Instance link and Log Replay Service ([Arc
migration][arc-mi]). Compare that route in DM-D1.

Migration to Azure SQL Database through the Azure Arc portal experience is in
preview ([preparation][arc-prep]). That status applies to the portal route, not
to the Database Migration Service scenario above.

### Other sources

Check the status of each non-SQL scenario on the
[scenario status page][status] before planning it. This design records only the
following constraints.

| Source | Constraint |
| --- | --- |
| PostgreSQL | For a Flexible Server target, assess the [PostgreSQL migration service][pg-native] first. It offers offline and online modes for the sources in its own matrix. For PostgreSQL and Amazon RDS PostgreSQL, the [DMS matrix][status] lists online only. The [classic DMS version and 1 TB limits][pg-issues] belong to the older route ([tutorial][pg-tut]). |
| MySQL | Offline migration needs the Premium pricing tier ([offline tutorial][mysql-off]). |
| MongoDB | Migration to a serverless Azure Cosmos DB for MongoDB account is not supported ([online tutorial][mongo]). |
| Oracle | The [DMS matrix][status] lists offline migration through SQL Server Migration Assistant (SSMA) in preview for SQL Database, SQL Managed Instance and SQL Server on Azure VMs. It lists no online route for those targets. Assess conversion and application compatibility separately. |

Online migration on the instance-based service needs the Premium tier
([DMS FAQ][faq]).

## Platform architecture

### Topology and flows

[Editable source](../../diagrams/database-migration-service-platform-logical.mmd).
The arrows follow the data for two different targets. For a SQL VM migration with backups already in Blob Storage, start at the blob container. The runtime reads the file share or source tables where shown. The network table below identifies who opens each connection.

```mermaid
flowchart TB
  subgraph files["SQL VM target: backup restore"]
    direction TB
    share["Existing SQL backups on a file share"] -->|"Read files"| reader["Self-hosted integration runtime"]
    reader -->|"Upload backups"| blob["Backup files in Azure Blob Storage"]
    blob -->|"Restore backups"| vm["SQL Server on Azure VM"]
  end
  subgraph tables["SQL Database target: offline copy"]
    direction TB
    source["Source SQL Server"] -->|"Read tables"| copy["Self-hosted integration runtime"]
    copy -->|"Copy rows"| sqldb["Azure SQL Database"]
  end
```

Text view: operators create and monitor migrations in the migration service.
Only one of these paths applies to a given migration:

- SQL Server on Azure VMs, backups on a file share: the
  runtime host reads the share, checks the backup set and uploads it to Blob
  Storage ([online tutorial][vm-on]). The service restores it to the target.
- SQL Server on Azure VMs, backups already in a blob container: the service restores
  them. No runtime is needed ([online tutorial][vm-on]).
- Azure SQL Database: the runtime host copies data from source to target.

The cited online tutorial is for SQL Server on Azure VM targets. Both backup
paths are unverified for SQL Managed Instance (DM-OPEN-009).

### Network flows

Do not build firewall rules from the diagram alone. Public or private routing is
an input. GR-001 makes private the default where supported. Domain names below
are for the public cloud. For other clouds, the [online tutorial][vm-on] lists
only the data factory endpoint. The
[Data Factory runtime guide][adf-shir] also lists `*.servicebus.windows.net`
names. Check the other-cloud names for the rest.

The rows labelled "Backup:" are documented for SQL Server on Azure VM targets.
Their ports, domains, share permissions and restore access are unverified for
SQL Managed Instance (DM-OPEN-009).

| Path and initiator | Destination | Port | Authentication | Route |
| --- | --- | --- | --- | --- |
| Backup: runtime host | `{datafactory}.{region}.datafactory.azure.net` or `*.frontend.clouddatahub.net` | 443 outbound ([VM online tutorial][vm-on]) | Runtime registration key ([VM online tutorial][vm-on]) | Unverified |
| Backup: runtime host | `download.microsoft.com`, for runtime updates | 443 outbound, not needed if auto-update is off ([VM online tutorial][vm-on]) | Unverified | Unverified |
| Backup: runtime host | File share | 445 outbound ([VM online tutorial][vm-on]) | Windows account with read access ([VM online tutorial][vm-on]) | Source network |
| Backup: runtime host | Source SQL Server | Instance port. The default is 1433 ([DMS FAQ][faq]) | Source login | Source network |
| Backup: runtime host | Staging account, `*.core.windows.net` | 443 outbound ([VM online tutorial][vm-on]) | Storage account key unless another method is verified (DM-D3) | Input. See staging storage below |
| Backup: source SQL Server service account | File share | Unverified | Needs read and write access ([VM online tutorial][vm-on]) | Source network |
| Backup: restore into the target | Staging blob container | Outbound access needed ([VM offline tutorial][vm-off]). Port unverified | Unverified | Input. See staging storage below |
| SQL Database: runtime host | Data factory endpoint, as in the first row | 443 outbound ([Data Factory runtime guide][adf-shir]) | Runtime registration key ([SQL Database migration][sqldb]) | Unverified |
| SQL Database: runtime host | `download.microsoft.com`, for runtime updates | 443 outbound, not needed if auto-update is off ([Data Factory runtime guide][adf-shir]) | Unverified | Unverified |
| SQL Database: runtime host | Source SQL Server | Instance port. The default is 1433 ([DMS FAQ][faq]) | Source login | Source network |
| SQL Database: runtime host | `*.database.windows.net` | 1433 outbound ([Data Factory runtime guide][adf-shir]). A public or service endpoint with Redirect needs 1433 and 11000 to 11999, to all Azure SQL IP addresses in the region. On the Default policy, a host in Azure uses Redirect if its client supports TDS 7.4 or later ([connection policy][sql-conn]). A private endpoint with the Redirect policy needs 1433 to 65535 ([private endpoint][sql-pe]). | Target login. Server firewall must allow the host ([Data Factory runtime guide][adf-shir]) | Input |
| Runtime host, connection tests and browsing | `*.servicebus.windows.net` | 443 outbound, not required with self-contained interactive authoring ([Data Factory runtime guide][adf-shir]) | Unverified | Unverified |
| Runtime node to node, only with more than one node | The other runtime nodes | 8060 by default, or the port you configure ([Data Factory runtime guide][adf-shir]) | Unverified. A TLS certificate can secure it ([Data Factory runtime guide][adf-shir]) | Input |

The Data Factory runtime guide is general guidance for the runtime. The DMS SQL
Database tutorial does not list its ports.

To complete a cell marked unverified or input (DM-OPEN-009):

1. Platform: read the current Microsoft procedure for the target.
2. Network team: ask for time-limited rehearsal rules, limited to the rows above
   and to named hosts. Your security owner approves them.
3. Platform and network team: run the rehearsal with firewall logging on. Record
   each allowed and denied connection.
4. Network team: build production rules only after every cell is completed.
   Remove the rehearsal rules.

### Components and interfaces

| Block | Product behaviour to design for | Requirements |
| --- | --- | --- |
| Backup and restore path | Managed Instance and VM targets use backup and restore ([DMS FAQ][faq]). The service does not take or start backups. It uses existing backup files ([VM online tutorial][vm-on]). | DM-REQ-001, 003 |
| Integration runtime for file shares | Needed to reach backups on an on-premises network share ([runtime guide][shir]). Not needed when backups are already in a blob container ([VM online tutorial][vm-on]). | DM-REQ-002 |
| Integration runtime for SQL Database | Required. The runtime host is the compute for the data copy. Schema migration needs runtime version 5.37 or later ([SQL Database migration][sqldb]). | DM-REQ-004 |
| Runtime scale | Up to 10 concurrent database migrations per runtime on one computer. Scale to four nodes or use separate instances. A runtime created in Azure Data Factory cannot be reused ([runtime guide][shir]). | DM-REQ-004 |
| Staging storage | Use an account dedicated to migration. Create it in the same region as the migration service ([VM online tutorial][vm-on]). A private endpoint on it must be in the same virtual network as the SQL Server target. With a private endpoint and a file share, the tutorial puts the runtime on an Azure VM ([VM online tutorial][vm-on]). | DM-REQ-002 |
| Service limits | Each service creates a data factory, so factory limits apply per service. Limit is 10,000 concurrent migrations per service ([SQL Database migration][sqldb]). | DM-REQ-004 |
| SQL Database limits | 100,000 tables per database. Table names with double-byte characters, database names with semicolons and some reserved database names are not supported ([SQL Database migration][sqldb]). | DM-REQ-001 |
| VM target | At most 100 databases to the same Azure VM. Existing databases cannot be overwritten. High availability and disaster recovery are not configured for you ([VM offline tutorial][vm-off]). | DM-REQ-001, 003 |
| Instance-based service | Needs a virtual network with ExpressRoute or VPN connectivity to on-premises sources. Network security group rules must not block port 443 to the `ServiceBus`, `Storage` and `AzureMonitor` service tags ([DMS FAQ][faq]). | DM-REQ-002 |

A stopped service, or one inactive for 24 hours, is unavailable until restarted
([DMS FAQ][faq]). Which service type this applies to is unverified.

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies placement. Platform places the service and staging account. | Region and quotas unverified. |
| Identity | Identity team supplies operator identities. Database owners grant source and target logins. | Role design and review unverified. |
| Networking | Network team provides paths, firewall rules and DNS to source, share, staging and target. | End-to-end tests missing. |
| Governance | Governance sets tags and exceptions. Consumers supply classification and residency needs. | Policy scope unverified. |
| Monitoring | Operators watch status on the service's **Monitor migrations** page. Each refresh returns the latest known status ([VM online tutorial][vm-on]). | Diagnostic settings, metrics and alerts for the service are unverified. |

Recommended for the migration window, in addition to migration status:

- Turn on database auditing at the source and target, and review use of the
  high-privilege logins.
- Alert on Activity Log events for role grants and for changes to the migration
  service and staging account. Whether runtime key regeneration is logged there
  is unverified.
- Send staging account blob logs to a monitored destination (BLOB-STD-007).

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| DM-D1 | DM-REQ-001 | Assess the source and confirm source version, target and mode first. For SQL Managed Instance, compare [Azure Arc migration][arc-mi], native restore and DMS. Managed Instance link needs SQL Server 2016 or later (Enterprise, Standard or Developer) on Windows Server 2016 or later, and a private connection. Log Replay Service supports SQL Server 2012 or later on Windows Server 2012 or later, and is not recommended for Business Critical targets. The Arc page also says database migration is available by default for Arc-enabled instances from SQL Server 2014. Whether a 2012 source can use the Arc route is unverified (DM-OPEN-010). Neither Arc method supports a failover cluster instance source ([Arc migration][arc-mi], [Arc troubleshooting][arc-lrs]). For online migration to SQL Managed Instance through DMS, check for multiple log files, which are not supported ([known issues][mi-issues]). | Recommended. Data architect, authority unverified. |
| DM-D2 | DM-REQ-002 | Design every path and prefer private connectivity (GR-001). Prefer backups already in blob storage where that avoids a runtime host. This moves the transfer step outside the service, so name its owner, identity and network path. | Recommended. Network and security owners unverified. |
| DM-D3 | DM-REQ-002, 005 | Use time-limited logins and grants. Use a managed identity for the staging account if support is verified (unverified here). Otherwise the account key is the GR-002 fallback, and needs a time-limited BLOB-STD-002 exception. Record an approved secret store, named readers, rotation time and access monitoring. Clean up as listed below. | Recommended. Security owner unverified. |
| DM-D4 | DM-REQ-003, 004 | Choose offline where the downtime window covers the whole migration. Writes stop before it starts and stay stopped until cutover or rollback. Choose online to shorten downtime to cutover where supported. It adds a longer running dependency and more restart exposure. Cutover time may differ by target service tier, including Business Critical Managed Instance (unverified). Measure it in rehearsal. | Recommended. Data and service owners unverified. |
| DM-D5 | DM-REQ-003, 005 | Define [acceptance checks](#how-to-tell-the-migration-worked), cutover criteria and rollback point before starting. Keep the source recoverable until acceptance. This design does not return writes made on the target to the source. | Recommended. Data owner unverified. |
| DM-D6 | DM-REQ-002 | Protect migration data to at least the [baseline below](#migration-data-baseline). Record any shortfall as a GR-001 or GR-002 exception with approver and review or expiry date. | Recommended. Security owner unverified. |

Cleanup after the migration (DM-D3). Confirm each removal:

- Temporary logins and grants, including `db_owner`, `sysadmin`,
  `CONTROL SERVER` and the Azure SQL server roles.
- Share access, the runtime, and its registration keys (regenerate or revoke).
- Exported certificate files.
- Staging data. Rotate the staging account key, or delete the account if no
  longer needed ([VM online tutorial][vm-on]).
- Every temporary firewall, network security group (including port 445),
  private endpoint, DNS and public access change on source, target and staging.

### Migration data baseline

These are design requirements. Their compatibility with each migration path is
unverified, so prove them in rehearsal.

- Staging account: meet every line of the
  [Blob Storage standard](../../standards/blob-storage.md). Record an approved
  exception only where that line allows one. Nothing checks these lines
  automatically.
- Staging account network: public network access disabled, or tightly
  restricted under a GR-001 exception (BLOB-STD-001). No anonymous access.
- Staging account access: no Shared Key unless excepted (BLOB-STD-002). Require
  secure transfer and TLS 1.2 or later (BLOB-STD-003). Send blob logs to a
  monitored destination (BLOB-STD-007).
- Staging cleanup: remove the delete lock (BLOB-STD-006) before deleting the
  account. Soft delete and versioning (BLOB-STD-005, 010) can keep copies of
  deleted backups, so set retention with the data owner.
- Backup files: encrypt them where the chosen path supports it, and restrict
  who can read them.
- File share: require SMB (Server Message Block) encryption.
- Source and target connections: encrypt them and validate the server
  certificate. Do not use "trust server certificate". The service's TLS 1.2
  default does not by itself prove certificate validation.

An Azure SQL Database or Managed Instance target also follows the
[Azure SQL standard](../../standards/azure-sql.md). The
[Database Migration Service standard](../../standards/database-migration-service.md) covers the migration itself.

### Backup prerequisites and cutover

The service uses existing backups ([VM online tutorial][vm-on]), so the
database owner creates, checks and keeps them. Name who transfers them, with
which identity and over which path, including when they go to blob storage
outside the service.

Documented prerequisites for SQL Server on Azure VMs
([online][vm-on] and [offline][vm-off] tutorials):

- Provide full backups, and for online mode the later transaction log backups.
- Do not append several backups to one backup media. Online migration to Managed
  Instance has the same rule ([known issues][mi-issues]).
- Give the source SQL Server service account read and write access to the SMB
  share.
- For one database, keep files flat in one folder, with no nested folders. For
  several databases in one container, use a separate folder for each.
- Register the target VM with the SQL Server IaaS Agent extension in Full mode.
- A SQL Server 2012 or 2014 target needs backups in a blob container as page
  blobs. Targets of SQL Server 2008 and older are not supported.
- Keep the target VM powered on while the migration runs.

Taking backups with `CHECKSUM` lets the restore validate them ([DMS FAQ][faq]).
Before a backup-based migration, also verify these. They are unverified here
(DM-OPEN-008):

- The recovery model that online mode needs.
- An unbroken chain of full and log backups.
- The log backup schedule, and other backup jobs that could break the chain.
- File naming rules.
- Which of the VM rules above apply to a Managed Instance target.

Recommended sequence for offline migration to Managed Instance or a VM:

1. Stop application writes.
2. Take the final backup and check it.
3. Place it where the migration reads it, then start the migration.
4. Reconcile, then cut over or roll back. Keep writes to the source stopped
   until that decision.

For a VM target, the service completes its own cutover once all backups are
restored ([VM offline tutorial][vm-off]). Keep applications off the target until
reconciliation passes.

For offline migration to Azure SQL Database, stop writes before the migration
starts and keep them stopped until cutover or rollback.

For online DMS migration to SQL Server on an Azure VM, follow the [VM online tutorial][vm-on]. For Managed Instance link or Log Replay Service, use the method-specific cutover in [Start here](#start-here).

1. Start from a full backup and keep log backups arriving.
2. Stop all incoming transactions, including scheduled jobs and integrations. Confirm the source has no remaining writers.
3. Take the last log backup and place it with the others.
4. Set the source database to read-only ([VM online tutorial][vm-on]).
5. Confirm that every backup shows **Restored**.
6. Select **Complete cutover**, reconcile, then release the application.

### How to tell the migration worked

Migration status **Succeeded** is necessary but does not prove the data is
correct. For backup paths, check file statuses too. **Ignored** means a file did
not belong to a valid backup chain ([VM online tutorial][vm-on]).

Recommended minimum acceptance checks:

1. Compare object counts, including computed columns, between source and target.
2. Compare row counts per table. For SQL Database, tables with no rows are
   skipped and do not appear in monitoring ([SQL Database migration][sqldb]).
3. Compare values or checksums. The [DMS FAQ][faq] gives a basic checksum query.
4. Check `NULL` values in columns with default constraints (SQL Database).
5. Review every schema and table error in the migration details.
6. Run an application smoke test.

The data owner supplies the pass criteria.

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| SQL migration service | DM-D1 | SQL Server to Azure SQL targets. |
| SQL Server migration in Azure Arc | DM-D1, D4 | Microsoft's listed tutorial route for Managed Instance ([runtime guide][shir]). Needs the source enabled or registered with Arc. Reverse migration is not available through it ([Arc migration][arc-mi]). |
| Instance-based service | DM-D1 | Not for SQL Server sources. Use only for non-SQL scenarios listed above, after checking their retirement status. Needs a virtual network and, for some modes, the Premium tier. |
| Migration service in Azure Database for PostgreSQL | DM-D1 | Microsoft's recommended route for PostgreSQL ([tutorial][pg-tut]). See the [PostgreSQL platform](azure-database-for-postgresql-platform.md). |
| Native tools or replication | DM-D1, D4 | Consider when no scenario fits. Outside this design. |

## Security and threat model

Assets are:

- source data, backup files and logs
- migration logins, storage keys and the file share account password
- the runtime host and its registration keys
- any exported TDE certificate, private key file and password.

A formal threat model and risk acceptance are missing.

Product behaviour relevant to the assessment:

- The custom roles page says creating a migration service needs Owner or
  Contributor at subscription level. The same page also says the built-in
  SqlVM, SqlMI and SqlDB Migration Roles can create and delete service
  instances ([SQL Database custom roles][roles]). These statements are in
  tension. Test the narrower built-in role for your target first. If it fails,
  use time-bound Contributor rather than Owner for the creation only. For
  operators who run and monitor migrations, use the narrower built-in role or a
  custom role, scoped to the service, target and staging account where the role
  allows it.
- In the portal, the signed-in user needs Storage Blob Data Reader on the backup
  container ([VM online tutorial][vm-on]).
- For SQL Server on Azure VM migrations, source logins need `sysadmin`
  membership or `CONTROL SERVER` ([VM online tutorial][vm-on]).
- For SQL Database data migration, the source login needs `db_datareader` and
  `VIEW ANY DEFINITION`, and the target login needs `db_owner`
  ([SQL Database migration][sqldb]).
- For SQL Database schema migration, the source needs `db_owner`. The target
  login must be a member of `##MS_DatabaseManager##`,
  `##MS_DatabaseConnector##`, `##MS_DefinitionReader##` and
  `##MS_LoginManager##` ([SQL Database migration][sqldb]). These are elevated
  server roles, so remove them in cleanup (DM-D3).
- Data in transit uses TLS 1.2 by default. Customer-managed keys are not
  supported for the service's own data. Service-managed keys encrypt it at rest.
  Service data stays in the region of the migration resource ([DMS FAQ][faq]).
- Private endpoints are used where possible. Otherwise public endpoints carry
  communication between service layers ([DMS FAQ][faq]).
- Metadata such as server names, database names and migration progress appears
  unencrypted in service logs ([DMS FAQ][faq]). Review names for sensitive
  content.
- Always Encrypted is not supported where individual rows are copied
  ([DMS FAQ][faq]).
- Disable change data capture (CDC) on the source before schema migration to SQL
  Database, or CDC objects are copied ([SQL Database migration][sqldb]).
  Disabling it affects consumers of the source change data. Agree this first.
- TDE: the Managed Instance documentation says encrypted databases can be
  migrated with the service ([Managed Instance overview][mi]). For VM targets,
  migrate the certificate before the data ([VM online tutorial][vm-on]). The
  feature table in the [service overview][overview] shows no TDE support. Test
  before relying on it.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| DM-T1: credentials, runtime keys, TDE key material, runtime host or backup files exposed. A leaked TDE key with a backup exposes the whole database. | DM-REQ-002, GR-001, GR-002 | Keep secrets and key files in an approved secret store, transfer them encrypted, harden the host, restrict share and storage, apply DM-D3 and DM-D6. Security and platform. | Access tests absent. High-privilege logins remain a risk during migration. |
| DM-T2: incomplete or inconsistent data at cutover | DM-REQ-003 | Stop writes as DM-D4 sets out. Run the acceptance checks. Review errors (DM-D5). Data owner. | Rehearsal absent. Undetected differences remain. |
| DM-T3: migration restarts or cannot finish in the window | DM-REQ-003, 004 | Time rehearsals and plan for a reset. The 30-day job limit is a Log Replay Service limit. Whether it applies to an online migration started directly in Database Migration Service is unverified. Platform and data owner. | Timing evidence absent. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| DM-REQ-001–006 | [MySQL migration pattern](../../patterns/data/migration-standard.md), with a narrow Premium service instance module and example. | This profile excludes SQL Server. SQL migration automation and actual cutover rehearsal remain open. |
| DM-REQ-002 | [Blob Storage pattern](../../patterns/data/blob-standard.md), [Terraform example](../../../infra/terraform/examples/blob-storage/README.md) and [partial policy checks](../../../infra/policy-as-code/BlobStorage.md). | A starting point for the staging account. Its fit with migration is not tested. |

## Well-Architected Framework and evidence

Platform assessment only, not certification
([WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars)).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | DM-REQ-003, DM-D4/D5 | Keep the source recoverable. Service availability and recovery behaviour unverified. |
| Security | DM-REQ-002, DM-D2/D3/D6 | Migration needs high privilege. Limit its duration. Tests missing. |
| Cost Optimization | DM-REQ-004 | Count runtime host, staging storage, transfer and parallel running. For the instance-based service (non-SQL sources) only, Premium 4-vCore is free for 183 days from creation, then charged ([tutorial][mysql-on]). Delete it when finished. The optional SQL Server instance tracking resource is free ([overview][overview]). SQL migration service pricing is unverified. |
| Operational Excellence | DM-REQ-005, DM-D5 | Name a cutover owner and record results. A candidate MySQL migration [runbook](../../runbooks/database-migration-service-operations.md) exists (untested). SQL Server cutover runbooks remain missing. |
| Performance Efficiency | DM-REQ-004, DM-D4 | Measure source load, runtime capacity and bandwidth in rehearsal. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Confirm scenario, paths, permissions and runtime sizing. | Supply sizes, versions, features, downtime limit and classification. Own backups. | Intake unverified. |
| Rehearsal | Run a representative migration and time it. | Remediate and test the application. | No rehearsal evidence. |
| Offline migration | Confirm writes have stopped before starting. Monitor and handle failures. | Stop writes before the final backup (Managed Instance, VM) or before the migration starts (SQL Database). Keep them stopped until cutover or rollback. | SQL Server cutover runbook missing (MySQL migration [runbook](../../runbooks/database-migration-service-operations.md) exists, untested). |
| Online migration and cutover | Check the final log restore for backup-based migration, or replication lag for Managed Instance link. | Stop all source writers at cutover. Reconcile the target before opening it for writes. | SQL Server cutover runbook missing (MySQL migration [runbook](../../runbooks/database-migration-service-operations.md) exists, untested). |
| Before production use | Confirm monitoring and alerts are live on the target. | Configure and test target backup and restore, high availability and disaster recovery. | No evidence. |
| Exceptions | Record scope, risk, compensating controls, approver and expiry. | Risk owner accepts. | None evidenced. |
| Decommission | Export retained records, then complete the DM-D3 cleanup list, including temporary network changes. Delete the service, so an instance-based service does not keep charging. | Data owner authorises source retirement. | Procedure unverified. |

### Failure handling

The last accepted write determines how the team can recover from a failed cutover.

![If the target has accepted no writes and the source still holds every transaction, the source can resume. If the target has accepted writes or its state is unknown, stop writers and preserve both databases before choosing a recovery path.](../../diagrams/database-migration-cutover-recovery.drawio.svg)

Keep one database open for application writes. After the first target write, redirecting clients to the old source can lose accepted transactions. [Editable draw.io source](../../diagrams/database-migration-cutover-recovery.drawio).

A Managed Instance link has a separate reverse-failover option. SQL Server 2016 to 2019 drops the link at cutover. With SQL Server 2022 or later, check the matching Managed Instance update policy, encryption key access and whether the link will be retained. Rehearse reverse failover before counting on it. [Managed Instance link migration][link-mig].

Whether an interrupted DMS migration can resume is still unverified (DM-OPEN-012).

| Failure | Recommended response |
| --- | --- |
| Runtime host stops or restarts | Check the node and migration status. Do not cut over. Restore the host or register another node, then confirm the backup or table statuses. Up to four nodes remove the single point of failure. Before adding a node, enable **Remote access to intranet** on the first node and allow the node-to-node flow in [Network flows](#network-flows) ([Data Factory runtime guide][adf-shir]). |
| Migration fails or is cancelled | Confirm which database last accepted a write. Apply the recovery decision above, capture the error and inspect the target before retrying. |
| VM restore fails because a data file already exists | The tutorial's fix is to delete that file on the target and start again ([VM offline tutorial][vm-off]). Confirm first that the file belongs to the failed attempt. Deleting it cannot be undone. |
| Acceptance checks fail | Keep target writes closed. Confirm that the source still holds every accepted transaction before reopening it. |
| Downtime window will be exceeded | At the agreed decision time, the data owner chooses to continue or roll back. |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify migration identities, temporary source and target grants and storage keys. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify migration audit events, cutover recovery and staging-data disposal. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify scenario support, authorised write cutover and runtime drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

| Requirements | Component | Status and owner |
| --- | --- | --- |
| DM-REQ-006 | Terraform can declare `Microsoft.DataMigration/sqlMigrationServices` through the AzAPI provider ([template reference][tmpl-sql]). The AzureRM provider has `azurerm_database_migration_service` ([provider history][azurerm]). The repository module uses `Microsoft.DataMigration/services` for its MySQL-only profile. No Azure Verified Module has been identified. Its existence is unverified. | The [module](../../../infra/terraform/modules/data/database-migration-service/README.md) and [example](../../../infra/terraform/examples/database-migration-service/README.md) create a MySQL-only `Microsoft.DataMigration/services` instance. They do not implement the SQL-specific resource family or migration jobs. Engineering owns that gap. |

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| DM-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Not found. | Not found. | Not evidenced. | Verify paths, runtime host and staging access manually. |
| DM-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Not found. | Not found. | Not evidenced. | Record the storage key fallback (DM-D3). If customer-managed keys are mandatory, the service's own data cannot meet this. Record an exception or choose another route. |
| DM-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Check tags on the service, runtime host and storage. |

Manual review is not an implemented control.

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers |
| --- | --- | --- |
| Design | Sources, scenarios, contract and gaps reviewed. | Data architect and service owner. |
| Architecture approval | Threat model, trade-offs, exceptions and ownership accepted. | Architecture, security, engineering, operations. |
| Deployable | Root, versions, control tests and runbooks verified. | Engineering, security, operations. |
| Migration go-live | Rehearsal, reconciliation and rollback proven for the actual databases. Target backup and restore tested, high availability and disaster recovery configured as agreed, monitoring and alerts live. | Data owner and operators. |

## Validation checklist

- [ ] Confirm source, target, mode and service type against current sources.
- [ ] Check for computed columns (SQL Database) and `sql_variant` (online
  Managed Instance).
- [ ] Confirm backup prerequisites, owner and transfer path.
- [ ] Test network paths, logins, certificate validation and the runtime host.
- [ ] Rehearse, time and run the acceptance checks with representative data.
- [ ] Agree when writes stop, cutover criteria and rollback point.
- [ ] Test target backup, restore, high availability, monitoring and alerts.
- [ ] Remove logins, keys, certificate files, share access, runtime and staging
  data afterwards.
- [ ] Remove and verify every temporary firewall, network security group,
  private endpoint, DNS and public access change.

## Open items

| ID | Gap and action | Owner | Status |
| --- | --- | --- | --- |
| DM-OPEN-001 | Verify scenario, paths, private endpoint configuration and TDE handling. | Data and network owners | Open |
| DM-OPEN-002 | Establish deployment and policy coverage, including provider resource mapping and module availability. | Engineering and policy owners | Open |
| DM-OPEN-003 | Verify service availability, redundancy, SLA, recovery, regions, quotas and pricing. | Platform owner and evidence verifier | Open |
| DM-OPEN-004 | Verify monitoring, built-in Azure Policy definitions and which service type auto pauses. | Operations and evidence verifier | Open |
| DM-OPEN-005 | Verify which resource type "classic" covers, retirement status of classic non-SQL scenarios and the preview or GA status of each non-SQL portal activity. | Evidence verifier | Open |
| DM-OPEN-006 | Complete threat model and residual-risk acceptance. | Security owner | Open |
| DM-OPEN-007 | Record the requirement source for this platform. | Repository and platform owners | Open |
| DM-OPEN-008 | Verify the recovery model, an unbroken chain of full and log backups, log backup schedule, file naming rules, Managed Instance backup rules, cutover sequence and cutover time by service tier. | Data owner and evidence verifier | Open |
| DM-OPEN-009 | Verify the ports, authentication (including managed identity for staging storage) and routes still marked unverified or input in the flow table. Verify the backup path flows for SQL Managed Instance. Add the Azure Arc route roles, permissions, ports and paths for Managed Instance link and Log Replay Service, which this document does not cover. | Network, security and evidence verifier | Open |
| DM-OPEN-010 | Verify whether Log Replay Service limits apply to an online migration started directly in DMS, and whether DMS still offers a new Managed Instance migration in the portal. Verify whether a SQL Server 2012 source can use the Azure Arc route. | Evidence verifier | Open |
| DM-OPEN-011 | Design network flows, permissions and cutover for non-SQL sources before using them. | Data architect | Open |
| DM-OPEN-012 | Verify resume and restart behaviour after runtime host loss, failure or cancellation. | Platform owner and evidence verifier | Open |

## Related artefacts and sources

[Shared baseline](selection-platform-common.md),
[ADR catalogue](../../standards/decisions/README.md) and
[diagram standard](../../diagrams/README.md). Product statements cite the
Microsoft Learn pages linked below, checked 2026-12-08. The steps in this document have not been run as written.
Statements marked unverified have not been checked.

[adf-shir]: https://learn.microsoft.com/azure/data-factory/create-self-hosted-integration-runtime
[ads]: https://learn.microsoft.com/sql/tools/whats-happening-azure-data-studio
[arc-link-prep]: https://learn.microsoft.com/sql/sql-server/azure-arc/migration-sql-mi-prepare-link
[arc-lrs-prep]: https://learn.microsoft.com/sql/sql-server/azure-arc/migration-sql-mi-prepare-log-replay-service
[arc-lrs]: https://learn.microsoft.com/sql/sql-server/azure-arc/migrate-to-azure-sql-managed-instance-troubleshoot
[arc-mi]: https://learn.microsoft.com/sql/sql-server/azure-arc/migrate-to-azure-sql-managed-instance
[arc-prep]: https://learn.microsoft.com/sql/sql-server/azure-arc/migration-sql-database-prepare
[azurerm]: https://learn.microsoft.com/azure/developer/terraform/provider-history/provider-version-history-azurerm-2-0-0-to-2-99-0
[classic]: https://learn.microsoft.com/azure/dms/how-to-migrate-ssis-packages-managed-instance
[faq]: https://learn.microsoft.com/azure/dms/faq
[link-mig]: https://learn.microsoft.com/azure/azure-sql/managed-instance/managed-instance-link-migrate
[lrs]: https://learn.microsoft.com/azure/azure-sql/managed-instance/log-replay-service-migrate
[mi]: https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview
[mi-issues]: https://learn.microsoft.com/azure/dms/known-issues-azure-sql-db-managed-instance-online
[mongo]: https://learn.microsoft.com/azure/dms/tutorial-mongodb-cosmos-db-online
[mysql-off]: https://learn.microsoft.com/azure/dms/tutorial-mysql-azure-mysql-offline-portal
[mysql-on]: https://learn.microsoft.com/azure/dms/tutorial-mysql-azure-external-to-flex-online-portal
[overview]: https://learn.microsoft.com/azure/dms/dms-overview
[pg-native]: https://learn.microsoft.com/azure/postgresql/migrate/migration-service/overview-migration-service-postgresql
[pg-issues]: https://learn.microsoft.com/azure/dms/known-issues-azure-postgresql-online
[pg-tut]: https://learn.microsoft.com/azure/dms/tutorial-postgresql-azure-postgresql-online-portal
[roles]: https://learn.microsoft.com/data-migration/sql-server/database/custom-roles
[shir]: https://learn.microsoft.com/data-migration/sql-server/self-hosted-integration-runtime
[sql-conn]: https://learn.microsoft.com/azure/azure-sql/database/connectivity-connection-policy
[sql-pe]: https://learn.microsoft.com/azure/azure-sql/database/private-endpoint-overview
[sqldb]: https://learn.microsoft.com/data-migration/sql-server/database/database-migration-service
[status]: https://learn.microsoft.com/azure/dms/resource-scenario-status
[tmpl-sql]: https://learn.microsoft.com/azure/templates/microsoft.datamigration/sqlmigrationservices
[tmpl-svc]: https://learn.microsoft.com/azure/templates/microsoft.datamigration/2025-06-30/services
[vm-off]: https://learn.microsoft.com/data-migration/sql-server/virtual-machines/database-migration-service-offline
[vm-on]: https://learn.microsoft.com/data-migration/sql-server/virtual-machines/database-migration-service-online
