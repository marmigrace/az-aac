---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Microsoft Fabric platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.3. Analytics **exception candidate**, not an approved Azure default |
| Domain | SaaS analytics and data. Dependencies on tenant governance, identity, networking and management |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

## Business need and platform outcome

This is a design for a shared Microsoft Fabric platform for data engineers and
analysts. Fabric is a software as a service (SaaS) analytics platform. It
covers ingestion, transformation, real-time stream processing, analytics and
reporting ([Fabric overview][overview]).

The platform is not an application, a report or a complete data estate. The
selection request in the [shared baseline](selection-platform-common.md) is the
only source of need. No business case, estate baseline, target or approval
evidence has been supplied.

## Applicability and boundaries

Evaluate Fabric when you want consolidated SaaS analytics. You must also accept
tenant-level controls in place of some Azure resource controls. Compare the
options in the
[analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md).

Consumers supply data classification, sources, residency needs, workspace needs,
licences and capacity profile. Region, naming, tag values and recovery targets
are inputs the adopting organisation supplies.

### Start here

Fabric is an **exception candidate**. It is outside the default choices in the
analytics selection guide, which sends this need to an architecture review.

1. Ask for that architecture review. A risk owner must accept the exception.
   The named approver is unverified. It worked if the scope, risk, controls,
   approver and expiry are recorded.
2. Until then, evaluate in non-production with no real or sensitive data. This
   is a recommendation. A trial capacity cannot prove
   [outbound protection, tenant private link or trusted workspace access](#access-and-network-options).
3. Read [Read before designing](#read-before-designing).
4. Set [tenant settings](#sharing-publishing-and-export), including the Copilot
   setting that changes on 8 December 2026.
5. Choose the region, capacity size and [recovery settings](#protection-and-recovery).
6. Choose the [network position](#network-starting-position) before you design
   workspaces, because some items block network controls.
7. Create the capacity and workspaces with
   [deletion protection](#deployment-and-guardrails).
8. Run the [validation checklist](#validation-checklist).

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Teams use workspaces, items and Fabric APIs. Supported experiences and API versions TBD. | Platform and consumer roles. Agreement unverified. |
| Variants and prerequisites | F capacity size, workspace controls and network options. Tenant settings and licences are prerequisites. | Platform and tenant administrators. |
| Expectations | Availability, support hours, recovery point objective (RPO), recovery time objective (RTO), retention and charge allocation are unagreed. | Service and business owners. |
| Responsibilities | Platform and tenant administrators govern the tenant, capacities and workspaces. Consumers own data, semantic models, reports and code. | Provider and enterprise split unverified. |

## Read before designing

These points can lose data, block access, add cost or be hard to reverse.

### Terms

| Term | Meaning here |
| --- | --- |
| Capacity, F SKU | Compute bought through Azure. The F SKU is its size. |
| Capacity unit (CU) | The measure of a capacity's compute power ([throttling][throttle]). |
| Workspace | A container for items, with its own roles and settings. |
| Item | One thing in a workspace, such as a lakehouse, warehouse, notebook or report. |
| OneLake | The data store built into Fabric. |
| Lakehouse | An item that holds files and tables in OneLake. |
| Semantic model | The data model that Power BI reports query. |
| Smoothing | Fabric spreads the CU cost of an operation over future time ([throttling][throttle]). |
| Carried-forward usage | Usage above the capacity size that later idle capacity must pay off ([throttling][throttle]). |

### Deletion and data loss

- **Workspaces.** A deleted workspace is permanently removed, with its
  contents, after its retention period ([retention and recovery][retention]).
  Collaborative workspaces default to seven days, with a range of 7 to 90. My
  workspace is fixed at 30 days.
- **Shorter retention.** Reducing the period also applies to workspaces already
  deleted. It can make one eligible for immediate permanent deletion
  ([retention and recovery][retention]).
- **Items.** Item recovery covers only [listed item types][retention]. Fabric
  irreversibly deletes the others. Reports, semantic models, eventhouses, KQL
  (Kusto Query Language) databases, eventstreams and Dataflow Gen2 are not
  listed. Give each unsupported type another recovery method.
- **Item recovery setting.** It is on by default, with three days, for new
  tenants and tenants that never set it ([retention and recovery][retention]).
  Explicit settings are kept. A tenant that turned it off stays off, and deleted
  items are then not retained ([item recovery][item]). Check your tenant now. A
  deletion found after a weekend can already be permanent at three days.
- **SQL databases.** Fabric lists recovery of a deleted SQL database item in
  a retained workspace as [preview][retention]. The [SQL backup guide][sql-backup]
  warns that deleting the workspace loses its databases. Keep an independent
  recovery copy and rehearse both cases separately (FB-OPEN-014).
- **OneLake files.** Soft delete keeps deleted files for seven days by default.
  Workspace admins can turn it off or change the period
  ([OneLake recovery][onelake-dr]).
- **Capacities.** Deleting a capacity soft deletes the non-Power BI items in its
  workspaces. They cannot be opened or used. To restore them, reassign the
  workspaces to a capacity in the same region within seven days (paid) or 14
  days (trial) ([capacity settings][capacity]). The new capacity cannot be Power
  BI Embedded. Treat a missed window as permanent loss. What happens after it,
  and to Power BI items, is unverified. A Terraform destroy or replacement of
  the capacity is a deletion. See [Deployment](#deployment-and-guardrails).
- **Warehouses.** Dropping a warehouse does not create a restore point first
  ([warehouse restore][wh-restore]).

### Region, recovery and access

- Fabric items cannot move between regions. Remove them before moving a
  workspace to a capacity in another region
  ([capacity reassignment][reassign]). Choose the region early.
- A capacity region does not hold all data. Some stays in the tenant home region
  ([reliability][reliability]). Check residency before onboarding.
- After a regional failover, notebooks, machine learning (ML) models and
  experiments cannot be opened. Their code is not saved, and ML model and
  experiment metadata is also not saved ([reliability][reliability]).
- Do not treat cross-region replication as service recovery. Rebuilding is a
  customer task. See [Regional recovery](#regional-recovery).
- Revoking a customer-managed key blocks access to the encrypted data within an
  hour ([customer-managed keys][cmk]).
- Restricting public access to a workspace without creating a private link makes
  it unreachable from all networks ([workspace private links][ws-pl]).

### Cost

- Capacity overage is enabled by default on a new Fabric capacity. It bills
  excess usage at three times the pay-as-you-go rate
  ([capacity overage][overage]). Decide its setting when you create the
  capacity.

### Retirements

- Spark Runtime 1.3 entered long term support on 1 October 2026, with support
  through March 2027. Spark jobs in environments on an unsupported runtime
  cannot run ([runtime lifecycle][spark]). Plan the upgrade now. Runtime 2.0
  (Apache Spark 4.1) is the current generally available (GA) runtime, supported
  to 31 August 2028. Test compatibility first (FB-OPEN-010).
- Standalone Power BI Copilot and App Copilot retire on 15 January 2027
  ([Copilot transition][copilot]). Copilot in the report pane is not part of
  this retirement.
- **Default change on 8 December 2026.** Microsoft Copilot in Power BI and
  Fabric (**preview**) becomes on by default. The standalone Copilot setting
  becomes off by default ([Copilot transition][copilot]). With a premium Copilot
  licence, a user can combine Fabric data with Microsoft 365 email, meetings,
  chats and documents. Review this
  [path](#sharing-publishing-and-export) now.
- New Power BI P SKUs are no longer sold, and existing ones end with their
  agreement term ([P SKU migration][psku]). An expired, unmigrated capacity is
  throttled from day 31. From day 91 all operations are rejected. Data is
  retained but inaccessible until workspaces move to an F SKU or the capacity is
  deleted ([P SKU migration][psku]). Follow the [workspace migration procedure](https://learn.microsoft.com/power-bi/support/premium-migration-how-to) when moving from Power BI Premium to Fabric.

## Requirements and traceability

These are design requirements that refine the
[shared baseline](selection-platform-common.md). They are not approved
enterprise obligations.

| ID | Requirement and source | Response | Acceptance and validation |
| --- | --- | --- | --- |
| FB-REQ-001 | Define consumers, experiences and boundary (S-REQ-001). | FB-D1 | Support matrix agreed and tested. No evidence. |
| FB-REQ-002 | Define access, network and encryption boundaries (S-REQ-002, GR-001, GR-002). | FB-D2, FB-D6, FB-D7, FB-D8 | Allowed and denied access tested. No evidence. |
| FB-REQ-003 | Recover data and artefacts from deletion and region loss (S-REQ-003). | FB-D3 | RPO, RTO and restore exercise. No evidence. |
| FB-REQ-004 | Size capacity and attribute cost (S-REQ-004, GR-003). | FB-D4 | Load profile and allocation. No evidence. |
| FB-REQ-005 | Operate, monitor and manage consumer lifecycle (S-REQ-005). | FB-D4, FB-D5 | Runbooks and alerts. No evidence. |
| FB-REQ-006 | Trace implementation and controls before promotion (S-REQ-006). | [Deployment](#deployment-and-guardrails) | Candidate operating pattern (`fabric-standard.md`), resource standard (`fabric.yaml`) and runbook (`fabric-operations.md`) exist (untested). No Terraform module or automated controls exist (`deployable: false`). |

FB-D records below are local recommendations, not architecture decision records
(ADRs).

## Platform architecture

### Topology and flows

[Editable source](../../diagrams/fabric-platform-logical.mmd). Recommended
logical view, version 0.3, 2026-12-08. The view separates access to the
workspace from access to its data sources. Test both paths before onboarding.

```mermaid
flowchart LR
  users["engineers, analysts and report consumers"]
  admins["tenant and platform administrators"]
  pipeline["deployment pipeline and Git repository"]
  entra["Microsoft Entra ID"]
  sources["data sources"]
  subgraph client["client virtual network"]
    pe["private endpoint and private DNS"]
  end
  subgraph tenant["Trust boundary: Microsoft Fabric tenant (SaaS)"]
    subgraph ws["workspace per data product and environment"]
      items["items such as lakehouse, warehouse and reports"]
      onelake["OneLake data"]
    end
    egress["outbound access protection with approved exceptions"]
  end
  gateway["Where needed: virtual network data gateway"]
  capacity["F capacity in an Azure subscription"]
  logs["activity log export and alerting"]

  users -->|"sign in and use"| pe
  admins -->|"tenant and workspace settings"| pe
  pipeline -->|"item definitions, path unverified"| pe
  pe -->|"private link"| tenant
  admins -->|"manage capacity"| capacity
  entra -.->|"authentication"| tenant
  items -->|"outbound requests"| egress
  egress -->|"Approved access"| sources
  egress -->|"approved gateway connections"| gateway
  gateway -->|"Read data"| sources
  items -->|"read and write"| onelake
  capacity -.->|"compute for assigned workspaces"| ws
  tenant -.->|"activity and capacity signals"| logs
```

Text view:

- Users, administrators and the deployment pipeline reach the Fabric tenant
  through a private endpoint with private DNS. The pipeline's network path is
  unverified (FB-OPEN-013).
- Microsoft Entra ID authenticates them.
- Workspaces hold items and data and are assigned to an F capacity.
- Outbound requests pass outbound access protection to approved sources,
  directly or through a virtual network data gateway. Sources have their own
  owners and controls.
- Capacity sharing is not workspace or data isolation.

### Components and interfaces

| Block | Product behaviour to design for | Requirements |
| --- | --- | --- |
| F capacity | Bought through Azure, billed per second, with an optional yearly reservation ([licences][licences]). Capacity unit quota limits each subscription in each region ([quotas][quotas]). | FB-REQ-004 |
| Workspace | Holds up to 1,000 Fabric and Power BI items ([workspaces][workspaces]). | FB-REQ-001 |
| Report access | F SKUs below F64 need each user viewing Power BI content to hold a Pro, Premium Per User or individual trial licence ([licences][licences]). | FB-REQ-004 |
| Identity | Microsoft Entra ID authenticates users and service principals ([security fundamentals][security]). | FB-REQ-002 |
| Zone resilience | Fabric distributes resources across availability zones without customer configuration ([reliability][reliability]). Verify support in the chosen region. | FB-REQ-003 |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies the subscription and region for capacity. | Quota and residency unverified. |
| Identity | Identity team supplies groups and conditional access. Platform assigns roles. | Reviews and emergency access unverified. |
| Networking | Network team provides private paths, DNS and gateways where chosen. | Option compatibility untested. |
| Governance | Tenant administrators own tenant settings. Governance owns exceptions. | Settings baseline unverified. |
| Monitoring | The Capacity Metrics app monitors capacity consumption but cannot raise alerts. Use capacity events for alerting ([metrics app][metrics]). Activity logs keep 30 days, so export them for longer history ([operational excellence][waf-ops]). | Export and alert routing not designed. |

Recommended audit minimum:

- Name an owner for the audit log export.
- Keep it in a restricted destination, for a retention period the adopter sets.
- Alert on changes to tenant settings, workspace role grants, public access and
  keys, and on capacity deletion. Which signals support each alert is
  unverified.

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| FB-D1 | FB-REQ-001 | Evaluate SaaS integration against separately selected analytics services. Consolidation may simplify administration but increases coupling and migration effort. | Recommended. Data architect, authority unverified. |
| FB-D2 | FB-REQ-002 | Use workspaces as the main access boundary, with a workspace per data product and environment. Use separate workspaces where editors must not see each other's data. Promote definitions from non-production to production through Git, and move data separately. Keep production capacity apart from non-production where contention matters (FB-D4). More workspaces mean more roles, settings and promotion work. Do not assume Azure Policy reaches SaaS objects. | Recommended. Tenant and security owners unverified. |
| FB-D3 | FB-REQ-003 | List recovery needs per item type. Keep definitions and code in Git, and keep a way to rebuild or copy data. Keep item recovery and OneLake soft delete on, and remember item recovery skips unsupported types. Set both, and workspace retention, from the agreed time to detect a deletion (adopter input). Turn on disaster recovery for capacities whose data needs it, after checking its price (unverified here). Plan [regional recovery](#regional-recovery) separately. | Recommended. Data and service owners unverified. |
| FB-D4 | FB-REQ-004, 005 | Share capacity where workloads tolerate contention. Separate capacity for critical or noisy workloads. Separation should limit contention between workloads but may raise idle cost. Test this. | Recommended. Platform and finance unverified. |
| FB-D5 | FB-REQ-005, 006 | Create the capacity and workspaces as code, with named owners, [deletion protection](#deployment-and-guardrails) and a runtime upgrade routine. Run deployments from a network that can reach restricted workspaces (FB-OPEN-013). | Recommended. Engineering and operations unverified. |
| FB-D6 | FB-REQ-002 | Start with [private inbound access and controlled outbound](#network-starting-position). Any variant that leaves public access on needs a GR-001 exception. Private access removes some features and adds network dependencies. | Recommended. Security and network owners unverified. |
| FB-D7 | FB-REQ-002 | Start with [sharing, publishing and export](#sharing-publishing-and-export) off, and open each path only to named groups for a recorded need. This limits self-service. | Recommended. Tenant and data owners unverified. |
| FB-D8 | FB-REQ-002 | For connections to sources and gateways, use a workspace identity, managed identity or other Entra identity where support is verified. Otherwise apply the GR-002 fallback: least privilege, approved secret store, restricted connection sharing, named owner, rotation and monitoring. Keep secrets out of notebooks, pipeline and item definitions and Git. Scan the repository for secrets. | Recommended. Security and data owners unverified. |

### Network starting position

| Direction | Recommended start | Conditions for a variant |
| --- | --- | --- |
| Inbound | Tenant or workspace private link, with public access blocked for in-scope workspaces. Create and test the private link before restricting public access. | If public access stays on, including with IP firewall rules, record a GR-001 exception: reason, Conditional Access and other compensating controls, accountable approver and review or expiry date. |
| Outbound | Outbound access protection on, with an approved list of exceptions. | Where the capacity type or an item does not support it, record the gap, other egress controls, approver and expiry. |
| Conditional Access | Apply in every variant. | It does not replace private access, and it does not end existing sessions on a location change (see below). |

**This start departs from Microsoft guidance.** For most workspaces, Microsoft
advises keeping public endpoints with Conditional Access as the main inbound
control. It advises private link or IP firewall rules only where network
isolation is required ([federated access][federated]). This design starts
private because [GR-001](../../standards/all-resources/GR-001-network-isolation.md)
makes private access the default. The trade-off is lost features and more
network work.

**Outbound protection is all or nothing for a workspace.** Admins cannot enable
it while the workspace holds an unsupported item, and cannot add one afterwards.
Power BI items other than semantic models, interactive reports and paginated
reports are unsupported ([outbound protection][oap]). Check the supported item list during
workspace design, and put unsupported items in a separate workspace. That
workspace has no outbound protection, so record the gap. Outbound protection
also blocks Git integration until an admin allows it ([CI/CD security][cicd-sec]).

Choose the inbound option:

| Option | Pick when | Limits to check first | Who enables it |
| --- | --- | --- | --- |
| Workspace private link | Only some workspaces must refuse public access. | Public access cannot be restricted on a workspace with unsupported items, including semantic models. Deployment pipelines and item sharing do not work ([workspace link support][ws-support]). | A Fabric admin enables the tenant setting. A workspace admin with Azure permissions does the rest ([workspace link setup][ws-setup]). |
| Tenant private link | The whole tenant must use private inbound paths and accepts the limits. | See [Access and network options](#access-and-network-options). It affects every workspace. | A Fabric administrator with Azure permissions ([tenant link setup][pl-setup]). |
| Workspace IP firewall rules (variant) | Clients have stable public IP addresses and private routing is not required. | Leaves a public endpoint, so it needs a GR-001 exception. Does not support Power BI and Copilot experiences or OneLake security ([IP firewall][ipfw]). | Workspace admin. |

Before you restrict public access:

1. Name the owner of the private DNS zone. Check the
   [GR-001 `NXDOMAIN` caution](../../standards/all-resources/GR-001-network-isolation.md#required-controls):
   a private zone can break name resolution for other clients.
2. Create the private endpoint and DNS records
   ([tenant steps][pl-setup], [workspace steps][ws-setup]).
3. From each client network, run `nslookup` on the Fabric name in those steps.
   It worked if the name resolves to a private IP address.
4. Test sign-in, deployment, Git and data connections. It worked if each
   succeeds on the private path.
5. Write down how to restore access, then restrict public access. For a
   workspace, an admin can change the inbound rule with the communication policy
   API ([workspace private links][ws-pl]). Tenant restrictions still apply to
   that API ([workspace link support][ws-support]). Recovery from a failed
   tenant link or DNS is unverified (FB-OPEN-013).
6. Test from outside. It worked if the connection is refused.

### Access and network options

| Control | Product behaviour | Design note |
| --- | --- | --- |
| Workspace roles | Admins, Members and Contributors read and write all data in a workspace. OneLake security roles do not restrict them ([OneLake security][onelake-sec]). | Grant these roles sparingly. Use Viewer paths for consumers and test them. |
| Service principals | Can hold workspace roles ([roles][roles]). To call public APIs, a principal must be in an allowed security group ([developer settings][dev]). | Use dedicated groups. |
| Conditional access | Fabric does not support continuous access evaluation, so a network location change does not re-evaluate existing tokens ([federated access][federated]). | Do not rely on location policy to end sessions. |
| Private endpoints | Protect inbound traffic only, not connections from Fabric to external sources ([private links][pl]). | Design outbound paths separately. |
| Tenant Private Link | On-premises data gateways are not supported. Virtual network data gateways work. Spark starter pools are disabled once the managed virtual network exists ([private links][pl]). | Test gateways and Spark start time first. |
| Tenant Private Link, other breakage | Pipelines cannot copy data to or from a Warehouse. Copilot, the Capacity Metrics app and trial capacity are not supported ([private links][pl]). | Check monitoring and pipeline designs. |
| Tenant public access blocked | Mirrored database types not listed as supported pause and cannot start. Email subscriptions are not supported ([private links][pl]). | Check each mirrored source. |
| Outbound access protection | Blocks all outbound connections from a workspace until exceptions exist. Supports only Fabric SKUs, not trials or other capacity types ([outbound protection][oap]). | Inventory connections before enabling. |
| Trusted workspace access | Reaching firewall-enabled storage this way needs a purchased F SKU ([workspace identity][identity]). | Trial capacity cannot prove the path. |
| Encryption | Data stores are encrypted at rest with Microsoft-managed keys by default. Inbound traffic requires TLS (Transport Layer Security) 1.2 or later and negotiates TLS 1.3 where possible ([security fundamentals][security]). | Outbound minimum TLS is unresolved. That page is reported to require TLS 1.2 or later. A OneLake security page is reported to say outbound calls might fall back to TLS 1.0 (unverified, FB-OPEN-005). Require each source to refuse TLS below 1.2 (GR-002). |
| Customer-managed keys | Cannot be enabled on a workspace containing unsupported items ([customer-managed keys][cmk]). | Use only where a documented requirement calls for it (GR-002). |

### Sharing, publishing and export

Decide these data exit paths. The positions are recommendations, not product
defaults. Only two setting names are verified: **Publish to web**
([export and sharing settings][export]) and the Copilot setting
([Copilot][copilot]). The other setting names are unverified here. Setting
scopes and product defaults are also unverified, except the Copilot default
(FB-OPEN-009).

| Path | Recommended start |
| --- | --- |
| Anonymous publishing to the public web (**Publish to web**) | Off. |
| Item sharing and sharing links | Named groups only. Check whether sharing grants access outside workspace roles. |
| Guest access and external data sharing | Off, or named groups for a recorded need. |
| Export and download of data and reports | Off, or named groups. |
| External applications reading OneLake | Off, or approved applications only. |
| **Users can access Microsoft Copilot available in Power BI and Fabric** (preview, [on by default from 8 December 2026][copilot]) | Off, or named groups. Check residency first. Chat data answering for tenants outside the United States or European Union also needs data processing outside the capacity's geography ([Copilot][copilot]). |
| Data classification and loss prevention | Label data by the adopter's scheme and decide which loss prevention controls apply. Support per item type unverified. |

Tenant administrators own these settings. For each, record the approved groups
and test that other users are denied. Alert on changes and use where audit
signals allow.

### Protection and recovery

| Data or artefact | Product behaviour | Recommended addition |
| --- | --- | --- |
| OneLake data, region loss | The disaster recovery capacity setting does not cover data outside OneLake, and cannot be changed again for 30 days ([reliability][reliability]). Replication is unavailable where there is no Fabric-capable paired region ([reliability][reliability]). | Record the setting and its owner for each capacity. |
| Power BI | Business continuity and disaster recovery for Power BI is supported whether the capacity switch is on or off ([reliability][reliability]). It is included by default only where the region pair supports Power BI. | Do not read this as covering other item types. |
| Secondary region and failover | The secondary region follows Azure pairing and cannot be changed. Replication is asynchronous and file level, so failover can lose data and leave files inconsistent ([OneLake recovery][onelake-dr]). Microsoft initiates failover, and the portal is unavailable until it finishes ([reliability][reliability]). | Check residency of the pair. Plan reconciliation. |
| KQL databases and query sets | Data is outside OneLake and needs a separate recovery approach ([reliability][reliability]). | Design and test it per workload. |
| Warehouse | System restore points every eight hours while active and capacity is not paused. Eight-hour RPO ([warehouse restore][wh-restore]). Data history 30 days by default, 1 to 120 days ([data retention][wh-retention]). | Take a restore point before risky changes. |
| SQL database | [Point-in-time restore](https://learn.microsoft.com/fabric/database/sql/restore) creates a new database in the same workspace. The [backup window][sql-backup] defaults to seven days and supports up to 35. Backups stay in one region. | Keep the source database live until restore completes. Deleting it cancels the restore. Validate the recovered data and redirect clients to the new database. |
| Recovered items | Shared item permissions are not restored. A Git sync can re-create a soft-deleted item without its data ([retention and recovery][retention]). | Recover from the recycle bin before syncing. Share again. |
| Definitions and code | Git integration covers [supported items][git]. Unsupported items are ignored and cannot be committed or updated. Some supported items are in preview. Lakehouse tables and files are not versioned in Git ([lakehouse Git][lh-git]). | Commit often. Protect data separately. |

### Regional recovery

Microsoft starts the failover, which typically takes less than one hour. You
must then rebuild to restore service ([reliability][reliability]). After
failover:

| What | State ([reliability][reliability]) |
| --- | --- |
| Fabric portal and Power BI | Read-only. No creating, changing, refreshing or publishing. |
| Lakehouse, warehouse | Cannot be opened. Files are reachable through OneLake APIs or tools. |
| Spark job definition | Cannot be opened. Code files are reachable through OneLake. |
| Notebook, ML model, experiment | Cannot be opened. Content is not saved. |
| Dataflow Gen2, pipeline, eventstream | Cannot be opened. |
| KQL database and query set | Cannot be accessed. |

The recovery owner and RTO are adopter inputs. Recommended runbook, to complete
and test per item type:

1. Decide who declares the disaster and starts customer recovery.
2. Create a capacity in another suitable region. Check residency and quota.
   Microsoft suggests a region outside your primary geography
   ([reliability][reliability]).
3. Create workspaces, roles, network controls and connections.
4. Create and restore items by following the
   [experience-specific guidance][dr-exp]. Restore definitions from Git, and
   list item types Git does not cover.
5. Copy or rebuild data, then reconcile it.
6. Repoint clients, pipelines and gateways.
7. Plan failback.

### Capacity behaviour and cost

Throttling means Fabric delays or rejects new operations because future capacity
is already used up. It applies when future usage exceeds 100% of the period
([compute metrics][throttle-metrics]). Running operations are not throttled
([throttling][throttle]).

| Future capacity already used | What users see ([throttling][throttle]) | What to do |
| --- | --- | --- |
| Up to 10 minutes | No throttling. | Watch. |
| Over 10 minutes, up to 60 minutes | New interactive operations are delayed 20 seconds. | Defer background jobs. |
| Over 60 minutes, up to 24 hours | New interactive operations are rejected. Background operations can still run. | Use a response below. |
| Over 24 hours | All new requests are rejected. | Use a response below. |

Some workloads differ. For example, Real-Time Intelligence skips the 20-second
delay stage ([throttling][throttle]). Throttling continues until unused capacity
pays off carried-forward usage ([throttling][throttle]).

Costs to plan for:

- Pausing a capacity adds remaining overage and smoothed usage to the Azure bill
  ([pause and resume][pause]). A paused capacity rejects all OneLake
  transactions and stored data is still billed ([OneLake consumption][consume]).
- OneLake storage is billed per GB, separately from capacity units
  ([OneLake consumption][consume]). A reservation covers capacity usage only,
  not storage or networking ([reservations][reservation]).
- Include per-user licences when comparing sizes below F64 with larger ones.
- Disaster recovery adds billed storage and operations
  ([reliability][reliability]). Soft-deleted data is billed at the same rate as
  active data ([OneLake consumption][consume]). Amounts depend on your data
  (FB-OPEN-003).
- Private endpoints, DNS, gateways and log export may add charges (unverified).
- Set an Azure budget alert for capacity spend. The budget is an adopter input.

Name in advance who may authorise a scale-up, pause or overage threshold.

| Response to throttling | Effect to weigh |
| --- | --- |
| Stop or defer non-urgent background jobs | Delays consumer work. Carried-forward usage still has to be paid off. |
| Scale the capacity up | Raises spend while scaled. Test how quickly it relieves throttling. |
| Pause and resume | Ends throttling immediately ([pause and resume][pause]). Bills the remaining usage, and the capacity is unavailable while paused. |
| Move workspaces to another capacity | Needs spare capacity. Region moves are restricted. |
| Capacity overage | Costs three times the pay-as-you-go rate. Its 24-hour threshold is not a hard spending cap and uses quota. Turning it on during throttling bills all carried-forward usage ([capacity overage][overage]). |
| Surge protection | Rejects new background operations earlier to protect interactive users. Not for F0 ([surge protection][surge]). Set before an incident. |

Autoscale is not available for Fabric capacities
([capacity settings][capacity]). To prevent recurrence, alert on capacity
events, schedule heavy jobs apart and separate noisy workloads (FB-D4).

## Security and threat model

Assets include data, items and code, credentials, keys, tenant settings and
logs. Trust boundaries are user-to-tenant, administrator-to-settings,
workspace-to-workspace, Fabric-to-source and tenant-to-external recipient. A
formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| FB-T1: cross-workspace disclosure or excessive administration | FB-REQ-002, GR-001, GR-002 | FB-D2, group-based roles and access review. Tenant and security owners. | Isolation tests absent. Privileged roles retain broad access. |
| FB-T2: deletion or unrecoverable items | FB-REQ-003 | FB-D3 and capacity deletion protection. Data and platform owners. | Restore tests absent. Item types without a verified method remain exposed. |
| FB-T3: data leaves through outbound connections | FB-REQ-002, GR-001 | FB-D6, FB-D8 and approved connections. Security owner. | Path tests absent. |
| FB-T4: capacity exhaustion affects consumers | FB-REQ-004 | FB-D4, capacity events, throttling response and workload ownership. Platform. | Load tests absent. Contention remains on shared capacity. |
| FB-T5: disclosure through sharing, publishing, export or external access | FB-REQ-002, GR-001 | FB-D7, access review and audit alerts. Tenant and data owners. | Denied-access tests absent. Approved users can still copy data they can read. |

## Pattern selection

The [Fabric operating pattern](../../patterns/data/fabric-standard.md), [standard](../../standards/fabric.md) and [runbook](../../runbooks/fabric-operations.md) exist as guidance.
The pattern is an operating design, not a Terraform deployment.
Its checks require owner evidence before the exception candidate can be adopted.

## Well-Architected Framework and evidence

Platform assessment only, not certification
([WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars)). WAF
is the Azure Well-Architected Framework.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | FB-REQ-003, FB-D3 | Cross-region replication can still lose data. Its price, RPO, RTO and service level agreement (SLA) are unverified. |
| Security | FB-REQ-002, FB-D2/D6/D7/D8 | Stronger network isolation and sharing limits remove some features. Tests missing. |
| Cost Optimization | FB-REQ-004, FB-D4 | Pausing may reduce compute spend but rejects OneLake transactions. Prices unverified. |
| Operational Excellence | FB-REQ-005/006, FB-D5 | Export logs, alert on capacity events and track runtimes. The [runbook](../../runbooks/fabric-operations.md) is untested. |
| Performance Efficiency | FB-REQ-004, FB-D4 | Benchmark workload mix and throttling on a chosen size. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Check tenant settings, licences, residency, capacity and workspace design. | Supply classification, sources, users, sharing needs and recovery needs. | Intake unverified. |
| Operations | Watch capacity, access, sharing, runtimes, retirements and cost. | Own data, pipelines, reports and application alerts. | Support and escalation missing. |
| Change and migrate | Stage changes through Git and test environments. | Test compatibility. Move data separately. | No migration or rollback plan. |
| Exceptions | Record the Fabric exception, scope, risk, controls, approver and expiry. | Risk owner accepts. | No approval evidenced. |
| Offboarding | Export or dispose of data before removing items, workspace or capacity. | Data owner authorises deletion. | Procedure unverified. |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify tenant and workspace identities, sharing grants and connection secrets. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify audit events, item-specific recovery and OneLake copies. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify item support, reviewed tenant changes and settings drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

An Azure Verified Module for Terraform exists for Fabric capacity, and the AzAPI
provider can declare `Microsoft.Fabric/capacities`
([template reference][tmpl]). Terraform can also create the capacity with
`azurerm_fabric_capacity` and workspaces with the separate Fabric provider. The
two providers use different capacity ID formats
([CI/CD best practices][cicd]). Prefer the verified module at an exact version.
This repository has no Fabric module, root or tested composition.

Protect production capacities and workspaces. These are recommendations:

- Review every plan for capacity or workspace deletion or replacement before
  apply.
- Put a `CanNotDelete` lock on the capacity and restrict who can delete it or
  remove the lock. An Azure resource lock does not protect workspaces or items.
- Set `prevent_destroy` on capacity and workspace resources declared in this
  code. It cannot be added from outside a module, so with a verified module
  rely on the lock and plan review.
- Alert on capacity deletion and pause.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| FB-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Not found. | Not found. | Not evidenced. | Tenant and workspace network and sharing settings need manual review. |
| FB-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Not found. | Not found. | Not evidenced. | Identity, connection secrets, keys and outbound transport need manual review. |
| FB-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Applies to the taggable capacity resource. Allocate SaaS usage separately. |

Manual review is not an implemented control.

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers |
| --- | --- | --- |
| Design | Sources, exception rationale, contract and gaps reviewed. | Data architect and service owner. |
| Architecture approval | Threat model, residency, trade-offs and ownership accepted. | Architecture, security, engineering, operations. |
| Deployable | Root, versions, control checks and runbooks verified. | Engineering, security, operations. |
| Environment verification | Tenant settings, access, network, sharing and recovery verified. | Environment owner and operators. |

## Validation checklist

Keep the test result, settings export or record as evidence for each item.

- [ ] Confirm exception, region, residency, licences and quota. Pass: each is
  recorded with an approver or owner.
- [ ] Test allowed and denied access with each workspace role. Pass: allowed
  actions work and denied actions fail.
- [ ] Test network controls with the gateways and sources in scope. Pass:
  approved paths work, a connection from outside the private link is refused,
  and an unlisted outbound connection fails.
- [ ] Record each sharing, publishing, export and Copilot setting and test
  denial. Pass: a user outside the approved groups cannot use the path.
- [ ] Check connection credentials and scan Git for secrets. Pass: no secret is
  found and each stored credential has an owner and rotation date.
- [ ] Confirm the capacity lock and plan review. Pass: a test delete of a locked
  non-production capacity is refused, and a reviewer sees planned deletions.
- [ ] Restore each item type in scope, or record that it cannot be restored.
  Pass: restored data and definitions match, within the agreed RTO.
- [ ] Rehearse regional recovery. Pass: the runbook completes within the agreed
  RPO and RTO, and data reconciles.
- [ ] Export activity logs and test capacity and budget alerts. Pass: logs
  arrive and each alert reaches its owner.
- [ ] Check retirements and runtime support dates. Pass: no environment uses a
  runtime without support, and each retirement has an owner.

## Open items

| ID | Gap and action | Owner | Status |
| --- | --- | --- | --- |
| FB-OPEN-001 | Assess the SaaS boundary and control equivalents. | Tenant, data and security owners | Open |
| FB-OPEN-002 | Agree capacity, charge allocation and support model. | Finance and operations | Open |
| FB-OPEN-003 | Verify service SLA and recovery objectives, prices, expected disaster recovery and soft delete consumption, built-in Azure Policy and capacity diagnostics. | Evidence verifier and platform | Open |
| FB-OPEN-004 | Verify backup or export for item types not listed above. | Evidence verifier and data owners | Open |
| FB-OPEN-005 | Resolve the outbound TLS minimum, and record the OneLake security page address and wording. | Evidence verifier and security | Open |
| FB-OPEN-006 | Check whether capacity administrators can be Entra groups. Not confirmed on Microsoft Learn. | Engineering | Open |
| FB-OPEN-007 | Sweep release notes for other retirements. | Platform owner | Open |
| FB-OPEN-008 | Test the documented recovery steps for each item type in scope. | Service owner | Open |
| FB-OPEN-009 | Verify the scope and defaults of sharing, publishing, export, external access and loss prevention settings, and network option support per item type. | Evidence verifier and security | Open |
| FB-OPEN-010 | Test Runtime 2.0 compatibility and upgrade before March 2027. | Platform and data owners | Open |
| FB-OPEN-011 | Choose workspace, item recovery and OneLake retention periods, and set them. | Platform | Open |
| FB-OPEN-012 | Decide capacity overage and surge protection settings, and their cost limit. | Platform and finance | Open |
| FB-OPEN-013 | Decide where the pipeline runner sits, verify deployment and Git under private link, and test how administrators regain access if the link or DNS fails. | Engineering and network | Open |
| FB-OPEN-014 | Test SQL item recovery in a disposable workspace. Separately rehearse recovery from an independent copy after workspace loss. Record the recovered rows, permissions and elapsed time. | Evidence verifier and data owners | Open |

## Related artefacts and sources

[Shared baseline](selection-platform-common.md),
[ADR catalogue](../../standards/decisions/README.md) and
[diagram standard](../../diagrams/README.md). FB-SRC-001 is the
[Fabric overview][overview]. FB-SRC-002 is
[Reliability in Fabric][reliability]. Product statements cite the Microsoft
Learn pages linked below, checked 2026-12-08 and not tested in Azure.
Statements marked unverified have not been checked.

[overview]: https://learn.microsoft.com/fabric/fundamentals/microsoft-fabric-overview
[reliability]: https://learn.microsoft.com/fabric/security/reliability-fabric
[capacity]: https://learn.microsoft.com/fabric/admin/capacity-settings
[cicd]: https://learn.microsoft.com/fabric/fundamentals/understand-best-practices-fabric-cicd
[cmk]: https://learn.microsoft.com/fabric/security/workspace-customer-managed-keys
[consume]: https://learn.microsoft.com/fabric/onelake/onelake-consumption
[copilot]: https://learn.microsoft.com/fabric/iq/connectors/copilot-power-bi-fabric
[dev]: https://learn.microsoft.com/fabric/admin/service-admin-portal-developer
[federated]: https://learn.microsoft.com/azure/architecture/guide/fabric/fabric-secure-federated-access
[git]: https://learn.microsoft.com/fabric/cicd/git-integration/intro-to-git-integration
[identity]: https://learn.microsoft.com/fabric/security/workspace-identity
[item]: https://learn.microsoft.com/fabric/admin/item-recovery
[lh-git]: https://learn.microsoft.com/fabric/data-engineering/lakehouse-git-deployment-pipelines
[licences]: https://learn.microsoft.com/fabric/enterprise/licenses
[metrics]: https://learn.microsoft.com/fabric/enterprise/metrics-app
[oap]: https://learn.microsoft.com/fabric/security/workspace-outbound-access-protection-overview
[onelake-dr]: https://learn.microsoft.com/fabric/onelake/onelake-disaster-recovery
[onelake-sec]: https://learn.microsoft.com/fabric/onelake/security/get-started-security
[pause]: https://learn.microsoft.com/fabric/enterprise/pause-resume
[pl]: https://learn.microsoft.com/fabric/security/security-private-links-overview
[psku]: https://learn.microsoft.com/power-bi/support/premium-migration-overview
[quotas]: https://learn.microsoft.com/fabric/enterprise/fabric-quotas
[reassign]: https://learn.microsoft.com/fabric/admin/portal-workspace-capacity-reassignment
[reservation]: https://learn.microsoft.com/azure/cost-management-billing/reservations/fabric-capacity
[retention]: https://learn.microsoft.com/fabric/admin/retention-recovery
[roles]: https://learn.microsoft.com/fabric/fundamentals/roles-workspaces
[security]: https://learn.microsoft.com/fabric/security/security-fundamentals
[spark]: https://learn.microsoft.com/fabric/data-engineering/lifecycle
[sql-backup]: https://learn.microsoft.com/fabric/database/sql/backup
[throttle]: https://learn.microsoft.com/fabric/enterprise/throttling
[throttle-metrics]: https://learn.microsoft.com/fabric/enterprise/metrics-app-preview-compute-page
[tmpl]: https://learn.microsoft.com/azure/templates/microsoft.fabric/capacities
[waf-ops]: https://learn.microsoft.com/azure/well-architected/microsoft-fabric/operational-excellence
[wh-restore]: https://learn.microsoft.com/fabric/data-warehouse/restore-in-place
[wh-retention]: https://learn.microsoft.com/fabric/data-warehouse/data-retention
[workspaces]: https://learn.microsoft.com/fabric/fundamentals/workspaces
[ws-pl]: https://learn.microsoft.com/fabric/security/security-workspace-level-private-links-overview
[cicd-sec]: https://learn.microsoft.com/fabric/cicd/cicd-security
[dr-exp]: https://learn.microsoft.com/fabric/security/experience-specific-guidance
[export]: https://learn.microsoft.com/fabric/admin/service-admin-portal-export-sharing
[ipfw]: https://learn.microsoft.com/fabric/security/security-workspace-level-firewall-overview
[overage]: https://learn.microsoft.com/fabric/enterprise/capacity-overage-overview
[pl-setup]: https://learn.microsoft.com/fabric/security/security-private-links-use
[surge]: https://learn.microsoft.com/fabric/enterprise/surge-protection
[ws-setup]: https://learn.microsoft.com/fabric/security/security-workspace-level-private-links-set-up
[ws-support]: https://learn.microsoft.com/fabric/security/security-workspace-level-private-links-support
