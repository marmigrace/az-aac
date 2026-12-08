---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database Migration Service platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.3 |
| Domain | Data; dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

A reusable migration capability is recommended for teams that move supported
database sources to Azure data platforms. It is a transition capability, not a
data replication, backup or recovery service. No requirement source is recorded
for this platform (DM-OPEN-007). The selection request behind the
[shared baseline](selection-platform-common.md) covers only the analytics and
storage guides, so it does not request a migration service. No business case,
source estate, target estate, funding or approval evidence has been supplied.

## Applicability and boundaries

Use for planned migrations whose source, target and mode appear in
[Supported scenarios](#supported-scenarios). This design does not cover
compatibility assessment and remediation, application changes, login and job
migration, target platform design, or ongoing replication. Plan those
separately. Downtime tolerance, migration window, region and acceptance criteria
are inputs the adopting organisation supplies.

Assume shared identity, connectivity, DNS, governance and monitoring services
can be provided. Their owners and readiness are unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Application and database teams request a migration of a listed source and target. Operating tool and API versions TBD. | Platform and consumer roles; agreement unverified. |
| Variants and prerequisites | SQL migration service, or the instance-based service for non-SQL sources only. Source version, target, mode, network path, permissions and backup location are inputs. | Platform; confirm per migration. |
| Expectations | Support hours, throughput, downtime, rollback window and charge allocation are unagreed. | Service and business owners. |
| Responsibilities | Platform provides the service, runtime, paths and access. Consumers own compatibility remediation, backups, data validation, cutover and rollback decisions. | Responsibility agreement unverified. |

## Read before designing

These points can lose data, force a restart or invalidate a plan.

- Stop application writes at the right point, or changes can be lost or mixed.
  See [Backup prerequisites and cutover](#backup-prerequisites-and-cutover).
- Database Migration Service (classic) is retired for SQL Server scenarios from
  15 March 2026 ([retirement notice][classic]).
- Azure Data Studio was retired on 28 February 2026, and target-specific tools
  replace its Azure SQL migration extension ([Data Studio retirement][ads]).
  Remove both from old runbooks.
- In Azure SQL Database migrations, `NULL` values in columns that have default
  constraints arrive as the default value ([SQL Database migration][sqldb]).
  Reconcile values, not only row counts.
- Data migration to Azure SQL Database continues after schema migration errors,
  unless the errors affect table objects. Tables with large blob columns can
  fail on timeouts ([SQL Database migration][sqldb]).
- Stopping a Log Replay Service migration to SQL Managed Instance deletes the
  restoring database, so it cannot be resumed. A job is cancelled automatically
  after 30 days ([Log Replay Service][lrs]). Apply these limits to a migration
  that Azure Arc runs through Log Replay Service. That Azure Arc creates a
  Database Migration Service job for such a migration is unverified here; check
  the [Arc troubleshooting page][arc-lrs].
- During migration to SQL Managed Instance, non-critical updates are held for up
  to 36 hours. After that, or for a critical update, a disrupted migration
  resets to a full restore ([online known issues][mi-issues]).
- PostgreSQL online migration does not process table DDL changes. Updates and
  deletes on tables without a primary key give unpredictable results
  ([PostgreSQL known issues][pg-issues]).
- Deleting a migration service instance deletes customer data immediately,
  except service logs, which are kept for six months ([DMS FAQ][faq]). Export
  results first.

## Requirements and traceability

These are design requirements. They reuse the S-REQ items of the
[shared baseline](selection-platform-common.md) as a checklist only; those
items are not evidence of a request for this platform. They are not approved
enterprise obligations.

| ID | Requirement and checklist item | Response | Acceptance and validation |
| --- | --- | --- | --- |
| DM-REQ-001 | Migrate a confirmed source, target and mode (S-REQ-001). | DM-D1 | Scenario confirmed and rehearsed; no evidence. |
| DM-REQ-002 | Limit access and network paths, and protect migration data (S-REQ-002; GR-001, GR-002). | DM-D2, DM-D3, DM-D6 | Allowed and denied access tested; no evidence. |
| DM-REQ-003 | Meet downtime and data correctness needs, with a rollback point (S-REQ-003). | DM-D4, DM-D5 | Reconciliation and rollback rehearsal; no evidence. |
| DM-REQ-004 | Plan capacity, duration and cost attribution (S-REQ-004; GR-003). | DM-D4 | Rehearsal timing and tag values; no evidence. |
| DM-REQ-005 | Operate, monitor and decommission each migration (S-REQ-005). | DM-D3, DM-D5 | Runbooks and cleanup record; no evidence. |
| DM-REQ-006 | Trace implementation and controls before promotion (S-REQ-006). | [Deployment](#deployment-and-guardrails) | None exists. |

DM-D records below are local recommendations, not ADRs.

## Supported scenarios

Microsoft documents more than one service shape. The SQL migration service is
the resource type `Microsoft.DataMigration/sqlMigrationServices`
([template reference][tmpl-sql]) and currently supports SQL modernisation to
Azure ([overview][overview]). A different type,
`Microsoft.DataMigration/services`, is an instance joined to a virtual network
subnet ([template reference][tmpl-svc]). Which resource type the retired
"classic" name covers is unverified (DM-OPEN-005). Do not use the
instance-based service for SQL Server sources.

### SQL Server sources

Supported sources are SQL Server 2008 and later ([DMS FAQ][faq]).

| Target | Offline | Online |
| --- | --- | --- |
| Azure SQL Database | Supported ([scenario status][status]) | Not available ([SQL Database migration][sqldb]) |
| SQL Managed Instance | Supported ([scenario status][status]) | Supported ([scenario status][status]) |
| SQL Server on Azure VMs | Supported ([scenario status][status]) | Supported ([scenario status][status]) |

Migration to Azure SQL Database through the Azure Arc portal experience is in
preview ([preparation][arc-prep]). That status applies to the portal route, not
to the Database Migration Service scenario above.

### Other sources

Check the status of each non-SQL scenario on the
[scenario status page][status] before planning it. This design records only the
following constraints.

| Source | Constraint |
| --- | --- |
| PostgreSQL | Microsoft recommends the migration service in Azure Database for PostgreSQL over the classic DMS route ([tutorial][pg-tut]). For online migration through DMS, the lowest source version is 9.4, the highest target version is 14.9, and one service migrates up to 1 TB ([known issues][pg-issues]). |
| MySQL | Offline migration needs the Premium pricing tier ([offline tutorial][mysql-off]). |
| MongoDB | Migration to a serverless Azure Cosmos DB for MongoDB account is not supported ([online tutorial][mongo]). |
| Oracle | Not assessed here. |

Online migration on the instance-based service needs the Premium tier
([DMS FAQ][faq]).

## Platform architecture

### Topology and flows

[Editable source](../../diagrams/database-migration-service-platform-logical.mmd).
Recommended logical view for SQL Server sources, version 0.3, 2026-12-08; owner
TBD. Not rendered or visually reviewed; generic shapes.

```mermaid
flowchart LR
  operators["External: migration operators"]
  subgraph source["Trust boundary: source environment"]
    sql["External: source SQL Server"]
    share["Optional: backup file share"]
    shir["Optional: self-hosted integration runtime host"]
  end
  subgraph azure["Trust boundary: Azure subscription"]
    dms["Recommended: SQL migration service"]
    staging["Optional: staging blob container"]
    vmmi["External: SQL Managed Instance or SQL Server on Azure VM"]
    sqldb["External: Azure SQL Database"]
  end

  operators -->|"create and monitor migrations"| dms
  shir -->|"outbound 443"| dms
  shir -->|"read backups, outbound 445"| share
  sql -->|"existing backup files"| share
  shir -->|"upload backups, port unverified"| staging
  staging -->|"restore"| vmmi
  shir -->|"read data, port unverified"| sql
  shir -->|"copy data, port unverified"| sqldb
```

Text view: operators create and monitor migrations in the migration service.
For SQL Managed Instance and SQL Server on Azure VMs, the service restores
existing backups. Those backups come from a file share, through a self-hosted
integration runtime, or already sit in a blob container. The view assumes the
runtime host uploads the files from the share; verify this. For Azure SQL
Database, the runtime host copies data from source to target. Only one of these
paths applies to a given migration.

### Network flows

Do not build firewall rules from the diagram alone. Complete every unverified
cell first (DM-OPEN-009). Public or private routing is an input; GR-001 makes
private the default where supported.

| Path and initiator | Destination | Port | Authentication | Route |
| --- | --- | --- | --- | --- |
| Backup: runtime host | Migration service's data factory endpoint | 443 outbound ([VM online tutorial][vm-on]) | Runtime registration key; unverified | Unverified |
| Backup: runtime host | File share | 445 outbound ([VM online tutorial][vm-on]) | Share account | Source network |
| Backup: runtime host, assumed | Staging blob container | Unverified | Storage account key unless another method is verified (DM-D3) | Input |
| Backup: restore into the target | Staging blob container | Unverified | Unverified | Input; see the private endpoint rule below |
| SQL Database: runtime host | Migration service | Unverified for this path | Runtime registration key; unverified | Unverified |
| SQL Database: runtime host | Source SQL Server | Unverified; confirm the instance's port | Source login | Source network |
| SQL Database: runtime host | Azure SQL Database | Unverified | Target login | Input |

### Components and interfaces

| Block | Product behaviour to design for | Requirements |
| --- | --- | --- |
| Backup and restore path | Managed Instance and VM targets use backup and restore ([DMS FAQ][faq]). The service does not take or start backups; it uses existing backup files ([VM online tutorial][vm-on]). | DM-REQ-001, 003 |
| Integration runtime for file shares | Needed to reach backups on an on-premises network share ([runtime guide][shir]), with outbound port 445 to the share and 443 to the service's data factory endpoint ([VM online tutorial][vm-on]). Not needed when backups are already in a blob container ([VM online tutorial][vm-on]). | DM-REQ-002 |
| Integration runtime for SQL Database | The runtime host is the compute for the data copy. Schema migration needs runtime version 5.37 or later ([SQL Database migration][sqldb]). | DM-REQ-004 |
| Runtime scale | Up to 10 concurrent database migrations per runtime on one computer; scale to four nodes or use separate instances. A runtime created in Azure Data Factory cannot be reused ([runtime guide][shir]). | DM-REQ-004 |
| Staging storage | Create the account in the same region as the migration service ([VM online tutorial][vm-on]). A private endpoint on it must be in the same virtual network as the SQL Server target ([VM online tutorial][vm-on]). | DM-REQ-002 |
| Service limits | Each service creates a data factory, so factory limits apply per service. Limit is 10,000 concurrent migrations per service ([SQL Database migration][sqldb]). | DM-REQ-004 |
| VM target | At most 100 databases to the same Azure VM; existing databases cannot be overwritten; high availability and disaster recovery are not configured for you ([VM offline tutorial][vm-off]). | DM-REQ-001, 003 |
| Instance-based service | Needs a virtual network ([DMS FAQ][faq]); VPN or ExpressRoute connectivity to on-premises sources is expected but unverified here. Network security group rules must not block port 443 to the `ServiceBus`, `Storage` and `AzureMonitor` service tags ([DMS FAQ][faq]). | DM-REQ-002 |

A stopped service, or one inactive for 24 hours, is unavailable until restarted
([DMS FAQ][faq]). Which service shape this applies to is unverified.

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies placement; platform places the service and staging account. | Region and quotas unverified. |
| Identity | Identity team supplies operator identities; database owners grant source and target logins. | Role design and review unverified. |
| Networking | Network team provides paths, firewall rules and DNS to source, share, staging and target. | End-to-end tests missing. |
| Governance | Governance sets tags and exceptions; consumers supply classification and residency needs. | Policy scope unverified. |
| Monitoring | Operators watch migration status; the service returns the latest known status at each refresh ([VM online tutorial][vm-on]). | Diagnostic settings, metrics and alerts unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| DM-D1 | DM-REQ-001 | Assess the source and confirm source version, target and mode first. For SQL Managed Instance, also compare other routes such as Managed Instance link and native restore. Check multiple log files: they are not supported for online migration to Managed Instance ([known issues][mi-issues]). | Recommended; data architect, authority unverified. |
| DM-D2 | DM-REQ-002 | Design every path and prefer private connectivity (GR-001). Prefer backups already in blob storage where that avoids a runtime host. This moves the transfer step outside the service, so name its owner, identity and network path. | Recommended; network and security owners unverified. |
| DM-D3 | DM-REQ-002, 005 | Use time-limited logins and grants. Use a managed identity for the staging account if support is verified (unverified here). Otherwise record the account key as the GR-002 fallback: approved secret store, named readers, rotation time and access monitoring. Afterwards remove logins, share access and the runtime, regenerate or revoke runtime registration keys, and delete exported certificate files. Rotate the staging account key, or delete the account if no longer needed ([VM online tutorial][vm-on]). | Recommended; security owner unverified. |
| DM-D4 | DM-REQ-003, 004 | Choose offline where the downtime window covers the whole migration; writes stop before it starts and stay stopped until cutover or rollback. Choose online to shorten downtime to cutover where supported; it adds a longer running dependency and more restart exposure. Cutover time may differ by target service tier, including Business Critical Managed Instance (unverified); measure it in rehearsal. | Recommended; data and service owners unverified. |
| DM-D5 | DM-REQ-003, 005 | Define reconciliation, cutover criteria and rollback point before starting. Keep the source recoverable until acceptance. This design does not return writes made on the target to the source. | Recommended; data owner unverified. |
| DM-D6 | DM-REQ-002 | Protect migration data to at least the [baseline below](#migration-data-baseline). Record any shortfall as a GR-001 or GR-002 exception with approver and review or expiry date. | Recommended; security owner unverified. |

### Migration data baseline

These are design requirements. Their compatibility with each migration path is
unverified, so prove them in rehearsal.

- Staging account: public network access disabled, or tightly restricted under a
  GR-001 exception. No anonymous access.
- Backup files: encrypt them where the chosen path supports it, and restrict
  who can read them.
- File share: require SMB encryption.
- Source and target connections: encrypt them and validate the server
  certificate. Do not use "trust server certificate". The service's TLS 1.2
  default does not by itself prove certificate validation.

### Backup prerequisites and cutover

The service uses existing backups ([VM online tutorial][vm-on]), so the
database owner creates, checks and keeps them. Name who transfers them, with
which identity and over which path, including when they go to blob storage
outside the service.

Before a backup-based migration, verify these against the current tutorial for
the target. The product requirements are unverified here (DM-OPEN-008).

- The recovery model that online mode needs.
- An unbroken chain of full and log backups, and the log backup schedule.
- Checksum, file naming and folder layout rules, and where files must be put.
- Other backup jobs that could break the chain.

Recommended sequence for offline migration to Managed Instance or a VM:

1. Stop application writes.
2. Take the final backup and check it.
3. Place it where the migration reads it, then start the migration.
4. Reconcile, then cut over or roll back. Keep writes to the source stopped
   until that decision.

For offline migration to Azure SQL Database, stop writes before the migration
starts and keep them stopped until cutover or rollback.

Recommended sequence for online migration:

1. Start from a full backup and keep log backups arriving.
2. At cutover, stop application writes.
3. Take the last log backup and place it with the others.
4. Confirm that it has been restored.
5. Complete the cutover, reconcile, then release the application.

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| SQL migration service | DM-D1 | SQL Server to Azure SQL targets. |
| Instance-based service | DM-D1 | Not for SQL Server sources. Use only for non-SQL scenarios listed above, after checking their retirement status. Needs a virtual network and, for some modes, the Premium tier. |
| Migration service in Azure Database for PostgreSQL | DM-D1 | Microsoft's recommended route for PostgreSQL ([tutorial][pg-tut]). See the [PostgreSQL platform](azure-database-for-postgresql-platform.md). |
| Native tools or replication | DM-D1, D4 | Consider when no scenario fits; outside this design. |

## Security and threat model

Assets are source data, backup files, migration logins, storage keys, the file
share account password, integration runtime registration keys, any exported TDE
certificate, private key file and password, the runtime host and logs. A formal
threat model and risk acceptance are missing.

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
- For SQL Server on Azure VM migrations, source logins need `sysadmin`
  membership or `CONTROL SERVER` ([VM online tutorial][vm-on]).
- For SQL Database data migration, the source login needs `db_datareader` and
  `VIEW ANY DEFINITION`, and the target login needs `db_owner`
  ([SQL Database migration][sqldb]).
- Data in transit uses TLS 1.2 by default. Customer-managed keys are not
  supported for the service's own data; service-managed keys encrypt it at rest.
  Service data stays in the region of the migration resource ([DMS FAQ][faq]).
- Private endpoints are used where possible; otherwise public endpoints carry
  communication between service layers ([DMS FAQ][faq]).
- Metadata such as server names, database names and migration progress appears
  in service logs ([DMS FAQ][faq]). Review names for sensitive content.
- Always Encrypted is not supported where individual rows are copied
  ([DMS FAQ][faq]).
- Disable change data capture on the source before schema migration to SQL
  Database, or CDC objects are copied ([SQL Database migration][sqldb]).
  Disabling it affects consumers of the source change data; agree this first.
- Transparent data encryption (TDE): the Managed Instance documentation says
  encrypted databases can be migrated with the service
  ([Managed Instance overview][mi]). For VM targets, migrate the certificate
  before the data ([VM online tutorial][vm-on]). The feature table in the
  [service overview][overview] shows no TDE support. Test before relying on it.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| DM-T1: credentials, runtime keys, TDE key material, runtime host or backup files exposed. A leaked TDE key with a backup exposes the whole database. | DM-REQ-002; GR-001, GR-002 | Keep secrets and key files in an approved secret store, transfer them encrypted, harden the host, restrict share and storage, apply DM-D3 and DM-D6; security and platform. | Access tests absent; high-privilege logins remain a risk during migration. |
| DM-T2: incomplete or inconsistent data at cutover | DM-REQ-003 | Stop writes as DM-D4 sets out; reconcile schema, rows and values; review errors (DM-D5); data owner. | Rehearsal absent; undetected differences remain. |
| DM-T3: migration restarts or cannot finish in the window | DM-REQ-003, 004 | Time rehearsals and plan for a reset. The 30-day job limit is a Log Replay Service limit; whether it applies to Database Migration Service online migration is unverified. Platform and data owner. | Timing evidence absent. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| DM-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable for migration. | Engineering and architecture owners decide whether a repeatable migration pattern is needed. |

## Well-Architected Framework and evidence

Platform assessment only, not certification
([WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars)).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | DM-REQ-003, DM-D4/D5 | Keep the source recoverable. Service availability and recovery behaviour unverified. |
| Security | DM-REQ-002, DM-D2/D3/D6 | Migration needs high privilege; limit its duration. Tests missing. |
| Cost Optimization | DM-REQ-004 | Count runtime host, staging storage, transfer and parallel running. The Premium 4-vCore instance is free for 183 days from creation, then charged ([tutorial][mysql-on]). The optional SQL Server instance tracking resource is free ([overview][overview]). SQL migration service pricing is unverified. |
| Operational Excellence | DM-REQ-005, DM-D5 | Name a cutover owner and record results; runbooks missing. |
| Performance Efficiency | DM-REQ-004, DM-D4 | Measure source load, runtime capacity and bandwidth in rehearsal. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Confirm scenario, paths, permissions and runtime sizing. | Supply sizes, versions, features, downtime limit and classification. Own backups. | Intake unverified. |
| Rehearsal | Run a representative migration and time it. | Remediate and test the application. | No rehearsal evidence. |
| Offline migration | Confirm writes have stopped before starting; monitor and handle failures. | Stop writes before the final backup (Managed Instance, VM) or before the migration starts (SQL Database). Keep them stopped until cutover or rollback. | Runbook missing. |
| Online migration and cutover | Monitor progress; confirm the last log backup is restored before completing cutover. | Keep log backups arriving; stop writes, take the last log backup, reconcile, decide cutover or rollback. | Runbook missing. |
| Before production use | Confirm monitoring and alerts are live on the target. | Configure and test target backup and restore, high availability and disaster recovery. | No evidence. |
| Exceptions | Record scope, risk, compensating controls, approver and expiry. | Risk owner accepts. | None evidenced. |
| Decommission | Remove logins, share access, runtime and its keys, exported certificate files, staging data and service when retained records are exported. | Data owner authorises source retirement. | Procedure unverified. |

## Deployment and guardrails

| Requirements | Component | Status and owner |
| --- | --- | --- |
| DM-REQ-006 | Terraform can declare `Microsoft.DataMigration/sqlMigrationServices` through the AzAPI provider ([template reference][tmpl-sql]). The AzureRM provider has `azurerm_database_migration_service` ([provider history][azurerm]); which resource type it creates is unverified. No Azure Verified Module has been identified; its existence is unverified. | This repository has no migration module, root or pipeline; engineering owner. |

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| DM-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | Not found. | Not found. | Not evidenced. | Verify paths, runtime host and staging access manually. |
| DM-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Not found. | Not found. | Not evidenced. | Record the storage key fallback (DM-D3). If customer-managed keys are mandatory, the service's own data cannot meet this; record an exception or choose another route. |
| DM-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Check tags on the service, runtime host and storage. |

Manual review is not an implemented control.

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner; all remain open.

| Gate | Evidence needed | Reviewers |
| --- | --- | --- |
| Design | Sources, scenarios, contract and gaps reviewed. | Data architect and service owner. |
| Architecture approval | Threat model, trade-offs, exceptions and ownership accepted. | Architecture, security, engineering, operations. |
| Deployable | Root, versions, control tests and runbooks verified. | Engineering, security, operations. |
| Migration go-live | Rehearsal, reconciliation and rollback proven for the actual databases. Target backup and restore tested, high availability and disaster recovery configured as agreed, monitoring and alerts live. | Data owner and operators. |

## Validation checklist

- [ ] Confirm source, target, mode and service shape against current sources.
- [ ] Confirm backup prerequisites, owner and transfer path.
- [ ] Test network paths, logins, certificate validation and the runtime host.
- [ ] Rehearse, time and reconcile with representative data.
- [ ] Agree when writes stop, cutover criteria and rollback point.
- [ ] Test target backup, restore, high availability, monitoring and alerts.
- [ ] Remove logins, keys, certificate files, share access, runtime and staging
  data afterwards.

## Open items

| ID | Gap and action | Owner | Status |
| --- | --- | --- | --- |
| DM-OPEN-001 | Verify scenario, paths, private endpoint configuration and TDE handling. | Data and network owners | Open |
| DM-OPEN-002 | Establish deployment and policy coverage, including provider resource mapping and module availability. | Engineering and policy owners | Open |
| DM-OPEN-003 | Verify service availability, redundancy, SLA, recovery, regions, quotas and pricing. | Platform owner and evidence verifier | Open |
| DM-OPEN-004 | Verify monitoring, built-in Azure Policy definitions and which shape auto pauses. | Operations and evidence verifier | Open |
| DM-OPEN-005 | Verify which resource type "classic" covers, retirement status of classic non-SQL scenarios and the preview or GA status of each non-SQL portal activity. | Evidence verifier | Open |
| DM-OPEN-006 | Complete threat model and residual-risk acceptance. | Security owner | Open |
| DM-OPEN-007 | Record the requirement source for this platform. | Repository and platform owners | Open |
| DM-OPEN-008 | Verify backup prerequisites per target and mode, the cutover sequence and cutover time by service tier. | Data owner and evidence verifier | Open |
| DM-OPEN-009 | Verify the upload path, ports, authentication (including managed identity for staging storage) and routes in the flow table. | Network, security and evidence verifier | Open |
| DM-OPEN-010 | Verify the link between Azure Arc, Log Replay Service and Database Migration Service, and the instance-based service's on-premises connectivity requirement. | Evidence verifier | Open |

## Related artefacts and sources

[Shared baseline](selection-platform-common.md),
[ADR catalogue](../../adrs/README.md) and
[diagram standard](../../diagrams/README.md). Product statements cite the
Microsoft Learn pages linked below, checked 2026-12-08 and not tested in Azure.
Statements marked unverified have not been checked.

[ads]: https://learn.microsoft.com/sql/tools/whats-happening-azure-data-studio
[arc-lrs]: https://learn.microsoft.com/sql/sql-server/azure-arc/migrate-to-azure-sql-managed-instance-troubleshoot
[arc-prep]: https://learn.microsoft.com/sql/sql-server/azure-arc/migration-sql-database-prepare
[azurerm]: https://learn.microsoft.com/azure/developer/terraform/provider-history/provider-version-history-azurerm-2-0-0-to-2-99-0
[classic]: https://learn.microsoft.com/azure/dms/how-to-migrate-ssis-packages-managed-instance
[faq]: https://learn.microsoft.com/azure/dms/faq
[lrs]: https://learn.microsoft.com/azure/azure-sql/managed-instance/log-replay-service-migrate
[mi]: https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview
[mi-issues]: https://learn.microsoft.com/azure/dms/known-issues-azure-sql-db-managed-instance-online
[mongo]: https://learn.microsoft.com/azure/dms/tutorial-mongodb-cosmos-db-online
[mysql-off]: https://learn.microsoft.com/azure/dms/tutorial-mysql-azure-mysql-offline-portal
[mysql-on]: https://learn.microsoft.com/azure/dms/tutorial-mysql-azure-external-to-flex-online-portal
[overview]: https://learn.microsoft.com/azure/dms/dms-overview
[pg-issues]: https://learn.microsoft.com/azure/dms/known-issues-azure-postgresql-online
[pg-tut]: https://learn.microsoft.com/azure/dms/tutorial-postgresql-azure-postgresql-online-portal
[roles]: https://learn.microsoft.com/data-migration/sql-server/database/custom-roles
[shir]: https://learn.microsoft.com/data-migration/sql-server/self-hosted-integration-runtime
[sqldb]: https://learn.microsoft.com/data-migration/sql-server/database/database-migration-service
[status]: https://learn.microsoft.com/azure/dms/resource-scenario-status
[tmpl-sql]: https://learn.microsoft.com/azure/templates/microsoft.datamigration/sqlmigrationservices
[tmpl-svc]: https://learn.microsoft.com/azure/templates/microsoft.datamigration/2025-06-30/services
[vm-off]: https://learn.microsoft.com/data-migration/sql-server/virtual-machines/database-migration-service-offline
[vm-on]: https://learn.microsoft.com/data-migration/sql-server/virtual-machines/database-migration-service-online
