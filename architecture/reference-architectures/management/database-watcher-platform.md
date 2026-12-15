---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-03-31
---

# Database watcher platform reference architecture

**Do not adopt Database watcher. It is a preview service that retires on
30 April 2027 and will not reach general availability. Since 9 November 2026,
you cannot create watchers or edit existing ones** [DW-SRC-001].

Database watcher is a managed service that monitors Azure SQL Database and
Azure SQL Managed Instance. This design covers only running existing watchers
until then, migrating their users and offboarding them.

- **Is this for you?** Only if you already have a watcher.
- **What to decide:** the replacement monitoring (DW-D2), what raises alerts
  (DW-D6), and what history to keep (DW-D4).
- **What to do next:** list your watchers with step 1 of the
  [migration and offboarding sequence](#migration-and-offboarding-sequence).
- **Check early:** Microsoft has announced it will turn on the replacement
  collection for existing Azure SQL databases. See
  [Migration to Database Hub](#migration-to-database-hub).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Migration and offboarding only. Not deployable |
| Version | 0.3 |
| Domain | Management, with data, identity, networking and security dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | 2026-12-08. DW-SRC-001 to 009 checked in a separate evidence pass on that date. DW-SRC-010 and 011 only read while editing. No design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. **Inference**
marks a reading of the sources that no source states. Other cited statements
describe documented behaviour, which has not been tested in Azure. Keys such as
`DW-SRC-001` are listed under [Related artefacts and sources](#related-artefacts-and-sources).

Terms used here:

- **Watcher:** the Azure resource that collects the monitoring data.
- **Data store:** the Azure Data Explorer database, or Real-Time Analytics
  database in Microsoft Fabric, that holds the data. An Eventhouse is the
  Fabric resource that holds such a database.
- **KQL:** Kusto Query Language, used to query the data store.
- **Database Hub:** the Microsoft Fabric experience that Microsoft recommends
  as the replacement.
- **Activator:** the Fabric feature that detects conditions in data and raises
  alerts or other actions, including from a Real-Time Dashboard
  ([overview](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/data-activator/activator-introduction)).
- **Query Store:** the feature on the SQL database that holds query text, plans
  and per-query statistics.

## Problem

Teams that monitor Azure SQL Database or Azure SQL Managed Instance with
Database watcher will lose collection at retirement. Existing watchers continue
operating and collecting data until then. At retirement they enter a stopped
state, stop collecting data and cannot be started after that date
[DW-SRC-001]. Their data stores, alert rules and access grants do not all
go away with them.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Retirement on 30 April 2027. Create and edit blocked since 9 November 2026 | DW-SRC-001 | Documented |
| Alerts must be recreated and tested before retirement | DW-SRC-001 | Microsoft advice |
| Data stores keep running and can keep charging | DW-SRC-001 | Documented |
| Leftover access and public network settings | GR-001, GR-002 | Repository guardrails |

## Benefits

Expected, not measured:

- no unplanned monitoring gap
- required history kept
- no unused access, endpoints or charges left behind.

## Scope

### Applicability

Use this design only where a watcher already exists. Where none exists, one
cannot be created. Choose another monitoring option.

### Inclusions

Inventory, replacement assessment, alert and history migration, access and
resource removal.

### Exclusions

- New watcher design.
- Database Hub platform design.
- SQL performance tuning, which database owners do.
- Azure Monitor alerting design. See the
  [Azure Monitor platform](azure-monitor-platform.md).

### Backlog

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Design for the replacement monitoring capability | DW-OPEN-002 | Database platform owner, TBD |
| Mark this document historical after offboarding and retain its evidence | DW-OPEN-001 | Architecture owner, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Database owners keep existing dashboards and alerts until cutover. No new consumers. | Platform and database owners. Agreement unverified. |
| Variants and prerequisites | Existing watchers only. Replacement prerequisites are listed under migration. | Platform owner. |
| Service expectations | Preview features "aren't subject to SLAs" [DW-SRC-001]. Cutover date TBD. | Platform owner. No commitment. |
| Ownership and boundaries | Platform runs the transition. Database owners confirm the replacement shows what they need. | Hand-offs unverified. |

## Requirements and traceability

These requirements apply to this design only. They are not approved enterprise
obligations. The [Database watcher standard](../../standards/database-watcher.md) defines migration-only requirements. Adoption of new watchers remains excluded.

| Source ID | Source | Verification status |
| --- | --- | --- |
| DW-SRC-000 | Request to author a migration and offboarding design | Not a versioned record. Business requirements unverified |
| DW-SRC-001 to 008 | Microsoft Learn pages listed at the end | Checked 2026-12-08. Not tested in Azure |
| DW-SRC-009 | Microsoft Tech Community blog, **not Microsoft Learn** | Read on 2026-12-08. Treat wording as paraphrase except where quoted |
| DW-SRC-010, 011 | Microsoft Learn pages used for procedures | Read on 2026-12-08. Registered as candidates only, unapproved |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| DW-REQ-001 | Replace needed monitoring before retirement (DW-SRC-001) | Signal list and cutover date TBD | DW-D1, DW-D2 | Comparison test missing |
| DW-REQ-002 | Replace needed alerts (DW-SRC-001) | Each needed alert fires and notifies | DW-D3, DW-D6 | Delivery test missing |
| DW-REQ-003 | Keep required history (DW-SRC-000) | Retention obligation TBD | DW-D4 | Export and read-back missing |
| DW-REQ-004 | Remove unneeded access, endpoints and resources (GR-001, GR-002) | Nothing unexplained remains and charges stop | DW-D5 | Removal evidence missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.3,
2026-12-08. Owner TBD. They have not been rendered or visually reviewed and use
generic shapes. Dotted arrows are migration or removal steps.

### Context and logical view

**Database watcher migration, context and logical view.** Status: existing
service retiring, replacement recommended for assessment.
[Source](../../diagrams/database-watcher-platform-logical.mmd).

```mermaid
flowchart LR
  targets["External: Azure SQL targets"]
  watcher["Retiring: watcher"]
  store["Existing: watcher data store"]
  users["External: database owners"]
  rules["Existing: alert rules and any Activator alerts"]
  hub["Assess: Database Hub in Fabric (preview monitoring)"]
  acceptance["Database owner: target and signal acceptance"]
  newalerts["Recommended: replacement alerts"]
  archive["Recommended: history export"]

  watcher -->|"collect from"| targets
  watcher -->|"ingest"| store
  users -->|"view dashboards"| watcher
  rules -->|"query"| store
  store -.->|"export before deletion"| archive
  targets -.->|"enable performance monitoring"| hub
  hub -.->|"source if chosen, DW-D6"| newalerts
  newalerts -.->|"test delivery"| acceptance
  acceptance -.->|"approve retiring old alerts"| rules
  users -.->|"validate signals and exact resource IDs"| hub
  users -->|"confirm required coverage"| acceptance
```

Text description: today a watcher collects from SQL targets into a data store,
which dashboards and alert rules read. The migration exports needed history,
assesses Database Hub against required signals, and replaces needed alerts. The
source of the replacement alerts is not decided (DW-D6). Database Hub is one
option.

### Deployment view

**Database watcher estate, deployment view.** Status: existing placement is
adopter specific, so it is shown generically.
[Source](../../diagrams/database-watcher-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph tenant["One Microsoft Entra tenant"]
    subgraph sub["Watcher subscription (adopter input)"]
      watcher["Retiring: watcher and its identity"]
      mpe["Optional: managed private endpoints"]
      vault["Optional: Key Vault for SQL authentication"]
      alerts["Existing: alert rules and action groups"]
    end
    store["Existing: Data Explorer cluster or Fabric Real-Time Analytics, may be shared"]
    sql["External: SQL targets in any subscription"]
  end

  watcher -->|"collect"| sql
  watcher -->|"ingest"| store
  watcher -->|"private option"| mpe
  watcher -->|"read secret"| vault
  alerts -->|"query"| store
```

Text description: the watcher, its identity, optional private endpoints and
optional Key Vault serve targets that may be in other subscriptions of the same
tenant. The data store is a separate resource that outlives the watcher.

The view shows one tenant, but a data store can be shared further. Watchers in
several tenants can use one Real-Time Analytics database, or one database on a
free Data Explorer cluster [DW-SRC-003]. One user-assigned identity can also
serve several watchers [DW-SRC-002].

## Variants and key decisions

No decision is accepted.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DW-D1 | DW-REQ-001 | Create no new dependency on Database watcher. Teams without a watcher must use another option, because creation is blocked. | Recommended. DW-SRC-001 | TBD |
| DW-D2 | DW-REQ-001 | Assess Database Hub first, as Microsoft recommends, and move needed signals well before 30 April 2027. Fill gaps with another option. Running both adds cost. | Recommended. DW-SRC-001, 005 to 008 | TBD |
| DW-D3 | DW-REQ-002 | Recreate and test needed alerts, then disable or delete old rules. Retirement does not delete them. | Recommended. DW-SRC-001, 009 | TBD |
| DW-D4 | DW-REQ-003 | Before any deletion, and before data ages out, export required history, or keep the data store with an owner and check or raise its retention. Retention settings still apply after retirement. Database Hub does not hold watcher history for you: its telemetry retention is up to seven days. Keeping a store keeps its charges. | Recommended. DW-SRC-001, 003, 007 | TBD |
| DW-D5 | DW-REQ-004 | Delete the watcher after cutover, then remove remaining access, endpoints and resources. | Recommended. DW-SRC-002 | TBD |
| DW-D6 | DW-REQ-002 | Choose what the replacement alerts evaluate and which service runs them. See the [alert options](#alert-options). Decide early enough to build and test before 30 April 2027. The latest decision date is TBD. | Open. No route verified or tested | TBD |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| Database Hub | DW-REQ-001, DW-D2 | Signals, regions and preview terms are acceptable | Gaps listed below |
| Query Store | DW-REQ-001, DW-D2 | Query text, plans or per-query statistics are needed [DW-SRC-007] | Not a fleet view |
| Another monitoring product or Azure Monitor design | DW-REQ-001, 002 | Hub gaps matter | Not assessed here |
| Do nothing | DW-REQ-001 to 004 | Never recommended | Collection stops. Resources and charges remain |

No exception is approved. Retirement is a product date. An internal exception
cannot extend it.

**If Database Hub does not fit** a needed signal, region, cloud or
private-access rule, do not wait for it:

1. The database platform owner (unassigned) records the gap.
2. The same owner assesses Query Store, an Azure Monitor design and other
   monitoring products against that gap. None is assessed here.
3. The owner chooses by a date the adopter sets. The date must leave time to
   build and test before 30 April 2027.

## Platform design

### What an existing watcher contains

- It is a managed monitoring solution for Azure SQL Database and SQL Managed
  Instance [DW-SRC-001]. It is not for other SQL offerings, custom datasets,
  extended events, or choosing datasets or collection frequency
  [DW-SRC-003].
- Data goes to Azure Data Explorer or Real-Time Analytics in Microsoft Fabric,
  and dashboards use Azure Workbooks [DW-SRC-001]. A watcher has only one data
  store [DW-SRC-002].
- Targets can be in any subscription in the same Microsoft Entra tenant
  [DW-SRC-001].
- Limits are 100 SQL targets per watcher and 20 watchers per subscription. High
  availability replicas count as separate targets [DW-SRC-001].
- Default data retention in a new database is 365 days, with no upper limit
  [DW-SRC-002].
- Watcher regions are Australia Central, Australia East, Australia Southeast,
  Canada Central, Canada East, Central US, East US, East US 2, North Central
  US, West US, Japan West, Korea Central, Southeast Asia, Germany West Central,
  North Europe, West Europe, Sweden Central and UK South [DW-SRC-001].

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Watcher | Existing collection, DW-REQ-001 | No create or edit | Platform. DW-SRC-001 |
| Data store | History, DW-REQ-003 | KQL. Separate resource | Platform and data owners. DW-SRC-001, 002 |
| Alert rules | Notification, DW-REQ-002 | Azure Monitor log alerts and action groups | Operations. DW-SRC-004 |
| Replacement | Signals and alerts, DW-REQ-001, 002 | Database Hub or other | Database platform owner, unassigned |

### Identity and network of existing watchers

You need this to know what to remove.

- **Microsoft recommends** Microsoft Entra authentication with the watcher's
  managed identity. SQL authentication is supported and needs Key Vault
  [DW-SRC-001].
- SQL Database grants use the server roles `##MS_ServerPerformanceStateReader##`,
  `##MS_DefinitionReader##` and `##MS_DatabaseConnector##`. Managed Instance
  uses listed server permissions and `msdb` SELECT grants [DW-SRC-001].
- A watcher disconnects if permissions are insufficient, or if unnecessary
  permissions are granted [DW-SRC-001].
- There are no watcher-specific roles. Viewing needs Reader and managing needs
  Contributor or Owner. Dashboards need Reader on the watcher and Viewer on the
  data store database [DW-SRC-003].
- Private connectivity uses managed private endpoints that the resource owner
  approves. It is not available for connections to Real-Time Analytics
  [DW-SRC-001].
- Public connectivity needs these openings [DW-SRC-001]:
  - SQL Database servers allow connections from all Azure services.
  - Managed Instance exposes its public endpoint with inbound TCP 3342 from
    `AzureCloud`.
  - Data Explorer or Key Vault allows all networks.

**These public openings are broad and stay in place until cutover.**
**Recommended:** record a time-bound
[GR-001](../../standards/all-resources/GR-001-network-isolation.md) exception
for each one:

- the reason and compensating controls
- the accountable approver
- an expiry at cutover, and no later than 30 April 2027
- monitoring of authentication and access on the exposed resource.

### Running until cutover

- Existing watchers continue operating and collecting data until retirement
  [DW-SRC-001].
- **Inference, unchecked:** because edits are blocked, fixes that need a
  configuration change are likely unavailable. Examples are adding targets,
  changing identity or adding endpoints. The sources do not say whether stop and
  start still work between 9 November 2026 and 30 April 2027. Do not stop a
  watcher you still depend on.
- Deleting a managed private endpoint stops data collection [DW-SRC-002]. Do
  not remove endpoints before cutover.
- Collection errors are a known issue and are not exposed [DW-SRC-001].
  **Recommended:** monitor data freshness in the data store.
- No zone or regional failover statement was found for Database watcher.

To check freshness, open the **Ingestion statistics** link on a watcher
dashboard, which shows ingestion latency for each dataset [DW-SRC-001]. For SQL
databases, you can also run this query on the data store. Set `maxAge` to your
own threshold. The table and column names come from [DW-SRC-010]. The query has
not been run.

```kusto
let maxAge = 15m; // example only, set your own threshold
sqldb_database_resource_utilization
| summarize LastSampleUTC = max(sample_time_utc) by logical_server_name, database_name, replica_type
| where LastSampleUTC < ago(maxAge)
```

A returned row is a stale target. A target that never sent data does not
appear, so compare the results with your target list. Elastic pools and managed
instances use other tables [DW-SRC-010].

### Existing alert limits

- Alerts are unavailable with a Real-Time Analytics data store or a free Data
  Explorer cluster. One-minute evaluation is not available [DW-SRC-001].
- Separately, in Real-Time Analytics you can create Activator alerts for a
  Real-Time Dashboard [DW-SRC-001]. Include them in the alert inventory.
- Log search alerts on Data Explorer are not supported when public access to the
  cluster is disabled [DW-SRC-001].
- Without an action group, no notification is received [DW-SRC-004].
- **Microsoft recommends** a separate identity for alert rules, and not reusing
  the watcher identity. That identity needs Reader on the cluster and Viewer on
  the database [DW-SRC-004].
- Existing alert rules are not deleted at retirement [DW-SRC-001]. The blog
  says not to rely on them after 30 April 2027 [DW-SRC-009].

### Migration to Database Hub

**Microsoft recommends** moving to Database Hub in Microsoft Fabric before
retirement [DW-SRC-001]. Check these before you commit.

**Collection may start without you.** The blog, which is not Microsoft Learn,
says: "Microsoft will enable performance monitoring for existing Azure SQL
Database resources over the coming weeks." [DW-SRC-009]. The Learn page on
enabling monitoring does not state this [DW-SRC-006]. Telemetry could therefore
reach a Microsoft-managed cluster before your data and security owners decide.

1. On each user database, check the current setting:

   ```sql
   SELECT name, value
   FROM sys.extended_properties
   WHERE class = 0 AND name = N'MS_EnablePerformanceMonitoringPreview';
   ```

2. If collection is not acceptable, set the property to `false` with the
   [disable procedure](https://learn.microsoft.com/en-us/fabric/database/hub/add-sql#how-to-disable-performance-monitoring-for-azure-sql-database)
   [DW-SRC-006].
3. Run the check again later. Neither source says whether Microsoft's enablement
   keeps a `false` value, or what a missing property means after it.

**Maturity conflict.** The overview says "Database Hub is currently generally
available, while Database Agents is in preview" [DW-SRC-005]. The pages for
performance monitoring, telemetry query and SQL monitoring label them preview.
SQL monitoring needs a Fabric administrator to opt the tenant into the preview
experience [DW-SRC-006, 007, 008]. Treat the Microsoft SQL performance
monitoring that replaces watcher as preview.

The **Performance** page is the Database Hub page with the built-in performance
dashboards [DW-SRC-006].

| Area | Documented position | Effect on migration |
| --- | --- | --- |
| Retention | Up to seven days. You cannot change retention or add tables. Export query results to keep data longer [DW-SRC-007]. | Does not match a watcher default of 365 days. Design your own export if longer history is needed. |
| Query detail | Query text, plans and per-query statistics are not in the telemetry. Use Query Store [DW-SRC-007]. | Query analysis needs a second path. |
| SQL Database gaps | No telemetry for databases in elastic pools or for secondary replicas [DW-SRC-006, 007]. | Monitor these another way. |
| Managed Instance | You can query it with KQL, but only the CPU, waits, performance counters, storage IO and active sessions tables. Memory, database storage, properties, client connections and availability group tables are not available in the preview [DW-SRC-007]. It has no Performance page view [DW-SRC-007]. | Compare each required signal. |
| Performance page | Elastic pools, Managed Instance and Fabric SQL database do not yet show [DW-SRC-005]. | The blog says of Managed Instance and elastic pools: "We're adding performance monitoring for these scenarios before database watcher retires on April 30, 2027." It also lists secondary replicas as coming [DW-SRC-009]. Do not plan on any of these until you see it. |
| Clouds | Government, sovereign and air-gapped clouds are not supported for performance monitoring during the preview [DW-SRC-006]. | Another option is required there. |
| Regions | The region list differs from watcher's [DW-SRC-006]. **Inference** from comparing lists: Australia Central, Australia Southeast, Japan West and Germany West Central are watcher regions missing from performance monitoring. | Check every target region. |
| Data location | Telemetry is in a Microsoft-managed Data Explorer cluster and is not stored at rest outside the geography of the monitored resource [DW-SRC-007]. | Data owner confirms this meets obligations, and checks whether collection is already on. |
| Cost and licence | Database Hub is available with a Fabric Free licence without Fabric capacity [DW-SRC-005]. Enabling performance monitoring adds no cost [DW-SRC-006]. Custom dashboards and Activator alerts can need capacity or licences [DW-SRC-001, 009]. | Price alerting separately. |

Prerequisites:

- Reader or higher on each subscription with resources to monitor
  [DW-SRC-008].
- Register the `Microsoft.Sql` resource provider. Enable Azure SQL Database
  from the Estate button or with the extended property
  `MS_EnablePerformanceMonitoringPreview` on each user database. Enable Managed
  Instance with the
  [script in `master`](https://learn.microsoft.com/en-us/fabric/database/hub/add-sql#enable-performance-monitoring-for-azure-sql-managed-instance)
  [DW-SRC-006].
- Check the Fabric tenant setting "Users can access the Database hub (preview)"
  [DW-SRC-008].

Unchecked: private connectivity or behaviour with public network access
disabled, service level, audit and resilience of Database Hub collection. No
statement was found. Where GR-001 requires private access, this is a blocker
until verified. Follow
[If Database Hub does not fit](#alternatives-and-variants).

### Alert options

**No replacement alert route has been verified or tested here** (DW-D6). The
sources do not say who builds the alerts, so the adopter names that role.

| Option | Data it evaluates | What it needs | Gaps |
| --- | --- | --- | --- |
| SQL monitor from a Database Hub template, with Activator alerts | Database Hub performance telemetry, preview | A workspace with Fabric-enabled capacity [DW-SRC-009]. Dashboard creation is described in [DW-SRC-008] | **Inference:** the template starts on the Performance page, so it does not cover Managed Instance or elastic pools today |
| Azure Monitor alerts on the SQL resources | Not assessed here | Not assessed here. See SQL-STD-008 in the [Azure SQL standard](../../standards/azure-sql.md) | Signals not compared |
| Another monitoring product | Not assessed here | Not assessed here | Not assessed |

### Migration and offboarding sequence

Keep this order. Steps 7 to 9 remove things that cannot be recreated. Step 6
disables or deletes alert rules. **Step 9 deletes monitoring history.**

1. **List what you have.** In Azure Resource Graph Explorer, run this query
   (**Recommended**, not run against Azure):

   ```kusto
   resources
   | where type =~ 'microsoft.databasewatcher/watchers'
   | project name, resourceGroup, subscriptionId, location
   ```

   It shows only subscriptions you can read, so repeat it for each tenant. Then
   record, for each watcher:

   - targets, data store and retention settings
   - dashboards and queries
   - alert rules (**Monitor**, **Alerts**, **Alert rules** [DW-SRC-004]),
     Activator alerts and action groups
   - identities, private endpoints and Key Vault secrets
   - resource locks, including locks that cover private endpoint target
     resources.

   Also map every watcher, tenant and other workload that uses each data store,
   cluster, Eventhouse and user-assigned identity. Delete or revoke a shared
   item only after its last user has moved.
2. **Agree the replacement.** Compare signals and dashboards, and adapt and test
   KQL queries [DW-SRC-009]. Use one row per signal:

   | Signal or dashboard | Target type | In watcher | In replacement | Gap and action | Accepted by |
   | --- | --- | --- | --- | --- | --- |
   | Adopter input | Adopter input | Adopter input | Adopter input | Adopter input | Database owner |

3. **Turn on the replacement and run both.** First, the data and security owners
   agree that collection is acceptable. Meet the
   [prerequisites](#migration-to-database-hub) and enable monitoring on each
   target [DW-SRC-006]. Confirm data arrives with this query on the
   [telemetry endpoint](https://learn.microsoft.com/en-us/fabric/database/hub/microsoft-sql-query-performance-monitoring-telemetry#connect-to-the-telemetry)
   [DW-SRC-007]:

   ```kusto
   SqlServerCPUUtilization
   | where SampleTimeUTC > ago(15m)
   | summarize Resources = dcount(ResourceID) by ResourceType
   ```

   This is a connectivity smoke test, not a parity check. The endpoint filters
   rows to resources the caller can access (DW-SRC-007). A count can hide both
   missing targets and unexpectedly included ones. Run the following additional
   query and reconcile exact resource IDs and freshness against the approved
   inventory using the intended monitoring identity. Repeat for each required
   signal and each permitted target type.

   ```kusto
   SqlServerCPUUtilization
   | where SampleTimeUTC > ago(15m)
   | summarize LastSampleUTC = max(SampleTimeUTC) by ResourceID, ResourceType
   ```

   The 15-minute window is an example, not an agreed freshness objective.
   A blank result is an investigation, not proof of a healthy estate. Test a
   known-positive signal, an unauthorised caller and a missing-signal alert.
   Keep the watcher running until database owners accept the replacement. If you
   chose another product, apply the same test with its own tools.
4. **Export required history, or record the decision to keep the data store**
   with an owner. Keeping the store does not by itself keep history. Retention
   settings still apply after retirement [DW-SRC-001], and the default in a new
   database is 365 days [DW-SRC-002]. Check or raise retention, or export,
   before data ages out, and before any Data Explorer or Eventhouse deletion.
   Database Hub cannot hold this history.

   An export is a new copy that can hold query and configuration detail. Before
   exporting, confirm the destination meets
   [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
   [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and the
   [Blob Storage](../../standards/blob-storage.md) or
   [Azure SQL](../../standards/azure-sql.md) standard. Record its named readers,
   retention and deletion date.

   Export is possible to storage, data lake, SQL Server or Azure SQL
   [DW-SRC-003]. Use the
   [Kusto export commands](https://learn.microsoft.com/en-us/kusto/management/data-export/?view=azure-data-explorer)
   [DW-SRC-011]. Read the export back and compare required tables, time ranges,
   row counts and representative queries against the source. Record the last
   exported timestamp, destination and access tests. Keep the source until the
   data owner confirms that the retained copy meets its retention and query needs.
5. **Recreate needed alerts and test delivery**, using the route chosen in
   DW-D6. For the Database Hub route, the blog describes a
   [SQL monitor template](https://learn.microsoft.com/en-us/fabric/database/hub/monitor-sql#create-a-custom-sql-monitor)
   and Activator, which needs a workspace with Fabric-enabled capacity
   (paraphrase) [DW-SRC-009]. It worked when each alert fires and its
   notification arrives.
6. **Get database owner acceptance**, then disable or delete the old alert
   rules and Activator alerts.
7. **Delete the watcher.** First record every delete or read-only lock that
   blocks it, with its scope. Locks can sit on the watcher, its resource group
   or its subscription [DW-SRC-002]. Where a managed private endpoint exists,
   they can also sit on the target resource, its resource group or its
   subscription [DW-SRC-002].

   **Removing a resource group or subscription lock also unprotects unrelated
   resources, such as the data store or Key Vault.** **Recommended:** get the
   lock owner's approval and use a change window. Remove the locks, delete the
   watcher, then restore every lock that still covers a retained resource.
   Verify each one on both the watcher and target sides.

   Targets and the data store are not deleted. A system-assigned identity is
   deleted. A user-assigned identity and its access remain [DW-SRC-002].
8. **Remove access that is left**, after checking the map from step 1:

   - the watcher's SQL logins and grants. The
     [grant scripts](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-manage#grant-access-to-sql-targets)
     show what was granted [DW-SRC-002]. No removal script was found
   - the watcher identity's **Admins** role on the data store database, and any
     **Key Vault Secrets User** assignments it has for SQL authentication
     [DW-SRC-002]
   - the alert rule identity's Reader (cluster) and Viewer (database)
     assignments [DW-SRC-004]
   - users' Reader and Viewer assignments made for dashboards, after review
     [DW-SRC-003]
   - unneeded user-assigned identities and secrets.

   Confirm private endpoint connections are gone from target resources. Reverse
   public network settings that existed only for the watcher, after checking no
   other client uses them.
9. **Delete unneeded data store resources.** First check every database and
   consumer on the cluster or Eventhouse, including other watchers, workloads,
   queries and dashboards. If you exported in step 4, export the data ingested
   since then, now that the watcher is deleted. Read it back. Get the data
   owner's approval before deleting. Removing a data store from a watcher does
   not delete its database [DW-SRC-002].

   Confirm charges stop in Microsoft Cost Management cost analysis
   (**Recommended**). How long cost data takes to appear was not checked, so the
   finance owner sets when to look. Deleting an Eventhouse does not stop charges
   for retained or shared Fabric capacity [DW-SRC-009].

If retirement arrives first, collection stops, but steps 4 and 6 to 9 still
need doing. **Inference, unchecked:** the sources do not say how long a stopped
watcher stays manageable.

### Cost

Watchers and dashboards are free. Data Explorer or Fabric, Key Vault (SQL
authentication only), cross-region bandwidth and log alerts are charged
[DW-SRC-001]. Retirement does not stop or deprovision data stores. Retention
still applies and charges can continue [DW-SRC-001].

### Enterprise integration

| Integration area | Interface and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscriptions holding watchers and stores | Platform inventories. Subscription owners confirm | No inventory |
| Identity | Managed identities, SQL logins, Reader access | Identity and database owners remove or grant | Untested |
| Networking | Private endpoints and public access exceptions | Network owner confirms removal | Untested |
| Governance | Retention, locks and tenant preview opt-in | Data owner and Fabric administrator decide | No decision |
| Monitoring | Replacement alerts and incident routing | Operations proves delivery | Missing |

## Security and threat model

Assets are monitoring data (which can include query and configuration detail),
SQL grants, identities, secrets and endpoints. No threat model exists. This
table is preliminary.

| Threat or risk ID | Requirement and control IDs | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| DW-T1: monitoring and alerts stop with no replacement | DW-REQ-001, 002. DW-D2, DW-D3 | Prove replacement before cutover. Operations | Alert delivery test, missing | Preview gaps may remain. Not accepted |
| DW-T2: leftover logins, roles, public access, alert rules, data and charges | DW-REQ-004. DW-D4, DW-D5. [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Sequence steps 6 to 9. Database, security, network and finance owners | Removal or authorised retention evidence, missing | Unknown grants may persist. Not accepted |
| DW-T3: required history is deleted or expires | DW-REQ-003. DW-D4 | Check or raise retention. Export and read back first, then export the remainder before deletion. Data owner | Read-back evidence, missing | Export may lose context. Not accepted |
| DW-T4: monitoring data read by too many people | DW-REQ-004 | **Inference:** restrict Viewer assignments on the data store and readers of exports. Security | Access review, missing | Exports create new copies. Not accepted |

## Patterns

The [migration-only pattern](../../patterns/management/databasewatcher-standard.md) and [operating procedure](../../runbooks/database-watcher-operations.md) cover existing watchers.
They are guidance with no Azure rehearsal. They do not permit new deployment.
The replacement monitoring architecture remains a separate decision.

## Well-Architected Framework and evidence

This assesses the transition at platform level. It is not certification. No
Well-Architected service guide was listed for Database watcher on 2026-12-08.

| Pillar | Requirement and decision IDs | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | DW-REQ-001, 002. DW-D2, DW-D3 | Replacement is partly preview. Resilience unchecked | DW-SRC-005 to 008 |
| Security | DW-REQ-004. DW-D5 | Private connectivity of replacement unchecked | DW-SRC-001, 002 |
| Cost Optimization | DW-REQ-003, 004. DW-D4, DW-D5 | History retention costs money | DW-SRC-001 |
| Operational Excellence | DW-REQ-001 to 004 | Owner and cutover date TBD | DW-SRC-009 (not Learn) |
| Performance Efficiency | DW-REQ-001. DW-D2 | Less query detail and shorter history in the replacement | DW-SRC-007 |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | None for watcher. Onboard to the replacement. | Database owners name required signals | Replacement contract missing |
| Operations | Check data freshness and alerts until cutover | Database owners report missing data | [Migration runbook](../../runbooks/database-watcher-operations.md), untested |
| Change and transition | Run the sequence above. Keep the watcher until acceptance | Database owners accept the replacement | No rollback after watcher deletion: it cannot be recreated |
| Exceptions and deprecation | Track every watcher against 30 April 2027 | Owners accept any signal gap | Schedule missing |
| Offboarding | Steps 6 to 9 | Authorise data disposal and access removal | Evidence missing |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify watcher and replacement identities, data readers and credentials. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify cutover alerts, exported history recovery and export destinations. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify retirement baseline, authorised cutover and collector drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

This repository implements no Database watcher module, root or control, and
none is recommended for a retiring service. No Database watcher module was
seen in the part of the Azure Verified Modules
[Terraform resource module index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(not Microsoft Learn) that was read. Only part of the index was read, so
absence is unconfirmed. Watchers created by other tooling must be removed
through that tooling's state, so engineering should check for it.

| Requirement ID | Pattern and component | Deployment root | Inputs and version | Status and owner |
| --- | --- | --- | --- | --- |
| DW-REQ-001 to 004 | [Migration operating pattern](../../patterns/management/databasewatcher-standard.md) and [runbook](../../runbooks/database-watcher-operations.md) (no Terraform component) | None | Inventory and retention decision | Operating guidance only, no automation. Platform owner |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| DW-REQ-004, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): public access exceptions recorded, then removed | None | None | Unverified | Manual review. Network owner |
| DW-REQ-004, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): secrets and identity | None | None | Unverified | Manual review. Security owner |
| DW-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): attribute remaining resources | None | None | Unverified | Manual review. Finance owner |

## Promotion gates and acceptance

Example gates, subject to owner agreement.

| Gate | Evidence to obtain | Reviewers and outcome |
| --- | --- | --- |
| Plan agreed | Inventory, replacement and alert choice, retention decision and date | Platform, database and security owners. Not recorded |
| Cutover | Signals compared and alerts delivered | Database and operations owners. Not recorded |
| Closed | Access, alert rules, resources and charges removed or authorised | Security and finance owners. Not recorded |

## Validation checklist

- [ ] Inventory every watcher, or record that none exists.
- [ ] Check whether performance monitoring is already on, and that the data
      owner accepts it.
- [ ] Compare required signals, regions and clouds with the replacement.
- [ ] Check data store retention, then export and read back required history.
- [ ] Test replacement alert delivery.
- [ ] Disable or delete old alert rules and Activator alerts.
- [ ] Remove watchers, grants, endpoint connections and unused stores.
- [ ] Restore every removed lock that still covers a retained resource.
- [ ] Confirm charges have stopped.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| DW-OPEN-001 | DW-REQ-001 | Whether any watcher exists is unknown | Database owners | Inventory | Open |
| DW-OPEN-002 | DW-D2 | Database Hub gaps, preview status, region and alert cost need a fit decision | Platform and database owners | Signed comparison | Open |
| DW-OPEN-003 | DW-REQ-004 | Hub private connectivity, service level, audit and resilience unchecked | Security owner and evidence-verifier | Source review | Open |
| DW-OPEN-004 | DW-D5 | Stop, start, endpoint removal and manageability behaviour after the edit block unchecked | Operations owner | Support or source confirmation | Open |
| DW-OPEN-005 | DW-REQ-001 to 004 | Diagrams not rendered. Threat model absent | Architecture and security owners | Review record | Open |
| DW-OPEN-006 | DW-D6 | Replacement alert source, service, builder and decision date not chosen | TBD | Alert delivery test | Open |

## Related artefacts and sources

- Review date is 31 March 2027, before retirement. After all watchers are
  retired, mark this design as historical migration guidance and retain its
  evidence and decisions. Do not treat the retired service as an adoption option.
- Standards: the [Database watcher standard](../../standards/database-watcher.md) covers retirement and migration. The
  [Azure SQL standard](../../standards/azure-sql.md) covers the monitored
  databases.
- Service patterns: [migration operating pattern](../../patterns/management/databasewatcher-standard.md). See [Patterns](#patterns).
- Selection guides and ADRs for Database watcher: none.

Sources. DW-SRC-001 to 009 were checked 2026-12-08 in a separate evidence pass.
DW-SRC-010 and 011 were only read while editing. The date in brackets is the
page's last update or publication date:

- DW-SRC-001: [Database watcher overview](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview) (2026-10-28)
- DW-SRC-002: [Manage database watcher](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-manage) (2026-10-21)
- DW-SRC-003: [Database watcher FAQ](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-faq) (2025-09-29, older than the retirement notice)
- DW-SRC-004: [Database watcher alerts](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-alerts) (2026-01-09)
- DW-SRC-005: [Database Hub overview](https://learn.microsoft.com/en-us/fabric/database/hub/overview) (2026-11-17)
- DW-SRC-006: [Add SQL to Database Hub](https://learn.microsoft.com/en-us/fabric/database/hub/add-sql) (2026-11-10)
- DW-SRC-007: [Performance monitoring telemetry](https://learn.microsoft.com/en-us/fabric/database/hub/microsoft-sql-query-performance-monitoring-telemetry) (2026-11-10)
- DW-SRC-008: [Monitor SQL in Database Hub](https://learn.microsoft.com/en-us/fabric/database/hub/monitor-sql) (2026-11-18)
- DW-SRC-009: **Not Microsoft Learn:** Microsoft Tech Community blog,
  [Database watcher is retiring](https://techcommunity.microsoft.com/blog/azuresqlblog/database-watcher-for-azure-sql-is-retiring-simplify-your-monitoring-with-databas/4567864)
  (published 2026-10-26, gives the announcement date as 27 October 2026)
- DW-SRC-010: [Database watcher data collection and datasets](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-data) (page date not recorded, read as search excerpts)
- DW-SRC-011: [Kusto data export](https://learn.microsoft.com/en-us/kusto/management/data-export/?view=azure-data-explorer) (page date not recorded)
