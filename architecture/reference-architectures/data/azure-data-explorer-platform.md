---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Data Explorer platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.3 |
| Domain | Data and analytics. Depends on integration, networking, security, management and governance. |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08. |

## Business need and platform outcome

This is a design for a shared event and telemetry analytics service for
workload teams, built on Azure Data Explorer. It is guidance. Nothing is built,
tested or approved.

Azure Data Explorer is a fully managed analytics platform for analysing high
volumes of data in near real time
(DX-SRC-001, [overview](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview)).
This design exists because of the selection request S-SRC-001 in the
[shared baseline](selection-platform-common.md). No business case, baseline,
target estate, funding or approval has been supplied.

Use it if your teams query time-stamped events or telemetry with Kusto Query
Language (KQL). Then:

1. Read [what can lose data](#data-loss-irreversible-choices-and-replacement).
2. Decide ingestion (DX-D1), access and encryption (DX-D2), recovery (DX-D3),
   and sharing and size (DX-D4).
3. Follow the [order of work](#order-of-work).

## Applicability and boundaries

Use the
[analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
to confirm fit. It positions this service for time-stamped events and telemetry
queried with KQL.

This is not a complete ingestion pipeline, a workload schema or an enterprise
monitoring platform. Source owners operate delivery. Consumers own data
meaning, queries, classification and recovery requirements. The design assumes
enterprise identity, connectivity, DNS, governance and monitoring can be
provided. Their readiness is unverified.

The [shared baseline](selection-platform-common.md) defines S-REQ-001–006,
source provenance, lifecycle activities, control gaps and gates.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Query and command access for people and applications. Ingestion for approved sources. Client and connector versions TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Cluster tier, size, zone support, ingestion method and encryption options are candidates. The adopting organisation supplies region, identity, network, classification, volume and recovery needs. | Platform, security and consumer roles. Agreement unverified. |
| Expectations | Availability, support hours, ingestion latency, recovery point objective (RPO), recovery time objective (RTO), retention and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | Recommended: the platform team administers clusters and databases, source owners run ingestion, consumers own queries and data, and enterprise teams provide dependencies. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. Decisions DX-D1–D4 are local recommendations, not architecture
decision records (ADRs).

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | DX-D1: event analytics interface and ingestion variants. | Client and connector tests not run. Platform and consumer. |
| S-REQ-002 | DX-D2: access, network and encryption. DX-T1, DX-T3 and DX-T4. | Allowed and denied access, DNS and tenant tests not run. Security and network. |
| S-REQ-003 | DX-D3: deletion, retention, replay and region failure. DX-T2. | RPO, RTO and rebuild test unverified. Data and service owners. |
| S-REQ-004 | DX-D4: sharing, tier, capacity, limits and cost. | Load profile and benchmark absent. Platform and finance. |
| S-REQ-005 | Operating model. | Runbooks, alerts and support unverified. Operations. |
| S-REQ-006 | Deployment and guardrails. | Candidate pattern (`explorer-standard.md`), module, example and mock tests exist. No Azure proof or automated policy controls. Engineering and security. |

## Data loss, irreversible choices and replacement

Read this before the design detail.

- **No native backup.** The service has no native backup and restore. A cluster
  is in one region, and it and its data are unavailable if that region fails
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)).
- **Deletion.** Plan as if deleting a cluster or database cannot be undone.
  - The reliability guide calls accidental cluster or database deletion
    irrecoverable
    ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)).
  - The deletion article says a cluster active for more than 14 days is soft
    deleted for 14 days, and recovery needs a support ticket.
  - The same article says the tag `opt-out-of-soft-delete` with value `true`
    makes deletion immediate and permanent
    ([delete a cluster](https://learn.microsoft.com/azure/data-explorer/delete-cluster)).
    Do not set that tag on clusters that hold data to keep.
- **Forced replacement.** Infrastructure-as-code tools such as Terraform may
  delete and recreate a cluster when a read-only property changes. Review every
  plan for replacement. Microsoft gives two lock recommendations:
  - The business continuity article advises a Delete lock
    ([business continuity](https://learn.microsoft.com/azure/data-explorer/business-continuity-overview)).
  - The cluster lock article says a read-only lock is essential where tools like
    Terraform manage the cluster
    ([cluster locks](https://learn.microsoft.com/azure/data-explorer/manage-cluster-locks)).

  A read-only lock also blocks every update to the cluster
  ([cluster locks](https://learn.microsoft.com/azure/data-explorer/manage-cluster-locks)).
  This design's recommendation is in DX-D3.
- **What a lock does not cover.** Azure locks apply to control plane (Azure
  Resource Manager) operations, not data plane operations
  ([resource locks](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources)).
  Assume a lock does not stop commands inside the cluster, such as dropping a
  table, clearing data or extents (the storage units of a table), purging or
  shortening retention. The cluster lock article says a lock overrides Data
  Explorer role permissions, but does not say which commands it blocks
  (DX-OPEN-007). DX-T2 lists the controls for those actions.
- **Retention changes.** A new soft-delete period applies to existing data as
  well as new data, so shortening it can remove data. Recoverability is a
  retention policy setting. When enabled, it allows recovery for 14 days of data
  that the retention policy deleted
  ([retention policy](https://learn.microsoft.com/kusto/management/retention-policy)).
- **Soft delete and purge commands.** Data deleted by the soft delete command or
  by purge is not recoverable, whatever the retention or recoverability settings
  ([retention policy](https://learn.microsoft.com/kusto/management/retention-policy)).
  Purge is final and irreversible
  ([data purge](https://learn.microsoft.com/kusto/concepts/data-purge)).
- **Ingestion backlog.** Queued data is buffered for up to 7 days. If the
  cluster lacks capacity to ingest it in that window, it is dropped
  ([ingestion overview](https://learn.microsoft.com/azure/data-explorer/ingest-data-overview)).
- **Choices fixed once made.**
  - Availability zone support cannot be removed
    ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)).
  - Double encryption can be enabled only at cluster creation
    ([double encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-double)).
  - A deployed private endpoint subnet cannot be resized. If it is too small,
    delete it, create a larger one and create a new private endpoint
    ([private endpoint](https://learn.microsoft.com/azure/data-explorer/security-network-private-endpoint)).
    Expect private clients to lose access while you do this.
- **Retirement.** Virtual network injection was retired by 1 February 2025
  ([migration](https://learn.microsoft.com/azure/data-explorer/security-network-migrate-vnet-to-private-endpoint)).
  Design private access with private endpoints.

## Platform architecture

### Topology and flows

Logical view, version 0.3, 2026-12-08, guidance maturity, owner unverified. It
answers where data, queries and management cross trust boundaries. Editable
source:
[data-explorer-platform-logical.mmd](../../diagrams/data-explorer-platform-logical.mmd).
Solid arrows are primary flows. Dotted arrows are supporting or optional flows.
The diagram shows the proposed design. The adopting team still needs to test these paths.

```mermaid
flowchart LR
  sources["event sources and pipelines"]
  hubs["Event Hubs data connection source"]
  consumers["query consumers and applications"]
  operators["operators and deployment pipeline"]
  entra["Microsoft Entra ID"]
  pe["private endpoint and private DNS"]
  subgraph cluster["Trust boundary: Data Explorer cluster, one region"]
    ingest["Ingestion: queued, or optional streaming"]
    db["databases, roles and retention policy"]
    query["Query and command endpoint"]
    identity["Cluster managed identity"]
    diag["Cluster diagnostic setting"]
  end
  keys["Customer-managed key in Key Vault"]
  logs["Azure Monitor and alerts"]
  copy["Protected recovery storage"]
  second["Recovery cluster with private endpoint and DNS"]
  outbound["Outbound access to verify"]

  sources -->|"send data"| pe
  ingest -.->|"reach restricted source"| outbound
  outbound -.->|"access approved by source owner"| hubs
  hubs -.->|"Events"| ingest
  sources -.->|"publish events"| hubs
  sources -.->|"parallel ingestion"| second
  hubs -.->|"own data connection and consumer group"| second
  consumers -.->|"redirect on failover"| second
  consumers -->|"query"| pe
  operators -->|"query-plane administration"| pe
  operators -->|"Azure resource management"| cluster
  pe -->|"private connection"| ingest
  pe -->|"private connection"| query
  ingest -->|"write"| db
  query -->|"read and manage"| db
  consumers -->|"Sign in"| entra
  identity -.->|"Wrap or unwrap key"| keys
  db -.->|"Export history and new records"| copy
  diag -->|"Diagnostic logs"| logs
```

Text view:

- Sources send data directly, or through an optional Event Hubs data
  connection. Where that source restricts network access, the cluster needs its
  own approved outbound path, which you must prove (DX-D2).
- Consumers query through a private endpoint.
- Operators manage the Azure resource and the databases on separate privileged
  paths.
- A second cluster that ingests in parallel is optional. It needs its own
  private endpoint, DNS, data connection and consumer group.

Network reachability does not authorise ingestion or querying. Downstream use of
query results is outside the platform.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Cluster and databases | Analytics service, S-REQ-001, 003, 004. | A cluster is deployed into one region ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)). | Platform |
| Ingestion | Data delivery, S-REQ-001, 003. | Queued or streaming. Optional Event Hubs data connection. | Source owners and platform |
| Identity and authorisation | S-REQ-002. | Every query and command is authenticated and authorised. Programmatic clients use Microsoft Entra access tokens ([access control](https://learn.microsoft.com/kusto/access-control/)). | Identity, security and platform |
| Network and DNS | S-REQ-002. | Private endpoint and private DNS zones. GR-001 and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (Recommended). | Network |
| Encryption keys | S-REQ-002. | Microsoft-managed key by default ([encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-overview)). | Security and platform |
| Monitoring | S-REQ-005. | Metrics and diagnostic settings to an agreed destination. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription placement and governance scope. | Region and cluster boundaries unverified. |
| Identity | Identity team provides identities and groups. Platform grants database roles. | Role model, access review and emergency access unverified. |
| Networking | Network team provides subnet, routing and DNS. Platform configures the cluster. | End-to-end resolution and source connectivity untested. |
| Governance | Governance sets policy and exceptions. Consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Signals, retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.
Where a statement cites Microsoft Learn, it describes product behaviour or
Microsoft advice.

### DX-D1: interface and ingestion (S-REQ-001)

Consider the service for KQL-oriented event exploration where query and
ingestion needs fit. Validate each source connector and client.

| Ingestion option | Behaviour to design for | Recommendation |
| --- | --- | --- |
| Queued | Default batching limits are 5 minutes, 1 GB and an item count on which sources conflict: 1000 ([ingestion overview](https://learn.microsoft.com/azure/data-explorer/ingest-data-overview)) or 500 ([batching policy](https://learn.microsoft.com/kusto/management/batching-policy)). A queued ingestion command is limited to 6 GB ([ingestion overview](https://learn.microsoft.com/azure/data-explorer/ingest-data-overview)). | Use as the default where this latency is acceptable. Check the effective batching policy (DX-OPEN-001). |
| Streaming | A request is limited to 4 MB and concurrent requests to six per core. Enabling it reduces hot cache space even if unused ([streaming ingestion](https://learn.microsoft.com/azure/data-explorer/ingest-data-streaming)). | Enable only for a stated latency need. |
| Event Hubs data connection | Uses keys unless a managed identity is specified. Each connection needs its own consumer group ([Event Hubs ingestion](https://learn.microsoft.com/azure/data-explorer/ingest-data-event-hub-overview)). | Specify a managed identity (GR-002) and a dedicated consumer group. |

To set up a managed identity data connection
([Event Hubs ingestion](https://learn.microsoft.com/azure/data-explorer/ingest-data-event-hub-overview)):

1. The platform team adds a managed identity to the cluster.
2. The source owner grants that identity the Azure Event Hubs Data Receiver role
   on the event hub.
3. The platform team sets a managed identity policy on the target database.
4. The platform team creates the connection with managed identity
   authentication. Check that a test event arrives in the target table.

### DX-D2: access, network and encryption (S-REQ-002)

**Network.** By default a cluster is reachable on public URLs by anyone with a
valid identity on it
([network security](https://learn.microsoft.com/azure/data-explorer/security-network-overview)).
Use a private endpoint and disable public network access (GR-001).

The subnet must be at least /28. Microsoft advises /24 for extreme ingestion
workloads
([private endpoint](https://learn.microsoft.com/azure/data-explorer/security-network-private-endpoint)).
Size it before deployment.

The private endpoint subresource is `cluster`, with DNS zones
`privatelink.{regionName}.kusto.windows.net`,
`privatelink.blob.core.windows.net`, `privatelink.queue.core.windows.net` and
`privatelink.table.core.windows.net`
([private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)).
The storage zones may already serve other workloads, so apply the DNS checks in
[GR-001](../../standards/all-resources/GR-001-network-isolation.md).

**Outbound paths.** GR-001 limits outbound paths to documented needs.

The cluster can create managed private endpoints to Event Hubs, IoT Hub,
Storage, Data Explorer, Azure SQL and Digital Twins. For Storage and Event Hubs,
Microsoft recommends instead a managed identity with the trusted Azure services
network exception
([private endpoint](https://learn.microsoft.com/azure/data-explorer/security-network-private-endpoint)).

The repository's [Event Hubs standard](../../standards/event-hubs.md) turns that
exception off unless it is approved. Choose for each source:

- Use Microsoft's recommendation where the source owner and security approve the
  exception.
- Otherwise, use a managed private endpoint. The source owner approves it.
  Record the deviation from Microsoft's recommendation and the reason.

Whether the exception works with Event Hubs public network access disabled is
unverified (DX-OPEN-005). The
[Event Hubs firewall article](https://learn.microsoft.com/azure/event-hubs/event-hubs-ip-filtering)
describes it as a firewall bypass.

Do not select a data connection for use until you prove its path:

1. Leave the source in its production network setting.
2. Create the data connection and get the source owner's approval.
3. Send a known number of test events.
4. Query the target table. The path works when the count matches.

If it fails, do not open the source to public access to make it work. Have the
source application send data to the cluster by queued ingestion through the
cluster's private endpoint, and test that instead.

**Outbound restriction.** Enable restricted outbound access. Keep an approved
list of destinations for export, external tables, cross-cluster queries and
plugins, with an owner.

- Restricted outbound access does not apply to ingestion. Do not rely on it to
  control where data is ingested from.
- Configure either a fully qualified domain name (FQDN) allowlist or callout
  policies (rules for outbound calls). Configuring both is an error.
- Callout policies are in preview. The FQDN allowlist does not support `webapi`
  callouts
  ([restrict outbound access](https://learn.microsoft.com/azure/data-explorer/security-network-restrict-outbound-access)).
- Recommended: use the FQDN allowlist unless a stated need requires callout
  policies. Test each destination type (DX-OPEN-005).

**Transport.** The minimum TLS version of the query, ingestion and data
connection paths is unverified here. Require TLS 1.2 or higher on clients
(GR-002), and test that older versions fail.

**Tenant trust.** `trustedExternalTenants` defaults to all tenants. An empty
array allows only identities from the cluster's own tenant
([cross-tenant access](https://learn.microsoft.com/azure/data-explorer/cross-tenant-query-and-commands)).
Set it empty unless a named cross-tenant need is approved.

**Identity and roles.**

- Prefer managed identity for applications. An application ID and key behave
  like a username and password
  ([access control](https://learn.microsoft.com/kusto/access-control/)).
- Give sources the database `ingestors` role, which can ingest but not query
  ([database roles](https://learn.microsoft.com/kusto/management/manage-database-security-roles)).
- The `viewer` role cannot be limited to some tables in a database
  ([database roles](https://learn.microsoft.com/kusto/management/manage-database-security-roles)).
  Use separate databases where consumers must not see each other's tables, or
  assess a finer control separately.
- Restrict `AllDatabasesAdmin`, `AllDatabasesViewer` and `AllDatabasesMonitor`,
  which apply across all databases
  ([cluster permissions](https://learn.microsoft.com/azure/data-explorer/manage-cluster-permissions)).
- Restrict Azure roles on the cluster resource too, and make elevation
  time-bound (DX-T4).

**Urgent revocation.** Removing a user from a group can take up to three hours
to apply. After you remove the user, force a refresh
([access control](https://learn.microsoft.com/kusto/access-control/)). To do
this for another principal you need `AllDatabasesMonitor` access:

```kusto
.clear cluster cache groupmembership with (principal='<PrincipalFQN>', group='<GroupFQN>')
```

**Encryption.** Virtual machine cache storage is not encrypted by default
([encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-overview)).
Enable disk encryption before onboarding data. Enabling it can take up to 20
minutes, during which the cluster is unavailable
([disk encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-disk)).
Decide on double encryption at creation.

Use a customer-managed key only for a documented need (GR-002). These apply
([security](https://learn.microsoft.com/azure/data-explorer/security)):

- Keep the vault in the cluster's region and Microsoft Entra directory.
  The cluster's managed identity cannot use a key across directories.
- The key vault must have soft delete and purge protection ("Do Not Purge")
  enabled.
- The identity used for key access needs the Get, Unwrap Key and Wrap Key
  permissions.
- Rotating the key does not re-encrypt existing data.
- The service suspends the cluster when it finds that key access is revoked. The
  cluster resumes automatically when access returns.

Before adopting a customer-managed key:

- Give the cluster's managed identity used for key access only those key
  permissions (Get, Unwrap Key and Wrap Key).
- Give them to no other identity for this purpose.
- Name owners for rotation, expiry alerts, key recovery and incident response.

See the
[Key Vault standard](../../standards/key-vault.md). Assume that permanent loss
of the key makes the data unreadable. That outcome is unverified here
(DX-OPEN-007).

### DX-D3: availability, retention and recovery (S-REQ-003)

Agree RPO, RTO, retention and replay before choosing an option. Retention is not
a backup.

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Zone-redundant cluster | Compute is spread across zones and data uses zone-redundant storage ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)). | Recommended for production where the region and SKU support it. Choose at creation: migrating a non-zonal cluster is in preview, and zone support cannot be removed. |
| Zonal cluster | The zone choice applies to compute only. Data stays on locally redundant storage and might be in a different zone ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)). | Not a substitute for zone redundancy. |
| Several clusters in paired regions | For critical applications with no tolerance for outages, Microsoft advises multiple clusters across paired regions, all ingesting in parallel and with the same SKU ([business continuity](https://learn.microsoft.com/azure/data-explorer/business-continuity-overview)). | Highest cost. Design every item in the list below. |
| Hot standby | A second cluster ingests in parallel but is not available to query until failover. It can be smaller ([business continuity](https://learn.microsoft.com/azure/data-explorer/business-continuity-overview)). | Lower cost than two active clusters. Needs a redirection step. |
| Recovery cluster on demand | Continuous export to geo-redundant storage, then a new cluster built and loaded after a disaster ([business continuity](https://learn.microsoft.com/azure/data-explorer/business-continuity-overview)). | Lowest cost. Highest RPO, RTO and effort. |
| Rebuild from source | Backfill from Event Hubs can retrieve only events still in its retention period ([Event Hubs connection](https://learn.microsoft.com/azure/data-explorer/create-event-hubs-connection)). | Keep an authoritative copy outside the cluster for as long as recovery needs it, and test the rebuild. |

**A second cluster needs more than parallel ingestion.** The platform service
owner names an owner for each item:

- Source resilience. A source in one region fails with that region. The
  adopting organisation supplies the resilience each source needs.
- Event Hubs geo-disaster recovery. Data Explorer does not support alias
  namespaces. Create one data connection to the primary namespace and one to the
  secondary. Failover between the namespaces is your job
  ([Event Hubs ingestion](https://learn.microsoft.com/azure/data-explorer/ingest-data-event-hub-overview)).
- A data connection and a dedicated consumer group for each cluster.
- History from before the cluster existed. A new connection reads only new
  events unless you set an earlier retrieval start date, limited to the event
  hub's retention
  ([Event Hubs ingestion](https://learn.microsoft.com/azure/data-explorer/ingest-data-event-hub-overview)).
  Load older data from the authoritative copy.
- A private endpoint and DNS for the second cluster.
- Who declares failover, and how clients are redirected.
- A check that the clusters hold the same data and definitions.

**Protected copy.** Assess continuous export of the data that must survive to
separately protected storage, which cluster administrators cannot delete
(DX-OPEN-006). The data owner names who holds the authoritative copy, how long
it is kept and who proves it can be loaded. See the
[Blob Storage standard](../../standards/blob-storage.md).

[Continuous export](https://learn.microsoft.com/kusto/management/data-export/continuous-data-export?view=azure-data-explorer)
starts with new records. Export older rows separately through the job's
`StartCursor` so the two exports meet at the same boundary. Keep a list of the
historical files and the files that the continuous export job reports as successful.
An interrupted write can leave duplicate or incomplete files in storage.
Rebuild from the verified list and reconcile record counts and keys on both
sides of the boundary before relying on the copy.

**Accidental table drop.** Set recoverability to enabled in the retention policy
before you need it. A database admin can then undo the drop
([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer),
[undo drop table](https://learn.microsoft.com/kusto/management/undo-drop-table-command)):

```kusto
.show database <DatabaseName> journal
| where Event == "DROP-TABLE" and EntityName == "<TableName>"
| project OriginalEntityVersion

.undo drop table <TableName> version="<Version>"
```

Run each command separately, in the database the table was in. Check that the
result shows each extent as recovered. Undo has limits
([undo drop table](https://learn.microsoft.com/kusto/management/undo-drop-table-command)):

- Extents already removed from storage cannot be recovered.
- It cannot go back to a version earlier than a purge on that database.
- If a table name was dropped several times, only the latest drop can be undone.

**Rebuild definitions.** A copy of the data is not enough. Keep these in source
control and apply them by pipeline to every cluster:

- table schemas, ingestion mappings, functions and views;
- update, retention, caching and batching policies;
- database roles; and
- data connection definitions.

Time a rebuild from an empty cluster, including data load and client
repointing, and compare it with the agreed RTO.

**Lock.** Put at least a Delete lock on production clusters. Where Terraform
manages the cluster, follow the cluster lock article and use a read-only lock.
Remove it only for a reviewed change, then restore it. Test routine operations,
such as restarting a stopped cluster, with the lock on. If you keep only a
Delete lock, record the deviation and who approved it. A lock does not replace
the controls on data inside the cluster (DX-T2).

### DX-D4: tier, capacity and cost (S-REQ-004–006)

**Share a cluster or not.** Recommended: share one cluster, with a database for
each team. Give a team its own cluster when it needs a different region,
encryption, network, recovery or auto-stop setting. Do the same when its load
cannot be contained.

- Sharing a cluster means one team's heavy queries or ingestion can starve
  others. Microsoft names workload groups and caching and storage policies as
  mitigations
  ([multitenancy](https://learn.microsoft.com/azure/data-explorer/multi-tenant)).
- A database for each team allows separate retention and caching policies.
  Microsoft does not recommend one table for each team in a shared database
  ([multitenancy](https://learn.microsoft.com/azure/data-explorer/multi-tenant)).
- Workload groups limit and monitor queries and management commands. They do not
  cover streaming ingestion requests
  ([workload groups](https://learn.microsoft.com/kusto/management/workload-groups)).
- Cost allocation for each database or team is unverified (DX-OPEN-008).

**Size.** Profile ingestion rate, query concurrency and retention before
choosing size.

1. Gather the inputs: region, environment, uncompressed data per day, hot cache
   days, total retention days and estimated compression.
2. Enter them in the
   [pricing calculator](https://learn.microsoft.com/azure/data-explorer/pricing-calculator),
   which can select a SKU and estimate monthly cost.
3. Start with the smallest SKU that meets the initial need. Choose compute
   optimised for high query volumes, or storage optimised for large cached data
   ([choose a SKU](https://learn.microsoft.com/azure/data-explorer/manage-cluster-choose-sku)).
4. The platform service owner and finance approve the result (recommended roles,
   not yet agreed).
5. Load test, then adjust. Azure Advisor SKU recommendations do not support
   clusters with managed private endpoints
   ([Advisor](https://learn.microsoft.com/azure/data-explorer/azure-advisor)).

Facts that affect the choice:

- Production clusters have at least two engine and two data management nodes and
  operate under the service level agreement (SLA). Dev/Test clusters have one of
  each, with no redundancy and no SLA
  ([choose a SKU](https://learn.microsoft.com/azure/data-explorer/manage-cluster-choose-sku)).
  Use Dev/Test only for non-production.
- SKU availability varies by region and zone. Changing or scaling up the SKU may
  disrupt service for one to three minutes
  ([choose a SKU](https://learn.microsoft.com/azure/data-explorer/manage-cluster-choose-sku)).
- The limits are 20 clusters per region per subscription and 10,000 databases
  per cluster
  ([service limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits)).
- The default concurrent query limit is cores per node multiplied by 10
  ([query limits](https://learn.microsoft.com/kusto/concepts/query-limits)).
- Compute is the most significant part of cluster cost
  ([choose a SKU](https://learn.microsoft.com/azure/data-explorer/manage-cluster-choose-sku)).
  The service markup is billed on engine vCPUs and is not charged for dev
  clusters. Storage is billed as locally redundant or zone-redundant
  ([pricing calculator](https://learn.microsoft.com/azure/data-explorer/pricing-calculator)).

**Cache and scaling.** Decide these before production:

- the hot cache period for each database, from how far back normal queries read;
- manual or optimized autoscale, with minimum and maximum instance counts. The
  autoscale limits are unverified.

**Cost items.** Include the second or standby cluster, Event Hubs, exported
copies, log ingestion (including query text), private endpoints and a
customer-managed key. Reservation options and prices are unverified. Set a
budget with an alert. The adopting organisation supplies the amount and the
recipient.

**Auto-stop.** Clusters are created with `enableAutoStop = true`. A cluster with
no ingestion or queries for 5 days stops. The interval is fixed, and you must
restart the cluster manually
([auto-stop](https://learn.microsoft.com/azure/data-explorer/auto-stop-clusters)).
A stopped cluster cannot be queried or ingest data. Restart takes about 10
minutes, and the hot cache takes longer to load
([create a cluster](https://learn.microsoft.com/azure/data-explorer/create-cluster-and-database)).

These types are not stopped automatically: leader clusters (clusters whose
databases other clusters follow), clusters deployed in a virtual network,
start-for-free clusters and clusters with the setting off
([auto-stop](https://learn.microsoft.com/azure/data-explorer/auto-stop-clusters)).

Set `enableAutoStop` to `false` for production and recovery clusters, unless the
service owner accepts the outage and the manual restart. Leave it on for
non-production clusters where both are acceptable.

## Security and threat model

Assets include event data, query text, credentials, keys, configuration and
logs. A formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| DX-T1: unauthorised source or query access | S-REQ-002. GR-001 and GR-002. | Private endpoint, public access disabled, restricted tenant trust, least-privilege roles, query and command logs, alerts on role changes. Security and platform. | Test allowed and denied roles, tenants and paths. Compromised identities and delayed group removal remain. |
| DX-T2: event loss, replay gaps, wrong retention or deletion | S-REQ-003. | Resource lock for the Azure resource. For data: few administrators with time-bound elevation, reviewed command scripts, recoverability enabled in retention policies, alerts on destructive commands, an authoritative external copy. Source, data and platform owners. | Exercise table-drop undo, backfill and rebuild. Soft delete and purge are not recoverable. Loss beyond the external copy or source retention remains. |
| DX-T3: data exfiltration by export, external table, cross-cluster query or plugin | S-REQ-002. GR-001. | Restricted outbound access, approved destination list, least-privilege roles and alerts on export commands. Security and platform. | Test that export to an unapproved destination is denied. Misuse of an approved destination remains. |
| DX-T4: change through Azure Resource Manager that opens or weakens the cluster | S-REQ-002. GR-001. | Few Azure role holders with time-bound elevation. Activity log alerts on principal assignment, public access, tenant trust, outbound, lock and diagnostic setting changes. Identity, security and platform. | Make a test change and check the alert fires. A permitted administrator can still make the change. |

Azure roles matter because cluster roles such as `AllDatabasesAdmin` can be
granted as Azure resources
([principal assignments](https://learn.microsoft.com/azure/templates/microsoft.kusto/clusters/principalassignments)).
Treat anyone who can write that resource type as able to reach the data.

**Audit logging.** Enable at least the command and query diagnostic log
categories, send them to a restricted destination and agree retention. Alert on
role changes and destructive or export commands. Whether these logs capture
every such action, and whether another audit source is needed, is unverified
(DX-OPEN-007).

Changes made through Azure Resource Manager appear in the Azure activity log,
which keeps events for 90 days. Export it to keep them longer. Requests rejected
during authentication or authorisation do not appear there
([activity log](https://learn.microsoft.com/azure/azure-monitor/fundamentals/activity-log)).

Query and command logs contain query text
([monitoring](https://learn.microsoft.com/azure/data-explorer/monitor-data-explorer)).
Treat the log destination as holding data that may be sensitive and restrict
access to it. Residual-risk acceptance and risk owners are unverified.

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [Private cluster pattern](../../patterns/data/explorer-standard.md), with a cluster module, example and mock tests. | Database creation, ingestion connections, grants and end-to-end recovery remain outside the cluster module. |

Related patterns cover dependencies, not Data Explorer itself:
[private Event Hubs](../../patterns/integration/private-event-hubs.md) and
[central monitoring](../../patterns/management/central-monitoring.md).
For the cluster itself, see the [Data Explorer standard](../../standards/data-explorer.md).

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | DX-D3 | Zone and multi-region options add cost. Interruption, backfill and rebuild untested. |
| Security | DX-D2 | Private access and outbound restriction add DNS and integration work. Negative tests missing. |
| Cost Optimization | DX-D4 | Headroom, retention and always-on clusters raise spend. Auto-stop affects availability. |
| Operational Excellence | DX-D3, DX-D4 | Candidate [operations runbook](../../runbooks/data-explorer-operations.md) exists (untested). Alert ownership missing. |
| Performance Efficiency | DX-D1, DX-D4 | No benchmark. Streaming reduces hot cache space. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Monitoring.** Diagnostic logs are disabled by default. Enable the audit
categories above and the others needed. Ingestion logs do not cover streaming
ingestion, direct ingestion to the cluster URI, ingestion from query or
`.set-or-append` commands
([monitoring](https://learn.microsoft.com/azure/data-explorer/monitor-data-explorer)).

Alert on `KeepAlive`, which indicates the cluster responds to queries, and on
`EventsDropped`, which counts events a data connection drops permanently. Use
the cache utilisation factor metric. `CacheUtilization` is deprecated
([metric reference](https://learn.microsoft.com/azure/data-explorer/monitor-data-explorer-reference)).

`EventsDropped` does not cover direct queued ingestion, so also alert on:

- failed ingestion results;
- ingestion latency or queue age, with a threshold well inside the 7-day buffer;
- ingestion utilisation, CPU, cache utilisation factor and throttled queries; and
- a stopped cluster.

Confirm the metric and log names for these in the metric reference. For
streaming and direct ingestion, which ingestion logs miss, have each source
record failed requests and reconcile sent against stored counts. The adopting
organisation supplies thresholds and alert routing.

| Activity | Platform | Consumer or source owner |
| --- | --- | --- |
| Onboard | Create database, roles, retention and data connection. Remove a read-only lock for this reviewed change, then restore it (DX-D3). | Supply schema, volume, classification and recovery needs. Test ingestion and queries. |
| Operate | Monitor health, capacity, ingestion failures and cost. Restart stopped clusters. | Monitor source delivery and own queries. |
| Change | Review retention, SKU and plan output for data loss or replacement. | Test schema and client compatibility, replay and rollback. |
| Recover | Run the first actions below. | Confirm which data is missing, replay from source and check results. |
| Offboard | Revoke access. Remove data connections and data only with authorisation. | Data owner authorises export, retention and disposal. |

**Recover: first actions.** These roles are recommended, not agreed.

- **Deleted cluster.** The platform on-call opens a support ticket at once,
  within the 14-day soft-delete period if the cluster qualifies. Start a rebuild
  plan in parallel, because recovery may not be possible.
- **Dropped table.** A database admin follows the undo steps in DX-D3.
- **Other data loss.** Stop the command or pipeline that causes it. The data
  owner decides what to reload from the source or authoritative copy.
- **Region failure.** The platform service owner declares it. The platform team
  fails over or rebuilds, then repoints clients. Consumers verify data.

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify ingestion and query identities, tenant grants and key custody. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify query audit events, source replay and export destinations. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify cluster support, reviewed data commands and configuration drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

An external implementation option is the Azure Verified Module for Terraform,
`Azure/avm-res-kusto-cluster/azurerm`, pinned to an exact version. The Terraform
section of the
[cluster template reference](https://learn.microsoft.com/azure/templates/microsoft.kusto/2023-05-02/clusters)
lists it.

- The [registry](https://registry.terraform.io/modules/Azure/avm-res-kusto-cluster/azurerm/0.3.0)
  showed version 0.3.0 on 2026-12-08. It is a pre-1.0 release.
- It creates `azurerm_kusto_cluster`, so write policy checks for that type.
  Confirm the types in your plan.
- Its input list showed none for callout policies, managed private endpoints or
  data connections. Plan those separately.

Microsoft Learn also links the `azurerm_kusto_cluster` and
`azurerm_kusto_database` resources
([automated deployment](https://learn.microsoft.com/azure/data-explorer/automated-deploy-overview)).
The repository [cluster module](../../../infra/terraform/modules/data/data-explorer/README.md) uses AzureRM directly.
Its [example](../../../infra/terraform/examples/data-explorer/README.md) and mock tests cover selected settings.
The [runbook](../../runbooks/data-explorer-operations.md) covers operator checks. Client paths and recovery are not proved.

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002. [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No Data Explorer Checkov, OPA or Azure Policy control established. Assignment not evidenced. | Network and policy |
| S-REQ-002. [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Same gap. | Security and engineering |
| S-REQ-004. [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

### Order of work

1. **Decide before creation.** Region, zones, SKU, double encryption,
   customer-managed key, subnet size, shared or dedicated cluster, and recovery
   option.
2. **Create.** Deploy with zones, private endpoint, DNS and `enableAutoStop` set
   as decided. It worked when clients resolve and reach the private endpoint.
3. **Configure before data.** Enable disk encryption, disable public access,
   empty `trustedExternalTenants`, restrict outbound access, assign
   cluster-level roles, and enable diagnostic logs and alerts. It worked when a
   read of each setting matches the decision.
4. **Onboard.** Work in this order:
   1. Create the database.
   2. Set its retention policy, with recoverability, and its database roles. It
      worked when `.show database <DatabaseName> policy retention` and
      `.show database <DatabaseName> principals` match the decision.
   3. Only then create tables, mappings and data connections, or send data.
   4. Add the lock (DX-D3) last. Child resources inherit a parent lock
      ([resource locks](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources)),
      so a read-only lock would block creating databases and data connections
      through Azure Resource Manager. It worked when a read of the lock shows
      the chosen level.
5. **Verify.** Run the smoke test, then the validation checklist.

## Promotion gates and acceptance

The gates in the [shared baseline](selection-platform-common.md) apply. Design,
architecture approval, deployable and environment verification are all open,
with no reviewer acceptance.

## Validation checklist

Run this smoke test first, from a client network that uses the private endpoint:

1. Create an empty test table.
2. Send a sample with a known number of rows by queued ingestion.
3. Wait longer than the batching delay.
4. Run `<TableName> | count`. Expect the number of rows you sent.
5. Check the failed ingestion log and the ingestion result metric. Expect no
   failures.

Then complete the checklist:

- [ ] Agree requirements, measurable targets, contract and owners.
- [ ] Review boundaries, threat model and residual risk.
- [ ] Confirm region, zone, SKU and feature support with current sources.
- [ ] Confirm the `opt-out-of-soft-delete` tag is absent from templates and
      clusters that hold data to keep.
- [ ] Test private DNS, denied access, tenant restrictions and older TLS.
- [ ] Prove the outbound path to each restricted source and test a denied export.
- [ ] Confirm query and command logs arrive and destructive-command alerts fire.
- [ ] Confirm an activity log alert fires for a test control plane change.
- [ ] Test ingestion failure and latency alerts.
- [ ] Test undoing a table drop.
- [ ] Test ingestion interruption, backfill and a timed rebuild from an empty
      cluster, including client repointing.
- [ ] Establish pattern, module and guardrail evidence.
- [ ] Record separate gate acceptances.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| DX-OPEN-001 | Verify ingestion, replay, recovery and privacy. Resolve the source conflict on the default batch item count: the ingestion overview gives 1000 and the batching policy article gives 500. | Platform and source owners |
| DX-OPEN-002 | Establish deployment and controls, including testing the module version and inputs, its maturity, and built-in Azure Policy definitions. | Engineering and policy owners |
| DX-OPEN-003 | Resolve the conflict between the reliability guide and the deletion article on cluster recovery. | Platform and evidence verifier |
| DX-OPEN-004 | Verify SLA percentage, prices, reservation options, optimized autoscale limits, older compute SKU retirement dates and any other retirements. No complete retirement list was checked. | Platform and evidence verifier |
| DX-OPEN-005 | Verify connectivity to each source, including whether the trusted services exception works with public network access disabled. Verify how outbound restriction applies to each destination type, and the minimum TLS version. | Network, security and evidence verifier |
| DX-OPEN-006 | Test continuous export, standby options and table-drop undo. Recovery after commands that clear data or extents is unverified. | Platform and data owners |
| DX-OPEN-007 | Verify which in-cluster commands a resource lock blocks, audit log coverage, and the outcome of permanent customer-managed key loss. | Security and evidence verifier |
| DX-OPEN-008 | Decide workload group limits and a cost allocation method for each database or team. | Platform and finance |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [Analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
- [ADR catalogue](../../standards/decisions/README.md) and [data patterns](../../patterns/data/README.md)
- DX-SRC-001 — [Azure Data Explorer overview](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview)

Product statements rest on the Microsoft Learn pages linked beside them. Module
details rest on the module's registry and repository pages. No Azure deployment,
test or independent review is evidenced.
