---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-03-31
---

# Database watcher platform reference architecture

**Do not adopt Database watcher. It is a preview service that retires on
30 April 2027 and will not reach general availability. Since 9 November 2026,
you cannot create watchers or edit existing ones** [DW-SRC-001].

This design covers only running existing watchers until then, migrating their
users and offboarding them.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; migration and offboarding only; not deployable |
| Version | 0.2 |
| Domain | Management; data, identity, networking and security dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | 2026-12-08; sources checked in a separate evidence pass on that date; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. **Inference**
marks a reading of the sources that no source states. Other cited statements
describe documented behaviour, which has not been tested in Azure. Keys such as
`DW-SRC-001` are listed under [Related artefacts and sources](#related-artefacts-and-sources).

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
| Retirement on 30 April 2027; create and edit blocked since 9 November 2026 | DW-SRC-001 | Documented |
| Alerts must be recreated and tested before retirement | DW-SRC-001 | Microsoft advice |
| Data stores keep running and can keep charging | DW-SRC-001 | Documented |
| Leftover access and public network settings | GR-001, GR-002 | Repository guardrails |

## Benefits

Expected, not measured: no unplanned monitoring gap, required history kept, and
no unused access, endpoints or charges left behind.

## Scope

### Applicability

Use this design only where a watcher already exists. Where none exists, one
cannot be created; choose another monitoring option.

### Inclusions

Inventory, replacement assessment, alert and history migration, access and
resource removal.

### Exclusions

New watcher design, Database Hub platform design, SQL performance tuning
(database owners) and Azure Monitor alerting design (see
[Azure Monitor platform](azure-monitor-platform.md)).

### Backlog

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Design for the replacement monitoring capability | DW-OPEN-002 | Database platform owner, TBD |
| Remove this document once no watchers remain | DW-OPEN-001 | Architecture owner, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Database owners keep existing dashboards and alerts until cutover. No new consumers. | Platform and database owners; agreement unverified. |
| Variants and prerequisites | Existing watchers only. Replacement prerequisites are listed under migration. | Platform owner. |
| Service expectations | Preview features "aren't subject to SLAs" [DW-SRC-001]. Cutover date TBD. | Platform owner; no commitment. |
| Ownership and boundaries | Platform runs the transition. Database owners confirm the replacement shows what they need. | Hand-offs unverified. |

## Requirements and traceability

Design-scoped requirements, not approved enterprise obligations. No
requirements register exists for Database watcher.

| Source ID | Source | Verification status |
| --- | --- | --- |
| DW-SRC-000 | Request to author a migration and offboarding design | Not a versioned record; business requirements unverified |
| DW-SRC-001 to 008 | Microsoft Learn pages listed at the end | Checked 2026-12-08; not tested in Azure |
| DW-SRC-009 | Microsoft Tech Community blog, **not Microsoft Learn** | Read on 2026-12-08; treat wording as paraphrase except where quoted |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| DW-REQ-001 | Replace needed monitoring before retirement (DW-SRC-001) | Signal list and cutover date TBD | DW-D1, DW-D2 | Comparison test missing |
| DW-REQ-002 | Replace needed alerts (DW-SRC-001) | Each needed alert fires and notifies | DW-D3 | Delivery test missing |
| DW-REQ-003 | Keep required history (DW-SRC-000) | Retention obligation TBD | DW-D4 | Export and read-back missing |
| DW-REQ-004 | Remove unneeded access, endpoints and resources (GR-001, GR-002) | Nothing unexplained remains; charges stop | DW-D5 | Removal evidence missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. They have not been rendered or visually reviewed and use
generic shapes. Dotted arrows are migration or removal steps.

### Context and logical view

**Database watcher migration, context and logical view.** Status: existing
service retiring; replacement recommended for assessment.
[Source](../../diagrams/database-watcher-platform-logical.mmd).

```mermaid
flowchart LR
  targets["External: Azure SQL targets"]
  watcher["Retiring: watcher"]
  store["Existing: watcher data store"]
  users["External: database owners"]
  rules["Existing: alert rules and any Activator alerts"]
  hub["Assess: Database Hub in Fabric"]
  newalerts["Recommended: replacement alerts"]
  archive["Recommended: history export"]

  watcher -->|"collect from"| targets
  watcher -->|"ingest"| store
  users -->|"view dashboards"| watcher
  rules -->|"query"| store
  store -.->|"export before deletion"| archive
  targets -.->|"enable performance monitoring"| hub
  newalerts -.->|"replace"| rules
  users -.->|"validate signals"| hub
```

Text description: today a watcher collects from SQL targets into a data store,
which dashboards and alert rules read. The migration exports needed history,
assesses Database Hub against required signals, and replaces needed alerts.

### Deployment view

**Database watcher estate, deployment view.** Status: existing placement is
adopter specific; shown generically.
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
    store["Existing: Data Explorer cluster or Fabric Real-Time Analytics"]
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

## Variants and key decisions

No decision is accepted.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DW-D1 | DW-REQ-001 | Create no new dependency on Database watcher. Teams without a watcher must use another option, because creation is blocked. | Recommended; DW-SRC-001 | TBD |
| DW-D2 | DW-REQ-001 | Assess Database Hub first, as Microsoft recommends, and move needed signals well before 30 April 2027. Fill gaps with another option. Running both adds cost. | Recommended; DW-SRC-001, 005 to 008 | TBD |
| DW-D3 | DW-REQ-002 | Recreate and test needed alerts, then disable or delete old rules. Retirement does not delete them. | Recommended; DW-SRC-001, 009 | TBD |
| DW-D4 | DW-REQ-003 | Before any deletion, and before data ages out, export required history, or keep the data store with an owner and check or raise its retention. Retention settings still apply after retirement. Database Hub does not hold watcher history for you: its telemetry retention is up to seven days. Keeping a store keeps its charges. | Recommended; DW-SRC-001, 003, 007 | TBD |
| DW-D5 | DW-REQ-004 | Delete the watcher after cutover, then remove remaining access, endpoints and resources. | Recommended; DW-SRC-002 | TBD |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| Database Hub | DW-REQ-001, DW-D2 | Signals, regions and preview terms are acceptable | Gaps listed below |
| Query Store | DW-REQ-001, DW-D2 | Query text, plans or per-query statistics are needed [DW-SRC-007] | Not a fleet view |
| Another monitoring product or Azure Monitor design | DW-REQ-001, 002 | Hub gaps matter | Not assessed here |
| Do nothing | DW-REQ-001 to 004 | Never recommended | Collection stops; resources and charges remain |

No exception is approved. Retirement is a product date; an internal exception
cannot extend it.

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
| Watcher | Existing collection; DW-REQ-001 | No create or edit | Platform; DW-SRC-001 |
| Data store | History; DW-REQ-003 | KQL; separate resource | Platform and data owners; DW-SRC-001, 002 |
| Alert rules | Notification; DW-REQ-002 | Azure Monitor log alerts and action groups | Operations; DW-SRC-004 |
| Replacement | Signals and alerts; DW-REQ-001, 002 | Database Hub or other | Database platform owner; unassigned |

### Identity and network of existing watchers

Needed to know what to remove.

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
- Public connectivity needs SQL Database servers to allow connections from all
  Azure services; Managed Instance to expose its public endpoint with inbound
  TCP 3342 from `AzureCloud`; and Data Explorer or Key Vault to allow all
  networks [DW-SRC-001].

### Running until cutover

- Existing watchers continue operating and collecting data until retirement
  [DW-SRC-001].
- **Inference, unchecked:** because edits are blocked, fixes that need a
  configuration change, such as adding targets, changing identity or adding
  endpoints, are likely unavailable. The sources do not say whether stop and
  start still work between 9 November 2026 and 30 April 2027. Do not stop a
  watcher you still depend on.
- Deleting a managed private endpoint stops data collection [DW-SRC-002]. Do
  not remove endpoints before cutover.
- Collection errors are a known issue and are not exposed [DW-SRC-001].
  **Recommended:** monitor data freshness in the data store.
- No zone or regional failover statement was found for Database watcher.

### Existing alert limits

- Alerts are unavailable with a Real-Time Analytics data store or a free Data
  Explorer cluster. One-minute evaluation is not available [DW-SRC-001].
- Separately, in Real-Time Analytics you can create Activator alerts for a
  Real-Time Dashboard [DW-SRC-001]. Include them in the alert inventory.
- Log search alerts on Data Explorer are not supported when public access to the
  cluster is disabled [DW-SRC-001].
- Without an action group, no notification is received [DW-SRC-004].
- **Microsoft recommends** a separate identity for alert rules, with Reader on
  the cluster and Viewer on the database; do not reuse the watcher identity
  [DW-SRC-004].
- Existing alert rules are not deleted at retirement [DW-SRC-001]. The blog
  says not to rely on them after 30 April 2027 [DW-SRC-009].

### Migration to Database Hub

**Microsoft recommends** moving to Database Hub in Microsoft Fabric before
retirement [DW-SRC-001]. Check these before you commit.

**Maturity conflict.** The overview says "Database Hub is currently generally
available, while Database Agents is in preview" [DW-SRC-005]. The pages for
performance monitoring, telemetry query and SQL monitoring label them preview,
and SQL monitoring needs a Fabric administrator to opt the tenant into the
preview experience [DW-SRC-006, 007, 008]. Treat the Microsoft SQL performance
monitoring that replaces watcher as preview.

| Area | Documented position | Effect on migration |
| --- | --- | --- |
| Retention | Up to seven days; cannot change retention or add tables. Export query results to keep data longer [DW-SRC-007]. | Does not match a watcher default of 365 days. Design your own export if longer history is needed. |
| Query detail | Query text, plans and per-query statistics are not in the telemetry; use Query Store [DW-SRC-007]. | Query analysis needs a second path. |
| SQL Database gaps | No telemetry for databases in elastic pools or for secondary replicas [DW-SRC-007]. | Monitor these another way. |
| Managed Instance | CPU, waits, performance counters, storage IO and active sessions tables only. Memory, database storage, properties, client connections and availability group tables are not available in the preview [DW-SRC-007]. | Compare each required signal. |
| Performance page | Elastic pools, Managed Instance and Fabric SQL database do not yet show [DW-SRC-005]. | The blog says of Managed Instance and elastic pools: "We're adding performance monitoring for these scenarios before database watcher retires on April 30, 2027." [DW-SRC-009]. Do not plan on it until you see it. |
| Clouds | Government, sovereign and air-gapped clouds are not supported for performance monitoring during the preview [DW-SRC-006]. | Another option is required there. |
| Regions | The region list differs from watcher's [DW-SRC-006]. **Inference** from comparing lists: Australia Central, Australia Southeast, Japan West and Germany West Central are watcher regions missing from performance monitoring. | Check every target region. |
| Data location | Telemetry is in a Microsoft-managed Data Explorer cluster and is not stored at rest outside the geography of the monitored resource [DW-SRC-007]. | Data owner confirms this meets obligations. |
| Cost and licence | Database Hub is available with a Fabric Free licence without Fabric capacity [DW-SRC-005]. Enabling performance monitoring adds no cost [DW-SRC-006]. Custom dashboards and Activator alerts can need capacity or licences [DW-SRC-001, 009]. | Price alerting separately. |

Prerequisites:

- Reader or higher on each subscription with resources to monitor
  [DW-SRC-008].
- Register the `Microsoft.Sql` resource provider. Enable Azure SQL Database
  from the Estate button or with the extended property
  `MS_EnablePerformanceMonitoringPreview` on each user database. Enable Managed
  Instance with a script in `master` [DW-SRC-006].
- Check the Fabric tenant setting "Users can access the Database hub (preview)"
  (Database Hub pages, [DW-SRC-005] to [DW-SRC-008]).

Unchecked: private connectivity or behaviour with public network access
disabled, service level, audit and resilience of Database Hub collection. No
statement was found. Where GR-001 requires private access, this is a blocker
until verified.

### Migration and offboarding sequence

Keep this order. Steps 6 to 8 remove things that cannot be recreated.

1. List watchers, targets, data stores, their retention settings, dashboards,
   queries, alert rules, Activator alerts, action groups, identities, private
   endpoints, Key Vault secrets and resource locks, including locks that cover
   private endpoint target resources.
2. Agree the replacement. Compare signals and dashboards, and adapt and test
   KQL queries [DW-SRC-009].
3. Export required history, or record the decision to keep the data store with
   an owner. Keeping the store does not by itself keep history: retention
   settings still apply after retirement [DW-SRC-001], and the default in a new
   database is 365 days [DW-SRC-002]. Check or raise retention, or export,
   before data ages out, and before any Data Explorer or Eventhouse deletion.
   Database Hub cannot hold this history. Export is possible to storage, data
   lake, SQL Server or Azure SQL [DW-SRC-003]. Read the export back.
4. Recreate needed alerts and test delivery. The blog describes a SQL monitor
   template and Activator, which needs a workspace with Fabric-enabled capacity
   (paraphrase) [DW-SRC-009].
5. Get database owner acceptance, then disable or delete the old alert rules
   and Activator alerts.
6. Remove delete or read-only locks, then delete the watcher [DW-SRC-002].
   Where a managed private endpoint exists, also remove any lock on the target
   resource, its resource group or its subscription [DW-SRC-002]. Add those
   target locks back afterwards (recommendation). Targets and the data store are not deleted. A system-assigned identity is
   deleted; a user-assigned identity and its access remain [DW-SRC-002].
7. Remove watcher and alert logins, role grants, unneeded user-assigned
   identities and secrets. Confirm private endpoint connections are gone from
   target resources. Reverse public network settings that existed only for the
   watcher, after checking no other client uses them.
8. Delete unneeded data store resources and confirm charges stop. Removing a
   data store from a watcher does not delete its database [DW-SRC-002].

If retirement arrives first, collection stops, but steps 3 and 6 to 8 still
need doing. **Inference, unchecked:** the sources do not say how long a stopped
watcher stays manageable.

### Cost

Watchers and dashboards are free. Data Explorer or Fabric, Key Vault (SQL
authentication only), cross-region bandwidth and log alerts are charged
[DW-SRC-001]. Retirement does not stop or deprovision data stores; retention
still applies and charges can continue [DW-SRC-001].

### Enterprise integration

| Integration area | Interface and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscriptions holding watchers and stores | Platform inventories; subscription owners confirm | No inventory |
| Identity | Managed identities, SQL logins, Reader access | Identity and database owners remove or grant | Untested |
| Networking | Private endpoints and public access exceptions | Network owner confirms removal | Untested |
| Governance | Retention, locks and tenant preview opt-in | Data owner and Fabric administrator decide | No decision |
| Monitoring | Replacement alerts and incident routing | Operations proves delivery | Missing |

## Security and threat model

Assets are monitoring data (which can include query and configuration detail),
SQL grants, identities, secrets and endpoints. No threat model exists; this
table is preliminary.

| Threat or risk ID | Requirement and control IDs | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| DW-T1: monitoring and alerts stop with no replacement | DW-REQ-001, 002; DW-D2, DW-D3 | Prove replacement before cutover; operations | Alert delivery test; missing | Preview gaps may remain; not accepted |
| DW-T2: leftover logins, roles, public access, data and charges | DW-REQ-004; DW-D4, DW-D5; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Sequence steps 6 to 8; database, security, network and finance owners | Removal or authorised retention evidence; missing | Unknown grants may persist; not accepted |
| DW-T3: required history is deleted or expires | DW-REQ-003; DW-D4 | Check or raise retention; export and read back first; data owner | Read-back evidence; missing | Export may lose context; not accepted |
| DW-T4: monitoring data read by too many people | DW-REQ-004 | **Inference:** restrict Viewer assignments on the data store; security | Access review; missing | Exports create new copies; not accepted |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Gap |
| --- | --- | --- | --- |
| [Management patterns](../../patterns/management/README.md): none, and none recommended for a retiring service | None | DW-REQ-001 to 004 | Replacement pattern not designed |

## Well-Architected Framework and evidence

Platform-level assessment of the transition, not certification. No
Well-Architected service guide was listed for Database watcher on 2026-12-08.

| Pillar | Requirement and decision IDs | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | DW-REQ-001, 002; DW-D2, DW-D3 | Replacement is partly preview; resilience unchecked | DW-SRC-005 to 008 |
| Security | DW-REQ-004; DW-D5 | Private connectivity of replacement unchecked | DW-SRC-001, 002 |
| Cost Optimization | DW-REQ-003, 004; DW-D4, DW-D5 | History retention costs money | DW-SRC-001 |
| Operational Excellence | DW-REQ-001 to 004 | Owner and cutover date TBD | DW-SRC-009 (not Learn) |
| Performance Efficiency | DW-REQ-001; DW-D2 | Less query detail and shorter history in the replacement | DW-SRC-007 |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | None for watcher. Onboard to the replacement. | Database owners name required signals | Replacement contract missing |
| Operations | Check data freshness and alerts until cutover | Database owners report missing data | Runbook missing |
| Change and transition | Run the sequence above; keep the watcher until acceptance | Database owners accept the replacement | No rollback after watcher deletion: it cannot be recreated |
| Exceptions and deprecation | Track every watcher against 30 April 2027 | Owners accept any signal gap | Schedule missing |
| Offboarding | Steps 6 to 8 | Authorise data disposal and access removal | Evidence missing |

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
| DW-REQ-001 to 004 | None | None | Inventory and retention decision | Not built; platform owner |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| DW-REQ-004, [GR-001](../../guardrails/GR-001-network-isolation.md): public access exceptions removed | None | None | Unverified | Manual review; network owner |
| DW-REQ-004, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): secrets and identity | None | None | Unverified | Manual review; security owner |
| DW-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): attribute remaining resources | None | None | Unverified | Manual review; finance owner |

## Promotion gates and acceptance

Example gates, subject to owner agreement.

| Gate | Evidence to obtain | Reviewers and outcome |
| --- | --- | --- |
| Plan agreed | Inventory, replacement choice, retention decision and date | Platform, database and security owners; not recorded |
| Cutover | Signals compared and alerts delivered | Database and operations owners; not recorded |
| Closed | Access, resources and charges removed or authorised | Security and finance owners; not recorded |

## Validation checklist

- [ ] Inventory every watcher, or record that none exists.
- [ ] Compare required signals, regions and clouds with the replacement.
- [ ] Check data store retention, then export and read back required history.
- [ ] Test replacement alert delivery.
- [ ] Remove locks, watchers, grants, endpoint connections and unused stores.
- [ ] Restore locks on private endpoint target resources.
- [ ] Confirm charges have stopped.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| DW-OPEN-001 | DW-REQ-001 | Whether any watcher exists is unknown | Database owners | Inventory | Open |
| DW-OPEN-002 | DW-D2 | Database Hub gaps, preview status, region and alert cost need a fit decision | Platform and database owners | Signed comparison | Open |
| DW-OPEN-003 | DW-REQ-004 | Hub private connectivity, service level, audit and resilience unchecked | Security owner and evidence-verifier | Source review | Open |
| DW-OPEN-004 | DW-D5 | Stop, start, endpoint removal and manageability behaviour after the edit block unchecked | Operations owner | Support or source confirmation | Open |
| DW-OPEN-005 | DW-REQ-001 to 004 | Diagrams not rendered; threat model absent | Architecture and security owners | Review record | Open |

## Related artefacts and sources

- Review date is 31 March 2027, before retirement. Remove this document once no
  watchers remain.
- Service patterns, selection guides and ADRs for Database watcher: none.

Sources, checked 2026-12-08 in a separate evidence pass; date in brackets is
the page's last update or publication date:

- [DW-SRC-001] — [Database watcher overview](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview) (2026-10-28)
- [DW-SRC-002] — [Manage database watcher](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-manage) (2026-10-21)
- [DW-SRC-003] — [Database watcher FAQ](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-faq) (2025-09-29, older than the retirement notice)
- [DW-SRC-004] — [Database watcher alerts](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-alerts) (2026-01-09)
- [DW-SRC-005] — [Database Hub overview](https://learn.microsoft.com/en-us/fabric/database/hub/overview) (2026-11-17)
- [DW-SRC-006] — [Add SQL to Database Hub](https://learn.microsoft.com/en-us/fabric/database/hub/add-sql) (2026-11-10)
- [DW-SRC-007] — [Performance monitoring telemetry](https://learn.microsoft.com/en-us/fabric/database/hub/microsoft-sql-query-performance-monitoring-telemetry) (2026-11-10)
- [DW-SRC-008] — [Monitor SQL in Database Hub](https://learn.microsoft.com/en-us/fabric/database/hub/monitor-sql) (2026-11-18)
- [DW-SRC-009] — **Not Microsoft Learn:** Microsoft Tech Community blog,
  [Database watcher is retiring](https://techcommunity.microsoft.com/blog/azuresqlblog/database-watcher-for-azure-sql-is-retiring-simplify-your-monitoring-with-databas/4567864)
  (published 2026-10-26; gives the announcement date as 27 October 2026)
