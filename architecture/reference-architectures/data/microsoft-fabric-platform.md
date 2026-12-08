---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Microsoft Fabric platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.3; analytics **exception candidate**, not an approved Azure default |
| Domain | SaaS analytics and data; dependencies on tenant governance, identity, networking and management |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

A shared software as a service (SaaS) analytics capability is recommended for
data engineers and analysts. Fabric is an analytics platform covering ingestion,
transformation, real-time stream processing, analytics and reporting
([Fabric overview][overview]). The platform is not an application, a report or a
complete data estate. The selection request in the
[shared baseline](selection-platform-common.md) is the only source of need. No
business case, estate baseline, target or approval evidence has been supplied.

## Applicability and boundaries

Evaluate Fabric when consolidated SaaS analytics is wanted and the adopting
organisation accepts tenant-level controls in place of some Azure resource
controls. Compare the options in the
[analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md).
Consumers supply data classification, sources, residency needs, workspace needs,
licences and capacity profile. Region, naming, tag values and recovery targets
are inputs the adopting organisation supplies.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Teams use workspaces, items and Fabric APIs. Supported experiences and API versions TBD. | Platform and consumer roles; agreement unverified. |
| Variants and prerequisites | F capacity size, workspace controls and network options. Tenant settings and licences are prerequisites. | Platform and tenant administrators. |
| Expectations | Availability, support hours, RPO, RTO, retention and charge allocation are unagreed. | Service and business owners. |
| Responsibilities | Platform and tenant administrators govern the tenant, capacities and workspaces. Consumers own data, semantic models, reports and code. | Provider and enterprise split unverified. |

## Read before designing

These points can lose data, block access or are hard to reverse.

- A deleted workspace is permanently removed, with its contents, after its
  retention period ([retention and recovery][retention]). The default and range
  of that period are unverified here; check the tenant's value (FB-OPEN-011).
- Item recovery is on by default with a three-day retention
  ([retention and recovery][retention]). A deletion found after a weekend can
  already be permanent. With it off, deleted items are not retained
  ([item recovery][item]).
- OneLake soft delete keeps deleted files for seven days by default. Workspace
  admins can turn it off or change the period ([OneLake recovery][onelake-dr]).
- Deleting a capacity soft deletes the non-Power BI items in its workspaces.
  After deleting a capacity, reassign its workspaces to a capacity in the same
  region within seven days (paid) or 14 days (trial)
  ([capacity settings][capacity]). A Terraform destroy or replacement of the
  capacity is a deletion; see [Deployment](#deployment-and-guardrails).
- Dropping a warehouse does not create a restore point first
  ([warehouse restore][wh-restore]).
- Fabric items cannot move between regions. Remove them before moving a
  workspace to a capacity in another region
  ([capacity reassignment][reassign]). Choose the region early.
- A capacity region does not hold all data; some stays in the tenant home region
  ([reliability][reliability]). Check residency before onboarding.
- After a regional failover, notebooks, ML models and experiments cannot be
  opened. Their code is not saved, and ML model and experiment metadata is also
  not saved ([reliability][reliability]).
- Do not treat cross-region replication as service recovery. This design has not
  verified that failover restores any workload; see
  [Regional recovery](#regional-recovery).
- Revoking a customer-managed key blocks access to the encrypted data within an
  hour ([customer-managed keys][cmk]).
- Restricting public access to a workspace without creating a private link makes
  it unreachable from all networks ([workspace private links][ws-pl]).

### Retirements

- Spark Runtime 1.3 entered long term support on 1 October 2026, with support
  through March 2027. Spark jobs in environments on an unsupported runtime
  cannot run ([runtime lifecycle][spark]). Plan the upgrade now. The target
  runtime is not chosen here (FB-OPEN-010).
- Standalone Power BI Copilot and App Copilot retire on 15 January 2027
  ([Copilot connector notice][copilot]).
- New Power BI P SKUs are no longer sold, and existing ones end with their
  agreement term ([P SKU migration][psku]). An expired, unmigrated capacity is
  throttled from day 31. From day 91 all operations are rejected; data is
  retained but inaccessible until workspaces move to an F SKU or the capacity is
  deleted ([P SKU migration][psku]).

## Requirements and traceability

These are design requirements that refine the
[shared baseline](selection-platform-common.md). They are not approved
enterprise obligations.

| ID | Requirement and source | Response | Acceptance and validation |
| --- | --- | --- | --- |
| FB-REQ-001 | Define consumers, experiences and boundary (S-REQ-001). | FB-D1 | Support matrix agreed and tested; no evidence. |
| FB-REQ-002 | Define access, network and encryption boundaries (S-REQ-002; GR-001, GR-002). | FB-D2, FB-D6, FB-D7, FB-D8 | Allowed and denied access tested; no evidence. |
| FB-REQ-003 | Recover data and artefacts from deletion and region loss (S-REQ-003). | FB-D3 | RPO, RTO and restore exercise; no evidence. |
| FB-REQ-004 | Size capacity and attribute cost (S-REQ-004; GR-003). | FB-D4 | Load profile and allocation; no evidence. |
| FB-REQ-005 | Operate, monitor and manage consumer lifecycle (S-REQ-005). | FB-D4, FB-D5 | Runbooks and alerts; no evidence. |
| FB-REQ-006 | Trace implementation and controls before promotion (S-REQ-006). | [Deployment](#deployment-and-guardrails) | None exists. |

FB-D records below are local recommendations, not ADRs.

## Platform architecture

### Topology and flows

[Editable source](../../diagrams/fabric-platform-logical.mmd). Recommended
logical view, version 0.2, 2026-12-08; owner TBD. Not rendered or visually
reviewed; generic shapes.

```mermaid
flowchart LR
  users["External: engineers, analysts and report consumers"]
  admins["External: tenant and platform administrators"]
  pipeline["External: deployment pipeline and Git repository"]
  entra["External: Microsoft Entra ID"]
  sources["External: data sources"]
  subgraph tenant["Trust boundary: Microsoft Fabric tenant (SaaS)"]
    subgraph ws["Recommended: workspace per data product and environment"]
      items["Recommended: items such as lakehouse, warehouse and reports"]
      onelake["Recommended: OneLake data"]
    end
  end
  capacity["Recommended: F capacity in an Azure subscription"]
  logs["External: activity log export and alerting"]

  users -->|"sign in and use"| tenant
  admins -->|"tenant and workspace settings"| tenant
  admins -->|"manage capacity"| capacity
  entra -.->|"authentication"| tenant
  items -->|"connect and ingest"| sources
  items -->|"read and write"| onelake
  pipeline -->|"item definitions"| ws
  capacity -.->|"compute for assigned workspaces"| ws
  tenant -.->|"activity and capacity signals"| logs
```

Text view: users and administrators reach the Fabric tenant through Microsoft
Entra ID. Workspaces hold items and data and are assigned to an F capacity.
Items connect outward to sources, which have their own owners and controls.
Capacity sharing is not workspace or data isolation.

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
| Identity | Identity team supplies groups and conditional access; platform assigns roles. | Reviews and emergency access unverified. |
| Networking | Network team provides private paths, DNS and gateways where chosen. | Option compatibility untested. |
| Governance | Tenant administrators own tenant settings; governance owns exceptions. | Settings baseline unverified. |
| Monitoring | Capacity Metrics app monitors capacity consumption but cannot raise alerts; use capacity events for alerting ([metrics app][metrics]). Activity logs keep 30 days, so export them for longer history ([operational excellence][waf-ops]). | Export and alert routing not designed. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| FB-D1 | FB-REQ-001 | Evaluate SaaS integration against separately selected analytics services. Consolidation may simplify administration but increases coupling and migration effort. | Recommended; data architect, authority unverified. |
| FB-D2 | FB-REQ-002 | Use workspaces as the main access boundary, with a workspace per data product and environment, and separate workspaces where editors must not see each other's data. Promote definitions from non-production to production through Git, and move data separately. Keep production capacity apart from non-production where contention matters (FB-D4). More workspaces mean more roles, settings and promotion work. Do not assume Azure Policy reaches SaaS objects. | Recommended; tenant and security owners unverified. |
| FB-D3 | FB-REQ-003 | List recovery needs per item type. Keep definitions and code in Git, and keep a way to rebuild or copy data. Keep item recovery and OneLake soft delete on, and set them and workspace retention from the agreed time to detect a deletion (adopter input). Turn on disaster recovery for capacities whose data needs it, after checking its price (unverified here). Plan [regional recovery](#regional-recovery) separately. | Recommended; data and service owners unverified. |
| FB-D4 | FB-REQ-004, 005 | Share capacity where workloads tolerate contention; separate capacity for critical or noisy workloads. Separation should limit contention between workloads but may raise idle cost; test this. | Recommended; platform and finance unverified. |
| FB-D5 | FB-REQ-005, 006 | Create the capacity and workspaces as code, with named owners, [deletion protection](#deployment-and-guardrails) and a runtime upgrade routine. | Recommended; engineering and operations unverified. |
| FB-D6 | FB-REQ-002 | Start with [private inbound access and controlled outbound](#network-starting-position). Any variant that leaves public access on needs a GR-001 exception. Private access removes some features and adds network dependencies. | Recommended; security and network owners unverified. |
| FB-D7 | FB-REQ-002 | Start with [sharing, publishing and export](#sharing-publishing-and-export) off, and open each path only to named groups for a recorded need. This limits self-service. | Recommended; tenant and data owners unverified. |
| FB-D8 | FB-REQ-002 | For connections to sources and gateways, use a workspace identity, managed identity or other Entra identity where support is verified. Otherwise apply the GR-002 fallback: least privilege, approved secret store, restricted connection sharing, named owner, rotation and monitoring. Keep secrets out of notebooks, pipeline and item definitions and Git, and scan the repository for secrets. | Recommended; security and data owners unverified. |

### Network starting position

| Direction | Recommended start | Conditions for a variant |
| --- | --- | --- |
| Inbound | Tenant or workspace private link, with public access blocked for in-scope workspaces. Create and test the private link before restricting public access. | Choose workspace links where only some workspaces are in scope, after checking item support (unverified). If public access stays on, record a GR-001 exception: reason, Conditional Access and other compensating controls, accountable approver and review or expiry date. |
| Outbound | Outbound access protection on, with an approved list of exceptions. | Where the capacity type or an item does not support it, record the gap, other egress controls, approver and expiry. |
| Conditional Access | Apply in every variant. | It does not replace private access, and it does not end existing sessions on a location change (see below). |

### Access and network options

| Control | Product behaviour | Design note |
| --- | --- | --- |
| Workspace roles | Admins, Members and Contributors read and write all data in a workspace; OneLake security roles do not restrict them ([OneLake security][onelake-sec]). | Grant these roles sparingly; use Viewer paths for consumers and test them. |
| Service principals | Can hold workspace roles ([roles][roles]). To call public APIs, a principal must be in an allowed security group ([developer settings][dev]). | Use dedicated groups. |
| Conditional access | Fabric does not support continuous access evaluation, so a network location change does not re-evaluate existing tokens ([federated access][federated]). | Do not rely on location policy to end sessions. |
| Private endpoints | Protect inbound traffic only, not connections from Fabric to external sources ([private links][pl]). | Design outbound paths separately. |
| Tenant Private Link | On-premises data gateways are not supported; virtual network data gateways work. Spark starter pools are disabled once the managed virtual network exists ([private links][pl]). | Test gateways and Spark start time first. |
| Outbound access protection | Blocks all outbound connections from a workspace until exceptions exist. Supports only Fabric SKUs, not trials or other capacity types ([outbound protection][oap]). | Inventory connections before enabling. |
| Trusted workspace access | Reaching firewall-enabled storage this way needs a purchased F SKU ([workspace identity][identity]). | Trial capacity cannot prove the path. |
| Encryption | Data stores are encrypted at rest with Microsoft-managed keys by default. Inbound traffic requires TLS 1.2 or later and negotiates TLS 1.3 where possible ([security fundamentals][security]). | Outbound minimum TLS is unresolved: that page is reported to require TLS 1.2 or later, while a OneLake security page is reported to say outbound calls might fall back to TLS 1.0 (unverified, FB-OPEN-005). Require each source to refuse TLS below 1.2 (GR-002). |
| Customer-managed keys | Cannot be enabled on a workspace containing unsupported items ([customer-managed keys][cmk]). | Use only where a documented requirement calls for it (GR-002). |

### Sharing, publishing and export

These are the data exit paths to decide. The exact setting names, their scope
and their product defaults are unverified here (FB-OPEN-009). The positions are
recommendations, not product defaults.

| Path | Recommended start |
| --- | --- |
| Anonymous publishing to the public web | Off. |
| Item sharing and sharing links | Named groups only. Check whether sharing grants access outside workspace roles. |
| Guest access and external data sharing | Off, or named groups for a recorded need. |
| Export and download of data and reports | Off, or named groups. |
| External applications reading OneLake | Off, or approved applications only. |
| Data classification and loss prevention | Label data by the adopter's scheme and decide which loss prevention controls apply; support per item type unverified. |

Tenant administrators own these settings. For each, record the approved groups,
test that other users are denied, and alert on changes and use where audit
signals allow.

### Protection and recovery

| Data or artefact | Product behaviour | Recommended addition |
| --- | --- | --- |
| OneLake data, region loss | The disaster recovery capacity setting does not cover data outside OneLake, and cannot be changed again for 30 days ([reliability][reliability]). Replication is unavailable where there is no Fabric-capable paired region ([reliability][reliability]). | Record the setting and its owner for each capacity. |
| Power BI | Business continuity and disaster recovery for Power BI is supported whether the capacity switch is on or off ([reliability][reliability]). | Do not read this as covering other item types. |
| Secondary region and failover | The secondary region follows Azure pairing and cannot be changed. Replication is asynchronous and file level, so failover can lose data and leave files inconsistent ([OneLake recovery][onelake-dr]). Microsoft initiates failover, and the portal is unavailable until it finishes ([reliability][reliability]). | Check residency of the pair; plan reconciliation. |
| KQL databases and query sets | Data is outside OneLake and needs a separate recovery approach ([reliability][reliability]). | Design and test it per workload. |
| Warehouse | System restore points every eight hours while active and capacity is not paused; eight-hour RPO ([warehouse restore][wh-restore]). Data history 30 days by default, 1 to 120 days ([data retention][wh-retention]). | Take a restore point before risky changes. |
| SQL database | Point-in-time restore within seven days by default ([SQL database backup][sql-backup]). | Set retention to the agreed need. |
| Definitions and code | Git integration captures item definitions, not data ([Git capture][git]). Lakehouse tables and files are not versioned in Git ([lakehouse Git][lh-git]). | Commit often; protect data separately. |

### Regional recovery

What is usable after failover, and which steps the customer must take, are
unverified here (FB-OPEN-008). Until verified, plan as if replication protects
data only and service must be rebuilt. The recovery owner and RTO are adopter
inputs. Recommended runbook outline, to complete and test per item type:

1. Decide who declares the disaster and starts customer recovery.
2. Provide capacity and quota in another suitable region.
3. Create workspaces, roles, network controls and connections.
4. Restore item definitions from Git; list item types Git does not cover.
5. Copy or rebuild data, then reconcile it.
6. Repoint clients, pipelines and gateways.
7. Plan failback.

### Capacity behaviour and cost

- Throttling applies when future usage exceeds 100% of the period: 10 minutes
  for interactive delay, 60 minutes for interactive rejection and 24 hours for
  background rejection ([compute metrics][throttle-metrics]). It continues until
  unused capacity pays off carried-forward usage ([throttling][throttle]).
- Pausing a capacity adds remaining overage and smoothed usage to the Azure bill
  ([pause and resume][pause]). A paused capacity rejects all OneLake
  transactions and stored data is still billed ([OneLake consumption][consume]).
- OneLake storage is billed per GB, separately from capacity units
  ([OneLake consumption][consume]). A reservation covers capacity usage only,
  not storage or networking ([reservations][reservation]).
- Include per-user licences when comparing sizes below F64 with larger ones.
- Disaster recovery and soft-deleted data may add storage or capacity
  consumption; the amounts are unverified (FB-OPEN-003).
- Set an Azure budget alert for capacity spend. The budget is an adopter input.

Recommended response to throttling. Name in advance who may authorise a
scale-up or pause.

| Option | Effect to weigh |
| --- | --- |
| Stop or defer non-urgent background jobs | Delays consumer work; carried-forward usage still has to be paid off. |
| Scale the capacity up | Raises spend while scaled; test how quickly it relieves throttling. |
| Pause and resume | Bills the remaining usage, and the capacity is unavailable while paused. |
| Move workspaces to another capacity | Needs spare capacity; region moves are restricted. |
| Surge protection, autoscale or overage billing options | Candidates only; availability and cost unverified (FB-OPEN-012). |

To prevent recurrence, alert on capacity events, schedule heavy jobs apart and
separate noisy workloads (FB-D4).

## Security and threat model

Assets include data, items and code, credentials, keys, tenant settings and
logs. Trust boundaries are user-to-tenant, administrator-to-settings,
workspace-to-workspace, Fabric-to-source and tenant-to-external recipient. A
formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| FB-T1: cross-workspace disclosure or excessive administration | FB-REQ-002; GR-001, GR-002 | FB-D2, group-based roles and access review; tenant and security owners. | Isolation tests absent; privileged roles retain broad access. |
| FB-T2: deletion or unrecoverable items | FB-REQ-003 | FB-D3 and capacity deletion protection; data and platform owners. | Restore tests absent; item types without a verified method remain exposed. |
| FB-T3: data leaves through outbound connections | FB-REQ-002; GR-001 | FB-D6, FB-D8 and approved connections; security owner. | Path tests absent. |
| FB-T4: capacity exhaustion affects consumers | FB-REQ-004 | FB-D4, capacity events, throttling response and workload ownership; platform. | Load tests absent; contention remains on shared capacity. |
| FB-T5: disclosure through sharing, publishing, export or external access | FB-REQ-002; GR-001 | FB-D7, access review and audit alerts; tenant and data owners. | Denied-access tests absent; approved users can still copy data they can read. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| FB-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable for Fabric. | Engineering and architecture owners define one after the exception is decided. |

## Well-Architected Framework and evidence

Platform assessment only, not certification
([WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars)).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | FB-REQ-003, FB-D3 | Cross-region replication can still lose data; its price, RPO, RTO and SLA are unverified. |
| Security | FB-REQ-002, FB-D2/D6/D7/D8 | Stronger network isolation and sharing limits remove some features; tests missing. |
| Cost Optimization | FB-REQ-004, FB-D4 | Pausing may reduce compute spend but rejects OneLake transactions; prices unverified. |
| Operational Excellence | FB-REQ-005/006, FB-D5 | Export logs, alert on capacity events and track runtimes; runbooks missing. |
| Performance Efficiency | FB-REQ-004, FB-D4 | Benchmark workload mix and throttling on a chosen size. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Check tenant settings, licences, residency, capacity and workspace design. | Supply classification, sources, users, sharing needs and recovery needs. | Intake unverified. |
| Operations | Watch capacity, access, sharing, runtimes, retirements and cost. | Own data, pipelines, reports and application alerts. | Support and escalation missing. |
| Change and migrate | Stage changes through Git and test environments. | Test compatibility; move data separately. | No migration or rollback plan. |
| Exceptions | Record the Fabric exception, scope, risk, controls, approver and expiry. | Risk owner accepts. | No approval evidenced. |
| Offboarding | Export or dispose of data before removing items, workspace or capacity. | Data owner authorises deletion. | Procedure unverified. |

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
| FB-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | Not found. | Not found. | Not evidenced. | Tenant and workspace network and sharing settings need manual review. |
| FB-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Not found. | Not found. | Not evidenced. | Identity, connection secrets, keys and outbound transport need manual review. |
| FB-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Applies to the taggable capacity resource; allocate SaaS usage separately. |

Manual review is not an implemented control.

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner; all remain open.

| Gate | Evidence needed | Reviewers |
| --- | --- | --- |
| Design | Sources, exception rationale, contract and gaps reviewed. | Data architect and service owner. |
| Architecture approval | Threat model, residency, trade-offs and ownership accepted. | Architecture, security, engineering, operations. |
| Deployable | Root, versions, control checks and runbooks verified. | Engineering, security, operations. |
| Environment verification | Tenant settings, access, network, sharing and recovery verified. | Environment owner and operators. |

## Validation checklist

- [ ] Confirm exception, region, residency, licences and quota.
- [ ] Test allowed and denied access with each workspace role.
- [ ] Test network controls with the gateways and sources in scope.
- [ ] Record each sharing, publishing and export setting and test denial.
- [ ] Check connection credentials and scan Git for secrets.
- [ ] Confirm the capacity lock and plan review.
- [ ] Restore each item type in scope, or record that it cannot be restored.
- [ ] Rehearse regional recovery.
- [ ] Export activity logs and test capacity and budget alerts.
- [ ] Check retirements and runtime support dates.

## Open items

| ID | Gap and action | Owner | Status |
| --- | --- | --- | --- |
| FB-OPEN-001 | Assess the SaaS boundary and control equivalents. | Tenant, data and security owners | Open |
| FB-OPEN-002 | Agree capacity, charge allocation and support model. | Finance and operations | Open |
| FB-OPEN-003 | Verify service SLA and recovery objectives, prices, disaster recovery and soft delete consumption, built-in Azure Policy and capacity diagnostics. | Evidence verifier and platform | Open |
| FB-OPEN-004 | Verify backup or export for item types not listed above. | Evidence verifier and data owners | Open |
| FB-OPEN-005 | Resolve the outbound TLS minimum, and record the OneLake security page address and wording. | Evidence verifier and security | Open |
| FB-OPEN-006 | Check whether capacity administrators can be Entra groups; not confirmed on Microsoft Learn. | Engineering | Open |
| FB-OPEN-007 | Sweep release notes for other retirements. | Platform owner | Open |
| FB-OPEN-008 | Verify the state after regional failover and customer recovery steps per item type. | Evidence verifier and service owner | Open |
| FB-OPEN-009 | Verify sharing, publishing, export, external access and loss prevention settings, and network option support per item type. | Evidence verifier and security | Open |
| FB-OPEN-010 | Choose a supported Spark runtime and upgrade before March 2027. | Platform and data owners | Open |
| FB-OPEN-011 | Verify the workspace, item recovery and OneLake retention defaults and ranges, and set them. | Evidence verifier and platform | Open |
| FB-OPEN-012 | Verify surge protection, autoscale and overage options and their cost. | Evidence verifier and finance | Open |

## Related artefacts and sources

[Shared baseline](selection-platform-common.md),
[ADR catalogue](../../adrs/README.md) and
[diagram standard](../../diagrams/README.md). FB-SRC-001 is the
[Fabric overview][overview]; FB-SRC-002 is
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
[git]: https://learn.microsoft.com/power-bi/support/premium-migration-how-to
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
