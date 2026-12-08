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
| Status and version | Design, 0.2 |
| Domain | Data and analytics; dependencies on integration, networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

A shared event and telemetry analytics capability is recommended for workload
teams. Azure Data Explorer is a fully managed analytics platform for analysing
high volumes of data in near real time
([overview](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview)).
The design was selected from the analytics guide (S-SRC-001). No business case,
baseline, target estate, funding or approval has been supplied.

## Applicability and boundaries

Use the
[analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
to confirm fit; it positions this service for time-stamped events and telemetry
queried with Kusto Query Language (KQL). This is not a complete ingestion
pipeline, a workload schema or an enterprise monitoring platform. Source owners
operate delivery. Consumers own data meaning, queries, classification and
recovery requirements. Assume enterprise identity, connectivity, DNS,
governance and monitoring can be provided; their readiness is unverified.

The [shared baseline](selection-platform-common.md) defines S-REQ-001–006,
source provenance, lifecycle activities, control gaps and gates.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Query and command access for people and applications; ingestion for approved sources. Client and connector versions TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Cluster tier, size, zone support, ingestion method and encryption options are candidates. Region, identity, network, classification, volume and recovery needs are inputs the adopting organisation supplies. | Platform, security and consumer roles; agreement unverified. |
| Expectations | Availability, support hours, ingestion latency, RPO, RTO, retention and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | Platform recommends cluster and database administration; source owners run ingestion; consumers own queries and data; enterprise teams provide dependencies. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. Decisions DX-D1–D4 are local recommendations, not ADRs.

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | DX-D1: event analytics interface and ingestion variants. | Client and connector tests not run; platform and consumer. |
| S-REQ-002 | DX-D2: access, network and encryption; DX-T1. | Allowed and denied access, DNS and tenant tests not run; security and network. |
| S-REQ-003 | DX-D3: deletion, retention, replay and region failure; DX-T2. | RPO, RTO and rebuild test unverified; data and service owners. |
| S-REQ-004 | DX-D4: tier, capacity, limits and cost. | Load profile and benchmark absent; platform and finance. |
| S-REQ-005 | Operating model. | Runbooks, alerts and support unverified; operations. |
| S-REQ-006 | Deployment and guardrails. | No implementation or control evidence; engineering and security. |

## Data loss, irreversible choices and replacement

Read this before the design detail.

- **No native backup.** The service has no native backup and restore, and a
  cluster in one region is unavailable, with its data, if that region fails
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)).
- **Deletion.** The reliability guide calls accidental cluster or database
  deletion irrecoverable
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)).
  The deletion article says a cluster active for more than 14 days is soft
  deleted for 14 days, and recovery needs a support ticket. The same article
  says the opt-out-of-soft-delete tag makes deletion immediate and permanent
  ([delete a cluster](https://learn.microsoft.com/azure/data-explorer/delete-cluster)).
  Plan as if deletion cannot be undone, and do not set that tag on clusters
  that hold data to keep.
- **Forced replacement.** Microsoft advises a Delete lock, partly because
  infrastructure-as-code tools such as Terraform may try to delete and recreate
  a cluster when a read-only property changes
  ([business continuity](https://learn.microsoft.com/azure/data-explorer/business-continuity-overview)).
  Review every plan for replacement.
- **What a lock does not cover.** Treat a Delete lock as protection for the
  Azure resource only. Assume it does not stop commands inside the cluster, such
  as dropping a table, clearing data or extents, purging or shortening
  retention. The lock article was not checked for this design. DX-T2 lists the
  controls for those actions.
- **Retention changes.** A new soft-delete period applies to existing data as
  well as new data, so shortening it can remove data. Recoverability, when
  enabled, allows recovery for 14 days after soft deletion
  ([retention policy](https://learn.microsoft.com/kusto/management/retention-policy)).
- **Purge** is final and irreversible
  ([data purge](https://learn.microsoft.com/kusto/concepts/data-purge)).
- **Ingestion backlog.** Queued data is buffered for up to 7 days. If the
  cluster lacks capacity to ingest it in that window, it is dropped
  ([ingestion overview](https://learn.microsoft.com/azure/data-explorer/ingest-data-overview)).
- **Choices fixed once made.** Availability zone support cannot be removed
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)).
  Double encryption can be enabled only at cluster creation
  ([double encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-double)).
  The size of a private endpoint subnet for a cluster cannot be changed after
  deployment
  ([private endpoint](https://learn.microsoft.com/azure/data-explorer/security-network-private-endpoint)).
- **Retirement.** Virtual network injection was retired by 1 February 2025
  ([migration](https://learn.microsoft.com/azure/data-explorer/security-network-migrate-vnet-to-private-endpoint)).
  Design private access with private endpoints.

## Platform architecture

### Topology and flows

Logical view, version 0.2, 2026-12-08, guidance maturity, owner unverified. It
answers where data, queries and management cross trust boundaries. Editable
source:
[data-explorer-platform-logical.mmd](../../diagrams/data-explorer-platform-logical.mmd).
Solid arrows are primary flows; dotted arrows are supporting or optional flows.
The diagram has not been rendered or visually inspected, and shows no deployed
component.

```mermaid
flowchart LR
  sources["External: event sources and pipelines"]
  hubs["Optional: Event Hubs data connection source"]
  consumers["External: query consumers and applications"]
  operators["External: operators and deployment pipeline"]
  entra["External: Microsoft Entra ID"]
  pe["Recommended: private endpoint and private DNS"]
  subgraph cluster["Trust boundary: Data Explorer cluster, one region"]
    ingest["Ingestion: queued, or optional streaming"]
    db["Recommended: databases, roles and retention policy"]
    query["Query and command endpoint"]
  end
  keys["Optional: customer-managed key in Key Vault"]
  logs["External: Azure Monitor and alerts"]
  second["Optional: second cluster in a paired region"]
  outbound["To verify: approved private outbound path from the cluster"]

  sources -->|"send data"| pe
  ingest -.->|"reach private source"| outbound
  outbound -.->|"connection approved by source owner"| hubs
  hubs -->|"data connection, managed identity"| ingest
  sources -.->|"publish events"| hubs
  sources -.->|"parallel ingestion"| second
  consumers -->|"query"| pe
  operators -->|"query-plane administration"| pe
  operators -->|"Azure resource management"| cluster
  pe -->|"private connection"| ingest
  pe -->|"private connection"| query
  ingest -->|"write"| db
  query -->|"read and manage"| db
  entra -.->|"authentication"| cluster
  keys -.->|"data encryption key"| cluster
  cluster -.->|"metrics and diagnostic logs"| logs
```

Text view: sources send data directly, or through an optional Event Hubs data
connection. Where that source is private, the cluster needs its own approved
outbound path to it, which is still to be verified (DX-D2). Consumers query
through a private endpoint. Operators manage the
Azure resource and the databases on separate privileged paths. A second cluster
that ingests in parallel is optional. Network reachability does not authorise
ingestion or querying. Downstream use of query results is outside the platform.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Cluster and databases | Analytics service, S-REQ-001, 003, 004. | A cluster is deployed into one region ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)). | Platform |
| Ingestion | Data delivery, S-REQ-001, 003. | Queued or streaming; optional Event Hubs data connection. | Source owners and platform |
| Identity and authorisation | S-REQ-002. | Every query and command is authenticated and authorised; programmatic clients use Microsoft Entra access tokens ([access control](https://learn.microsoft.com/kusto/access-control/)). | Identity, security and platform |
| Network and DNS | S-REQ-002. | Private endpoint and private DNS zones; GR-001 and [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) (Recommended). | Network |
| Encryption keys | S-REQ-002. | Microsoft-managed key by default ([encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-overview)). | Security and platform |
| Monitoring | S-REQ-005. | Metrics and diagnostic settings to an agreed destination. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription placement and governance scope. | Region and cluster boundaries unverified. |
| Identity | Identity team provides identities and groups; platform grants database roles. | Role model, access review and emergency access unverified. |
| Networking | Network team provides subnet, routing and DNS; platform configures the cluster. | End-to-end resolution and source connectivity untested. |
| Governance | Governance sets policy and exceptions; consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Signals, retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

### DX-D1: interface and ingestion (S-REQ-001)

Consider the service for KQL-oriented event exploration where query and
ingestion needs fit. Validate each source connector and client.

| Ingestion option | Behaviour to design for | Recommendation |
| --- | --- | --- |
| Queued | Default batching limits are 5 minutes, 1 GB and an item count on which sources conflict: 1000 ([ingestion overview](https://learn.microsoft.com/azure/data-explorer/ingest-data-overview)) or 500 ([batching policy](https://learn.microsoft.com/kusto/management/batching-policy)). A queued ingestion command is limited to 6 GB ([ingestion overview](https://learn.microsoft.com/azure/data-explorer/ingest-data-overview)). | Use as the default where this latency is acceptable. Check the effective batching policy; see DX-OPEN-001. |
| Streaming | A request is limited to 4 MB, concurrent requests to six per core, and enabling it reduces hot cache space even if unused ([streaming ingestion](https://learn.microsoft.com/azure/data-explorer/ingest-data-streaming)). | Enable only for a stated latency need. |
| Event Hubs data connection | Uses keys unless a managed identity is specified; give each connection its own consumer group ([Event Hubs ingestion](https://learn.microsoft.com/azure/data-explorer/ingest-data-event-hub-overview)). | Specify a managed identity (GR-002) and a dedicated consumer group. |

### DX-D2: access, network and encryption (S-REQ-002)

**Network.** By default a cluster is reachable on public URLs by anyone with a
valid identity on it
([network security](https://learn.microsoft.com/azure/data-explorer/security-network-overview)).
Use a private endpoint and disable public network access (GR-001). The subnet
must be at least /28
([private endpoint](https://learn.microsoft.com/azure/data-explorer/security-network-private-endpoint));
size it before deployment. The private endpoint subresource is `cluster`, with
DNS zones `privatelink.{regionName}.kusto.windows.net`,
`privatelink.blob.core.windows.net`, `privatelink.queue.core.windows.net` and
`privatelink.table.core.windows.net`
([private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)).
The storage zones may already serve other workloads, so apply the DNS checks in
[GR-001](../../guardrails/GR-001-network-isolation.md).

Restricted outbound access does not apply to ingestion
([restrict outbound access](https://learn.microsoft.com/azure/data-explorer/security-network-restrict-outbound-access)).
Do not rely on it to control where data is ingested from.

**Outbound paths.** GR-001 limits outbound paths to documented needs. These are
recommendations; the product support for them is unverified here (DX-OPEN-005).

- For each private source, such as an Event Hubs namespace with public access
  disabled, establish how the cluster reaches it. Assess managed private
  endpoints. The source owner approves the connection. Do not select a data
  connection until this path is proven.
- Enable restricted outbound access. Keep an approved list of destinations for
  export, external tables, cross-cluster queries and plugins, with an owner.
  Verify how restricted outbound access and callout limits apply to each.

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
- Removing a user from a group can take up to three hours to apply
  ([access control](https://learn.microsoft.com/kusto/access-control/)).
  Include this in urgent revocation procedures.

**Encryption.** Virtual machine cache storage is not encrypted by default
([encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-overview)).
Enable disk encryption before onboarding data; enabling it can take up to 20
minutes, during which the cluster is unavailable
([disk encryption](https://learn.microsoft.com/azure/data-explorer/cluster-encryption-disk)).
Decide on double encryption at creation. Use a customer-managed key only for a
documented need (GR-002). The key vault must be in the cluster's region, and the
service suspends the cluster when it finds that key access is revoked
([security](https://learn.microsoft.com/azure/data-explorer/security)).

Before adopting a customer-managed key:

- turn on soft delete and purge protection for the key vault;
- give only the cluster's managed identity the key permissions it needs; and
- name owners for rotation, expiry alerts, key recovery and incident response.

Assume that permanent loss of the key makes the data unreadable. The exact
permissions, rotation behaviour and key-loss outcome are unverified here.

### DX-D3: availability, retention and recovery (S-REQ-003)

Agree RPO, RTO, retention and replay before choosing an option. Retention is not
a backup.

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Zone-redundant cluster | Compute is spread across zones and data uses zone-redundant storage ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)). | Recommended for production where the region and SKU support it. Choose at creation: migrating a non-zonal cluster is in preview, and zone support cannot be removed. |
| Zonal cluster | The zone choice applies to compute only; data stays on locally redundant storage and might be in a different zone ([reliability](https://learn.microsoft.com/azure/reliability/reliability-data-explorer)). | Not a substitute for zone redundancy. |
| Several clusters in paired regions | For critical applications with no tolerance for outages, Microsoft advises multiple clusters across paired regions ([business continuity](https://learn.microsoft.com/azure/data-explorer/business-continuity-overview)). | Design each to ingest in parallel; cost and operating effort rise. |
| Rebuild from source | Backfill from Event Hubs can retrieve only events still in its retention period ([Event Hubs connection](https://learn.microsoft.com/azure/data-explorer/create-event-hubs-connection)). | Keep an authoritative copy outside the cluster for as long as recovery needs it, and test the rebuild. |

Also assess two options that this design has not verified (DX-OPEN-006):

- continuous export of the data that must survive to separately protected
  storage, which cluster administrators cannot delete; and
- a standby cluster of lower cost than a parallel one, using the patterns in the
  [business continuity article](https://learn.microsoft.com/azure/data-explorer/business-continuity-overview).

The data owner names who holds the authoritative copy, how long it is kept and
who proves it can be loaded.

**Rebuild definitions.** A copy of the data is not enough. Keep these in source
control and apply them by pipeline to every cluster:

- table schemas, ingestion mappings, functions and views;
- update, retention, caching and batching policies;
- database roles; and
- data connection definitions.

Time a rebuild from an empty cluster, including data load and client
repointing, and compare it with the agreed RTO.

Put a Delete lock on production clusters. It does not replace the controls on
data inside the cluster (DX-T2).

### DX-D4: tier, capacity and cost (S-REQ-004–006)

Profile ingestion rate, query concurrency and retention before choosing size.

- Production clusters have at least two engine and two data management nodes and
  operate under the service SLA. Dev/Test clusters have one of each, with no
  redundancy and no SLA
  ([choose a SKU](https://learn.microsoft.com/azure/data-explorer/manage-cluster-choose-sku)).
  Use Dev/Test only for non-production.
- SKU availability varies by region and zone, and changing or scaling up the
  SKU may disrupt service for one to three minutes
  ([choose a SKU](https://learn.microsoft.com/azure/data-explorer/manage-cluster-choose-sku)).
- The limits are 20 clusters per region per subscription and 10,000 databases
  per cluster
  ([service limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits)).
- The default concurrent query limit is cores per node multiplied by 10
  ([query limits](https://learn.microsoft.com/kusto/concepts/query-limits)).
- Compute is the most significant part of cluster cost
  ([choose a SKU](https://learn.microsoft.com/azure/data-explorer/manage-cluster-choose-sku)).
  The service markup is billed on engine vCPUs and is not charged for dev
  clusters; storage is billed as locally redundant or zone-redundant
  ([pricing calculator](https://learn.microsoft.com/azure/data-explorer/pricing-calculator)).

**Cache and scaling.** Decide these before production:

- the hot cache period for each database, from how far back normal queries read;
- manual or optimized autoscale, with minimum and maximum instance counts. The
  autoscale limits are unverified.

**Cost items.** Include the second or standby cluster, Event Hubs, exported
copies, log ingestion (including query text), private endpoints and a customer-
managed key. Reservation options and prices are unverified. Set a budget with an
alert; the adopting organisation supplies the amount and the recipient.

**Auto-stop.** Clusters are created with `enableAutoStop = true`. A cluster with
no ingestion or queries for 5 days stops, the interval is fixed, and it must be
restarted manually
([auto-stop](https://learn.microsoft.com/azure/data-explorer/auto-stop-clusters)).
A stopped cluster cannot be queried or ingest data. Restart takes about 10
minutes, and the hot cache takes longer to load
([create a cluster](https://learn.microsoft.com/azure/data-explorer/create-cluster-and-database)).
These types are not stopped automatically: leader clusters, clusters deployed in
a virtual network, start-for-free clusters and clusters with the setting off
([auto-stop](https://learn.microsoft.com/azure/data-explorer/auto-stop-clusters)).

Set `enableAutoStop` to `false` for production and recovery clusters, unless the
service owner accepts the outage and the manual restart. Leave it on for
non-production clusters where both are acceptable.

## Security and threat model

Assets include event data, query text, credentials, keys, configuration and
logs. A formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| DX-T1: unauthorised source or query access | S-REQ-002; GR-001/002 | Private endpoint, public access disabled, restricted tenant trust, least-privilege roles, query and command logs, alerts on role changes; security and platform. | Test allowed and denied roles, tenants and paths. Compromised identities and delayed group removal remain. |
| DX-T2: event loss, replay gaps, wrong retention or deletion | S-REQ-003 | Delete lock for the Azure resource. For data: few administrators with time-bound elevation, reviewed command scripts, recoverability enabled in retention policies, alerts on destructive commands, an authoritative external copy; source, data and platform owners. | Exercise backfill and rebuild. Recoverability is described here only for retention, and undoing a table drop is unverified. Loss beyond the external copy or source retention remains. |
| DX-T3: data exfiltration by export, external table, cross-cluster query or plugin | S-REQ-002; GR-001 | Restricted outbound access, approved destination list, least-privilege roles and alerts on export commands; security and platform. | Test that export to an unapproved destination is denied. Misuse of an approved destination remains. |

**Audit logging.** Enable at least the command and query diagnostic log
categories, send them to a restricted destination and agree retention. Alert on
role changes and destructive or export commands. Whether these logs capture
every such action, and whether another audit source is needed, is unverified
(DX-OPEN-007).

Query and command logs contain query text
([monitoring](https://learn.microsoft.com/azure/data-explorer/monitor-data-explorer)).
Treat the log destination as holding data that may be sensitive and restrict
access to it. Residual-risk acceptance and risk owners are unverified.

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable for Data Explorer. | Engineering and architecture owners to define and verify one. |

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | DX-D3 | Zone and multi-region options add cost; interruption, backfill and rebuild untested. |
| Security | DX-D2 | Private access and outbound restriction add DNS and integration work; negative tests missing. |
| Cost Optimization | DX-D4 | Headroom, retention and always-on clusters raise spend; auto-stop affects availability. |
| Operational Excellence | DX-D3, DX-D4 | Alert ownership and runbooks missing. |
| Performance Efficiency | DX-D1, DX-D4 | No benchmark; streaming reduces hot cache space. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Monitoring.** Diagnostic logs are disabled by default; enable the audit
categories above and the others needed. Ingestion logs do not cover streaming ingestion, direct ingestion to the
cluster URI, ingestion from query or `.set-or-append` commands
([monitoring](https://learn.microsoft.com/azure/data-explorer/monitor-data-explorer)).
Alert on `KeepAlive`, which indicates the cluster responds to queries, and on
`EventsDropped`, which counts events a data connection drops permanently. Use
the cache utilisation factor metric; `CacheUtilization` is deprecated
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
| Onboard | Create database, roles, retention and data connection. | Supply schema, volume, classification and recovery needs; test ingestion and queries. |
| Operate | Monitor health, capacity, ingestion failures and cost; restart stopped clusters. | Monitor source delivery and own queries. |
| Change | Review retention, SKU and plan output for data loss or replacement. | Test schema and client compatibility, replay and rollback. |
| Offboard | Revoke access; remove data connections and data only with authorisation. | Data owner authorises export, retention and disposal. |

## Deployment and guardrails

Microsoft Learn lists an Azure Verified Module for Terraform,
[Kusto Clusters](https://learn.microsoft.com/azure/templates/microsoft.kusto/2023-05-02/clusters),
and links the `azurerm_kusto_cluster` and `azurerm_kusto_database` resources
([automated deployment](https://learn.microsoft.com/azure/data-explorer/automated-deploy-overview)).
This repository does not implement or test either. Check which resource types
the module really creates before writing policy checks.

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002; [GR-001](../../guardrails/GR-001-network-isolation.md) | No Data Explorer Checkov, OPA or Azure Policy control established; assignment not evidenced. | Network and policy |
| S-REQ-002; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Same gap. | Security and engineering |
| S-REQ-004; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

## Promotion gates and acceptance

The gates in the [shared baseline](selection-platform-common.md) apply. Design,
architecture approval, deployable and environment verification are all open,
with no reviewer acceptance.

## Validation checklist

- [ ] Agree requirements, measurable targets, contract and owners.
- [ ] Review boundaries, threat model and residual risk.
- [ ] Confirm region, zone, SKU and feature support with current sources.
- [ ] Test private DNS, denied access, tenant restrictions and older TLS.
- [ ] Prove the outbound path to each private source and test a denied export.
- [ ] Confirm query and command logs arrive and destructive-command alerts fire.
- [ ] Test ingestion failure and latency alerts.
- [ ] Test ingestion interruption, backfill and a timed rebuild from an empty
      cluster, including client repointing.
- [ ] Establish pattern, module and guardrail evidence.
- [ ] Record separate gate acceptances.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| DX-OPEN-001 | Verify ingestion, replay, recovery and privacy. Resolve the source conflict on the default batch item count: the ingestion overview gives 1000 and the batching policy article gives 500. | Platform and source owners |
| DX-OPEN-002 | Establish deployment and controls, including module version, inputs and maturity, and built-in Azure Policy definitions. | Engineering and policy owners |
| DX-OPEN-003 | Resolve the conflict between the reliability guide and the deletion article on cluster recovery. | Platform and evidence verifier |
| DX-OPEN-004 | Verify SLA percentage, prices, reservation options, optimized autoscale limits, older compute SKU retirement dates and any other retirements; no complete retirement list was checked. | Platform and evidence verifier |
| DX-OPEN-005 | Verify outbound private connectivity to each source (including managed private endpoints), restricted outbound access, callout limits and the minimum TLS version. | Network, security and evidence verifier |
| DX-OPEN-006 | Assess continuous export and standby-cluster options, and verify what recoverability and table-drop undo cover. | Platform and data owners |
| DX-OPEN-007 | Verify resource lock scope, audit log coverage, and customer-managed key permissions, rotation and loss behaviour. | Security and evidence verifier |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [Analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
- [ADR catalogue](../../adrs/README.md) and [data patterns](../../patterns/data/README.md)
- DX-SRC-001 — [Azure Data Explorer overview](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview)

Product statements rest on the Microsoft Learn pages linked beside them. No
Azure deployment, test or independent review is evidenced.
