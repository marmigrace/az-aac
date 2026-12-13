---
type: reference-architecture
maturity: guidance
sources_checked: '2026-12-10'
review_by: 2027-06-08
---

# Azure Monitor platform

## What this is

This is guidance for a shared monitoring service that platform and workload
teams use together. The whole platform is not an integrated deployment. The
diagnostic-setting and Log Analytics workspace modules exist, with component
evidence. No module exists for alert rules or action groups. See the
[workspace reference architecture](log-analytics-workspace-platform.md) for
its tested baseline, partial controls and limits. The
[standard](../../standards/azure-monitor.md) and the
[runbook](../../runbooks/azure-monitor.md) cover the same ground, and the runbook is
untested. Read this if you run that service or send telemetry to it.

Telemetry is the monitoring data that resources and applications produce.

| Term | Meaning |
| --- | --- |
| Metrics | Numeric measurements over time. |
| Logs | Records of events and traces. |
| Log Analytics workspace | The Azure store for log and trace data. You query it with Kusto Query Language (KQL). |
| Azure Monitor workspace | A different Azure store, for Prometheus and OpenTelemetry metrics. You query it with Prometheus Query Language (PromQL). |

The two workspace types are separate resource types with separate data stores
([overview](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/overview)).

**Recommended starting layout:**
[start with one Log Analytics workspace](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design)
and split only for a recorded reason. The
[central monitoring pattern](../../patterns/management/central-monitoring.md)
lists those reasons. The pattern provides guidance. The workspace component has
partial controls and recorded Azure evidence, not end-to-end monitoring proof.
This design does not select or design an Azure Monitor workspace.

## Start here

Roles are recommended and none is appointed. Do the steps in order.

1. Platform service owner: name the people for the platform, consumer,
   identity, network, security, operations and finance roles. Done when each
   role has a name.
2. Platform and consumer owners: list sources, data classification, access
   needs, regions, volume and alert responders. Include every
   [legacy sender](#legacy-senders). Done when each source has an owner.
3. Platform owner: choose the workspace layout (MON-DEC-001). Done when the
   layout and the reason for any split are recorded.
4. Security and platform owners: set access, ingestion authentication and
   retention (MON-DEC-002, MON-DEC-003, MON-DEC-007). Done when each value and
   its approver are recorded.
5. Network owner: decide on private connectivity before anyone creates a
   private link (MON-DEC-002). Done when the decision and its Domain Name
   System (DNS) impact assessment are recorded.
6. Resource owners: configure collection for one source, then one alert rule
   and action group.
7. Operations and security owners: run the
   [onboarding success checks](#onboarding-success-checks). Done when all pass.

Check these warnings before you change anything:

- A [daily cap](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap)
  stops data collection when it is reached, including security data. It is not
  a routine cost control.
- A private link changes DNS and can break monitoring for other networks that
  share that DNS.
- Migrating a custom table from the legacy collection API
  [cannot be rolled back](https://learn.microsoft.com/azure/azure-monitor/logs/custom-logs-migrate).
- Deleted telemetry may not be recoverable. Verify before any change that
  deletes data.
- Delete diagnostic settings before you delete, rename or move a resource.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Management, with identity, networking, security and governance dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | Repository context, 2026-12-08. The author checked sources on 2026-12-08. The [standard](../../standards/azure-monitor.md) and [runbook](../../runbooks/azure-monitor.md) were added on 2026-12-10, and an evidence verifier read their cited Microsoft Learn pages that day. The runbook is untested. No independent design review is recorded. |

## Business need and platform outcome

The approved 30-topic programme and request (SRC-001) call for a reusable
monitoring platform architecture. The recommended outcome is an agreed platform
interface for collection, access, alerting and operations across consumers.
It is not a workload observability design. Business sponsor, actual estate,
baseline and measurable outcomes are unverified.

## Applicability and boundaries

Use this where teams need a shared monitoring capability. They must be able to
agree data access, retention, incident routing and cost allocation.

Separate or independently operated monitoring may suit incompatible isolation,
residency or ownership needs. Assess it. Do not assume that one shared
workspace suits every consumer.

| Who | Owns |
| --- | --- |
| Workload teams | Their instrumentation, signal meaning and response |
| Platform team | Shared service configuration and published interfaces |
| External to this design | Security information and event management (SIEM), application design, business alerts and downstream incident tools |

This design assumes consumers can supply an inventory of sources,
classification, access needs, regions, volume and alert owners. Identity,
landing zone, network, governance and incident tooling are provided separately.

Platform and dependency owners must verify these assumptions, and service
availability, compatibility and constraints. Without them, nobody can agree
placement or estimates. There is no evidence of an actual platform baseline or
target.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload and platform teams send telemetry, query data they are authorised for and receive alerts. Operators manage configuration. Specific ingestion, query, alert and management interfaces, versions and eligibility are TBD. | Platform and consumer owners. Agreement missing. |
| Variants and prerequisites | One workspace is the starting point, and separated workspaces are a variant. Approved regions, sources, identity, network, classification and data ownership are inputs. Support for each source and variant is unverified. | Platform, network, identity and consumer owners. Evidence missing. |
| Service expectations | Availability, support hours, response times, ingestion latency, recovery objectives, retention and capacity are TBD. There is no service level objective (SLO) or support commitment. | Service owner. Agreement missing. |
| Ownership | Recommended: the platform runs shared configuration and operations, consumers supply signals, access needs and responders, and enterprise teams supply dependencies. Provider support and escalation boundaries are TBD. | All roles recommended, not assigned. |

## Requirements and traceability

SRC-001 supplies the requested architecture scope. It is not an approved
enterprise service requirement. The requirements below are design needs derived
from it. Owners must agree their criteria and authority. SRC-002 is repository
guidance, not proof of enforcement.

| Source ID | Source | Verification |
| --- | --- | --- |
| SRC-001 | [Programme](../../../COVERAGE.md) and public-safe task request | Programme agreed 2026-12-08. The request is not a versioned requirements record. |
| SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository source. Check applicability to paths and resources. |
| SRC-003 | [Azure Monitor overview](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/overview) | Checked by the author on 2026-12-08, with no independent design review recorded. Covers collection, logs, metrics and the two workspace types. |
| SRC-004 | [Management patterns](../../patterns/management/README.md) | Central monitoring is guidance. Diagnostic-setting and workspace modules exist. Workspace component evidence is linked in the [workspace design](log-analytics-workspace-platform.md). |
| SRC-005 | [HTTP Data Collector API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-collector-api) | Checked 2026-12-08. Covers end of support and lack of Private Link Scope support. |

The pattern named in the table below is the
[central monitoring pattern](../../patterns/management/central-monitoring.md).

| Requirement ID | Need and source | Acceptance criterion | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| MON-REQ-001 | Offer defined collection, query and alert interfaces and ownership (SRC-001, SRC-003) | Interface versions, onboarding and access criteria TBD | Contract, MON-DEC-001, pattern | Consumer integration and access tests missing. Platform owner. |
| MON-REQ-002 | Protect telemetry and management paths (SRC-001, SRC-002) | Classification, access, network and encryption criteria TBD. GR-001 and GR-002 apply by scope. | MON-DEC-002, MON-DEC-007, pattern | Test permitted and denied access, paths and encryption. Security and network owners. Evidence missing. |
| MON-REQ-003 | Make monitoring recoverable and operational (SRC-001) | Availability, recovery time objective (RTO), recovery point objective (RPO), retention and escalation TBD | MON-DEC-003, MON-DEC-006, pattern | Exercise failure, recovery and alert routing. Operations owner. Evidence missing. |
| MON-REQ-004 | Manage capacity, performance and cost (SRC-001, SRC-002) | Volume, latency, throughput, budget and GR-003 values TBD | MON-DEC-004, pattern | Load and cost reconciliation missing. Platform and finance owners. |
| MON-REQ-005 | Trace changes, controls and evidence (SRC-001, SRC-002) | Approved gates and version-specific evidence TBD | MON-DEC-005, deployment and guardrails | Engineering, security and operations reviews missing. |

The [traceability records](#appendix-traceability-records) are at the end.

## Platform architecture

### Topology and flows

**Azure Monitor logical view.** Guidance, 12 December 2026. Service-managed
diagnostic delivery is separate from client ingestion and query paths.
[Editable source](../../diagrams/azure-monitor-platform-logical.mmd).
Visual inspection is outstanding.

```mermaid
flowchart LR
  subgraph sources["External sources"]
    res["Azure resource logs"]
    agent["Agent or application telemetry"]
    reader["Operator or workload reader"]
  end
  subgraph net["Connected network (external)"]
    dns["Private DNS"]
    pe["Private endpoint"]
  end
  subgraph svc["Azure Monitor service boundary"]
    scope["Azure Monitor Private Link Scope"]
    ws["Log Analytics workspace: module available"]
    di["Diagnostic settings"]
    dcr["Data collection rules and endpoints"]
    alerts["Alert rules and action groups: not built"]
  end
  entra["Microsoft Entra ID"]
  responder["External: incident responder"]
  res -->|"emit resource logs"| di
  di -->|"Microsoft service channel"| ws
  agent -->|"supported private ingestion"| pe
  reader -->|"approved private query"| pe
  reader -->|"resolve endpoint names"| dns
  agent -->|"resolve endpoint names"| dns
  agent -->|"authenticate where supported"| entra
  reader -->|"authenticate"| entra
  pe -->|"Private Link"| scope
  scope -->|"includes"| ws
  scope -->|"includes applicable endpoints"| dcr
  dcr -->|"route collected logs"| ws
  ws -->|"evaluate selected logs"| alerts
  alerts -->|"notify"| responder
```

A workspace and diagnostic settings can be built separately. The adopter
supplies identity, network and collection prerequisites, and alert delivery.
The view does not imply every Azure Monitor feature uses Private Link.

Recommended logical flow, not an implementation:

1. External platform and workload sources send permitted telemetry across
   approved connectivity into platform-managed collection and storage.
2. Authorised consumers cross an identity and data-access boundary to query
   their permitted data. Validate classification and access isolation.
3. Platform alert configuration evaluates selected signals and notifies
   external incident responders. Consumer teams own the meaning of their alerts
   and the response. Test routing and delivery.
4. Operators use a management interface to configure the service. Identity,
   governance, network and cost services are external dependencies.

The resources, data paths, supported endpoints, regional placement, retention
and versions are not yet selected or verified, apart from the starting layout
above. This design assumes no particular private access, failover or recovery
behaviour.

#### How data gets in

| Data | What you must do |
| --- | --- |
| Platform metrics and activity log | Nothing to start collection. They are [collected automatically](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings). A diagnostic setting sends them elsewhere. |
| Azure resource logs | Create a [diagnostic setting](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings) for the resource. They are **not collected by default**. |
| Logs and metrics from machines | Install Azure Monitor Agent and apply a data collection rule (DCR), which says what to collect and where to send it. Servers outside Azure need the [Azure Arc agent first](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-migration). |
| Custom logs from your own code | Use the [Logs ingestion API](https://learn.microsoft.com/azure/azure-monitor/logs/custom-logs-migrate) with Microsoft Entra authentication and a DCR. |
| Application telemetry | See [Application Insights](#application-insights). |

#### Legacy senders

**Do not build on any of these.** Find existing ones now, because telemetry can
be lost.

| Legacy sender | Status | How to find it | Replacement |
| --- | --- | --- | --- |
| Log Analytics agent (MMA or OMS) | [Retired on 31 August 2024](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-migration). Since 2 March 2026, its uploads can stop at any time without further notice. | Azure Monitor Agent Migration Helper workbook | Azure Monitor Agent with DCRs |
| Azure Diagnostics extension for Windows or Linux (WAD or LAD) | [Retired on 31 March 2026](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/diagnostics-extension-overview) and no longer supported | Extensions with publisher `Microsoft.Azure.Diagnostics`, using Azure Resource Graph | Azure Monitor Agent with DCRs for machine collection. Check the linked guidance for Event Hubs and metrics destinations. |
| HTTP Data Collector API | [Support ended on 14 September 2026](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-collector-api), although ingestion continues to function. It does not support Azure Monitor Private Link Scope (SRC-005). | Tables of type **Custom table (classic)**, which Log Analytics agent data also uses, and records with `SourceSystem` of `RestAPI` | [Logs ingestion API](https://learn.microsoft.com/azure/azure-monitor/logs/custom-logs-migrate) |

The Log Analytics agent retirement does not apply to an agent connected
exclusively to an on-premises System Center Operations Manager installation.

Recommended: the platform owner keeps the inventory, and each sender's owner
migrates it (MON-REQ-002, MON-REQ-003).

- Validate the new data before you remove the old agent or extension. Then
  remove it to avoid duplicate data.
- Move off the Log Analytics agent before you convert its custom tables.
  Otherwise, data stops arriving in their custom fields.
- A custom table migrated in place cannot be rolled back. A new table beside
  the old one lets you move gradually.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Diagnostic settings | Send resource logs and metrics, MON-REQ-001–004 | One or more settings on each resource. Categories TBD. | Resource owners. Configuration unverified. |
| Data collection rules | Select, transform and route data, MON-REQ-001–004 | Used by Azure Monitor Agent and the Logs ingestion API. Schemas TBD. | Resource and sender owners, with the platform owner. Configuration unverified. |
| Azure Monitor Agent | Collect from machines, MON-REQ-001–004 | Needs a DCR. Operating system compatibility TBD. | Machine owners. Configuration unverified. |
| Log Analytics workspace | Store and query logs, MON-REQ-001–004 | KQL query, access and region need selection | Platform owner. SRC-003, service-specific details unverified. |
| Metrics | Hold numeric measurements, MON-REQ-001–004 | Platform metrics are automatic. Azure Monitor workspace not designed. | Platform owner. SRC-003, service-specific details unverified. |
| Application Insights | Application performance monitoring, MON-REQ-001–004. Use it when a workload needs request, failure or dependency telemetry. | Connection string and instrumentation | Consumer instruments, platform agrees layout. Configuration unverified. |
| Alerts and incident routing | Detect and route, MON-REQ-001, 003–004 | Alert rules and action groups. Recipients and external incident integration TBD. | Platform and consumer responders. No delivery evidence. |
| Identity, connectivity and governance | Trust, controls and attribution, MON-REQ-002, 004–005 | Enterprise identity, network, tagging and change interfaces. GR-001–003. | Dependency owners. Configuration and tests missing. |

Repository guardrails apply within their scope. The current applicability table below extends the original GR-001 to GR-003 mappings. The
[Azure Monitor platform standard](../../standards/azure-monitor.md) covers the link
from each source to the workspace, diagnostic settings and alert routing. Other
[resource standards](../../standards/README.md) apply to the resources involved.
Resource topology, least-privilege access and actionable alerts are community
recommendations, not Microsoft mandates. API versions, interoperability,
supported network controls and limits are unverified.

### Application Insights

[Application Insights](https://learn.microsoft.com/azure/azure-monitor/app/app-insights-overview)
is the application performance monitoring feature of Azure Monitor. Microsoft
states:

- For supported server-side scenarios, you can use OpenTelemetry. Browser apps
  use the Application Insights JavaScript SDK (software development kit), which
  does not use OpenTelemetry.
- Applications are configured with the resource's connection string. Some
  platforms offer automatic instrumentation.
- Experiences include application map, live metrics, failure and performance
  views, availability tests and alerts.
- Firewalls must allow telemetry to reach the ingestion endpoints. With a
  private link, see MON-DEC-002.

Plan for these constraints:

- Applications on older Application Insights SDKs need a migration assessment.
- [Standard availability tests](https://learn.microsoft.com/en-us/azure/azure-monitor/app/availability)
  reach public internet endpoints. For a nonpublic endpoint, monitor an
  internal health signal from inside the network and alert on it.
- URL ping tests are deprecated and are removed on 30 September 2028. Move to
  standard tests before then. Standard tests incur charges, and alert rules do
  not move automatically.
- A connection string says where to send telemetry. Do not treat it as proof of
  who sent it. See MON-DEC-007.

Recommended: consumers own instrumentation, sampling and what their signals
mean. The platform owner agrees resource and workspace layout, access,
retention and cost allocation (MON-REQ-001 to 004). Keep secrets and
unnecessary personal data out of telemetry. Check language, hosting and preview
support for each workload. None is verified here.

### Enterprise integration

| Area | Interface and responsibility boundary | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner supplies placement and governance scopes. Platform owner selects resources. Consumer supplies service context. | The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) runs a documented networking subset. It does not compose an integrated monitoring service. |
| Identity | Identity owner supplies identities and the access process. Platform owner scopes access. Consumers request and review access. | Roles, lifecycle and denied-access tests TBD. |
| Networking | Network owner supplies approved paths and DNS. Platform and consumers validate endpoint support and reachability. | GR-001 applies to relevant networks. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), an architecture decision record (ADR), is Recommended, not accepted. |
| Governance | Governance owner agrees scopes, tag values, policy and exceptions. Platform maintains configuration. | Assignments, exception approval and coverage unverified. |
| Monitoring | Platform owner monitors collection and alert delivery. Consumer owns workload signals and response. Incident service owner owns external routing. | Recipients, support and retention agreement missing. |

## Technical design and decisions

All decisions are recommendations. None has an accountable decision-maker or
acceptance evidence. The [ADR catalogue](../../standards/decisions/README.md) has
relevant observability, reliability and cost candidates, not an accepted
Monitor ADR. Ask the repository owner whether consequential choices need new
ADRs.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| MON-DEC-001 | MON-REQ-001, 004 | Define a shared service contract. Start with one Log Analytics workspace and split only for a recorded reason. One workspace simplifies operations but concentrates access and cost. | Recommended. Platform owner TBD. |
| MON-DEC-002 | MON-REQ-002, 005 | Apply least privilege and approved encrypted paths. Use supported private paths per GR-001 and GR-002, and document exceptions. See [access](#access-to-workspace-data) and [private connectivity](#private-connectivity). | Recommended. Security and network owners TBD. Support unverified. |
| MON-DEC-003 | MON-REQ-003 | Agree retention, recovery and alert ownership before onboarding. Keep configuration and test recovery through an authorised process. Longer retention costs more. | Recommended. Operations owner TBD. |
| MON-DEC-004 | MON-REQ-004 | Forecast volume, queries and alert demand, allocate shared charges and review capacity. Make the [cost decisions](#cost-decisions). Detailed allocation adds overhead. | Recommended. Platform and finance owners TBD. |
| MON-DEC-005 | MON-REQ-005 | Version interfaces and changes. Gate deployment on controls, tests and operational handover. This adds lead time. | Recommended. Engineering and operations owners TBD. |
| MON-DEC-006 | MON-REQ-003 | Choose zone and region [resilience](#resilience-options) from agreed recovery objectives. More resilience can add cost and operating work. | Recommended. Platform and operations owners TBD. Region support unverified. |
| MON-DEC-007 | MON-REQ-002 | Prefer Microsoft Entra authenticated ingestion with managed identity where supported. See [ingestion authentication](#ingestion-authentication). Unsupported senders remain a risk. | Recommended. Security and consumer owners TBD. |

### Access to workspace data

Workspace-wide read exposes the data of every consumer in the tables that the
reader can access. Grant the least access that does the job
([manage access](https://learn.microsoft.com/azure/azure-monitor/logs/manage-access)).

| Option | Use it when | Watch for |
| --- | --- | --- |
| Resource-context access, with access control mode **Use resource or workspace permissions** | Resource owners are authorised to see their associated logs. | Resource read permissions can grant access to associated logs, ignoring workspace conditions in resource context. Only Analytics tables support resource-context queries. The private workspace defaults to Require workspace permissions. |
| **Require workspace permissions** | Resource read access must not grant log access | You must grant each reader access to the workspace or tables. |
| [Table-level access](https://learn.microsoft.com/azure/azure-monitor/logs/manage-table-access) | Some tables hold sensitive data | Microsoft recommends protected tables (preview) or granular role-based access control. Granular conditions are ignored for resource-context queries unless the mode requires workspace permissions. The standard Reader and Contributor roles override table-level role assignments and granular conditions. They do not open protected tables. |
| Workspace-wide read | Central operators need all data | It exposes all consumers' data. |

Do not assume that a query condition isolates sensitive shared logs. The
[workspace access decision](log-analytics-workspace-platform.md#identity-and-data-access)
explains the baseline and conflicting Microsoft wording. Test both query
contexts, inherited roles and exported data. Use separate workspaces where
isolation cannot be demonstrated.

### Private connectivity

An Azure Monitor Private Link Scope (AMPLS) is the resource that connects
Azure Monitor resources to a private endpoint. Before anyone creates a private
link, list every monitoring client that shares the DNS, then assess the impact
([design guidance](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/private-link-design)).

- Create only one AMPLS for networks that share DNS. A second one can override
  the DNS entries and break monitoring.
- Choose an access mode for ingestion and for queries:
  - **Open** also reaches resources outside the scope that accept public
    traffic. It does not prevent data exfiltration.
  - **Private Only** blocks traffic to resources not in the scope, across all
    networks that share the DNS, regardless of subscription or tenant. Use it
    only after you add all Azure Monitor resources to the scope.
- Private Only mode does **not** control Log Analytics ingestion. Block public
  endpoints at the network firewall if ingestion must not reach outside
  workspaces.
- Logs and metrics that diagnostic settings send to a workspace use a private
  Microsoft channel. The workspace's public network access settings do not
  control them.
- Some traffic cannot use private links. This includes queries sent through the
  Azure Resource Manager API, and custom or guest metrics from Azure Monitor
  Agent. Check the design guidance for each feature you need.

Private connectivity adds DNS and operational dependencies. The
[pattern](../../patterns/management/central-monitoring.md) has not decided
whether to use it.

### Ingestion authentication

- Application Insights supports
  [Microsoft Entra authentication](https://learn.microsoft.com/en-us/azure/azure-monitor/app/azure-ad-authentication).
  After senders use it, disable local authentication. Only then is ingestion
  limited to authenticated telemetry. This also affects access through API
  keys.
- It does not support the JavaScript SDK, so treat browser telemetry as
  untrusted.
- Other unsupported cases include the Java 2.x SDK and automatic Python
  instrumentation on Azure App Service. Check the linked list and record each
  as a residual risk.
- Workspaces have a setting that disables authentication other than Microsoft
  Entra. Move shared-key senders first. Which senders the setting affects is
  unverified here, so check before you set it.

### Cost decisions

Verify current options and prices, then record each choice:

- table plan for each table, which affects query features and resilience
- pricing tier, including whether a commitment tier is worthwhile
- retention and long-term retention
  [for each table](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure)
- which categories to collect, and what to filter before ingestion.

**Warning:** do not use a
[daily cap](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap) as a
routine cost control. When reached, it stops collection of billable data in
Analytics and Basic tables, security data included. Auxiliary tables are not
capped. Alerts and security monitoring can go blind. Data collected above the
cap is still billed. For workspace-based Application Insights, the lower of
its own and the workspace cap applies. Alert before the cap and on collection
silence through an independently monitored path. Do not let a quiet workspace
appear healthy.

### Resilience options

Verify region support first
([reliability guide](https://learn.microsoft.com/en-us/azure/reliability/reliability-monitor-logs)).

| Option | Protects against | Cost and caveats |
| --- | --- | --- |
| Single region with availability zones | Zone failure, to a degree that depends on the region | No extra zone charge. Some regions need a dedicated cluster, which has a commitment tier minimum starting at 100 GB a day. The reliability guide says most do, but the [region table](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/availability-zones) shows many that do not, so check yours. Not all regions keep ingestion and queries running. It does not protect against region failure. |
| Workspace replication | Region failure | Adds replication charges. Switchover and switchback are manual. Older data is not backfilled. Auxiliary tables are not replicated, and Microsoft advises against replication on a workspace that has them. Alert rules are not replicated automatically. |
| Dual ingestion to a second workspace and region | Region failure | Doubles ingestion cost and risks configuration drift. Alerts and workbooks do not switch automatically. |
| Data export to geo-redundant storage | Keeps an external copy of selected logs | Storage charges. Geo-redundant copies need a paired region. It is not a point-in-time restore, which Azure Monitor Logs does not provide. |

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared collection and storage | MON-REQ-001–004, MON-DEC-001 | Easier common operations. Evaluate blast radius, access separation and shared-cost allocation. |
| Separate resources by boundary | MON-REQ-001–004, MON-DEC-001 | Fits distinct residency, ownership or isolation needs. Higher administrative and cost overhead. |
| External monitoring platform | MON-REQ-001, 003, MON-DEC-001 | Consider it if the service contract cannot be met. Integration, security and ownership need a separate assessment. |

No exception is approved. Before you rely on one, record its scope, reason,
residual risk, compensating controls, accountable approver, review or expiry
date and evidence.

## Security and threat model

Assets include telemetry, alert configuration, access grants and deployment
state. The flows above cross source, network, identity, data and responder
boundaries. This preliminary table is not a security review. The security owner
must produce a threat model and risk acceptance. All owners are unassigned.

| Risk ID and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- |
| MON-RISK-001: data exposure, MON-REQ-002, GR-001/002 | Classify and minimise data. Scope access and network paths. Security and platform owners. | Denied access, DNS, transport and encryption tests missing. Sensitive data or misconfiguration may still expose records. Acceptance unverified. |
| MON-RISK-002: forged, lost or excessive telemetry, MON-REQ-001–004 | Authenticate supported sources (MON-DEC-007). Monitor collection health and capacity. Assess DNS impact before private links. Platform and consumer owners. | Source coverage and loss tests missing. Browser and other unauthenticated senders, and blind spots, remain. Acceptance unverified. |
| MON-RISK-003: alert or configuration tampering, MON-REQ-003/005 | Separate change and responder duties. Review configuration and delivery. Operations owner. | Change audit and end-to-end alert tests missing. Undetected incidents remain. Acceptance unverified. |
| MON-RISK-004: cost or retention drift, MON-REQ-003/004, GR-003 | Review retention, usage and effective tags. Do not rely on a daily cap, which stops security data too. Platform and finance owners. | Reconciliation missing. Unallocated spend or premature data loss remains. Acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| MON-REQ-001–005 | [Central monitoring](../../patterns/management/central-monitoring.md) and [private workspace](../../patterns/management/private-log-analytics-workspace.md) | Workspace component is buildable with partial controls and recorded Azure evidence. Alert rules, action groups and AMPLS composition remain unimplemented. |
| MON-REQ-002 | [Network guidance](../../reference-architectures/networking/hub-spoke-landing-zone.md), design. ADR-0001 is Recommended. | Dependency only, not a selected or verified Monitor endpoint pattern. Service support and DNS need validation. |

## Well-Architected Framework and evidence

This is a platform-level assessment against the Azure Well-Architected
Framework (WAF), not a certification. SRC-003 provides product context only. It
is not evidence for the choices below. The author checked it on 2026-12-08,
with no independent design review recorded. The author also opened the other
Microsoft Learn links on 2026-12-08. Before you rely on service behaviour,
limits or regional support, ask for an independent check against Microsoft
Learn (the repository's evidence-verifier role).

| Pillar | IDs and design response | Trade-off and evidence gap | Guidance |
| --- | --- | --- | --- |
| Reliability | MON-REQ-003, MON-DEC-003/006: test collection, alerting and configuration recovery | RTO, RPO, retention and failure behaviour in your regions unverified | SRC-003 (context only) |
| Security | MON-REQ-002, MON-DEC-002/007: scoped access, protected paths and authenticated ingestion | Private connectivity and encryption options not verified for this estate | SRC-002, SRC-003 (context only) |
| Cost Optimization | MON-REQ-004, MON-DEC-004: forecast and allocate usage | Rates, retention and budgets unverified | SRC-003 (context only) |
| Operational Excellence | MON-REQ-001/003/005, MON-DEC-003/005: define routing and change ownership | The [runbook](../../runbooks/azure-monitor.md) is untested. No support agreement or test | SRC-003 (context only) |
| Performance Efficiency | MON-REQ-001/004, MON-DEC-001/004: assess throughput and query needs | Latency, limits and representative load evidence missing | SRC-003 (context only) |

## Operating model and consumer lifecycle

Roles and activities are recommended, not accepted.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree supported interfaces, access, routing and cost allocation. | Supply sources, classification, volumes, retention needs and responder. Validate integration. | Contract and acceptance missing. The runbook's Onboard a source section is untested. |
| Operations | Monitor collection, service health, alert delivery, capacity, cost and configuration. Coordinate incidents and recovery. | Own workload signals and response. Identity, network and incident owners maintain dependencies. | Support hours, escalation and exercises TBD. |
| Change and transition | Assess affected consumers, APIs, retention and controls. Version, communicate, test migration and set rollback triggers. | Test compatibility and migration. Dependency owners approve changes. | Baseline, plan and approval missing. Deleted telemetry may not be recoverable, so verify before change. |
| Exceptions and deprecation | Record risk, approval and expiry. Agree notice and support period before retirement. | Accept risk through an authorised role and migrate integrations. | No exception, schedule or approval evidenced. |
| Offboarding | Remove access and routing. Carry out authorised retention or disposal and retire resources. | Confirm legal hold, data handover and deletion authority. | Evidence missing. The runbook's Remove or disable section is untested. |

No numeric recovery objective or retention period is assumed. Owners must agree
whether data, rules, configuration and dependencies can be recovered, in what
order and from what source. Test restoration and alert delivery. Recreating
configuration does not recover telemetry.

Estimate cost from ingestion volume, retention, queries, alerts, network and
shared operations as applicable. Pricing, quantities, allocation and budget are
unverified and need a current estimate.

### Onboarding success checks

These are minimum checks. None has been run. Time limits and thresholds are
inputs the adopting organisation supplies.

1. Run a query in the workspace for the new source. It works when that source's
   records appear.
2. Sign in as a user who should not see the data, then run the same query. It
   works when a positive control confirms the test record exists and the
   unauthorised caller cannot retrieve it. Test both contexts and inherited
   permissions. Empty results alone do not prove the access boundary.
3. Trigger a test condition for the alert. It works when the named responder
   receives the notification.

## Deployment and guardrails

The [diagnostic-setting module](../../../infra/terraform/modules/management/diagnostic-setting/README.md)
and [Log Analytics workspace module](../../../infra/terraform/modules/management/log-analytics-workspace/README.md)
exist. The workspace has an example root and [11 December workspace test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md). Individual
diagnostic paths have separate test records. There is no integrated monitor
root, alert-rule module or action-group module. The adopter supplies placement,
state, identity, and collection and response paths.

| Requirements | Pattern and component | Root, inputs and evidence |
| --- | --- | --- |
| MON-REQ-001–005 | [Central monitoring](../../patterns/management/central-monitoring.md) and [workspace design](log-analytics-workspace-platform.md) | [Workspace example](../../../infra/terraform/examples/log-analytics-workspace/README.md) and component evidence. Integrated alert delivery and workload monitoring remain unverified. |

The [control inventory](../../../infra/policy-as-code/README.md) records partial
workspace controls, not platform-wide enforcement.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| MON-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): controlled network paths | Monitor-specific check missing | Policy and tests missing | No definition or assignment | Flow, private support and DNS tests missing. Network and policy owners. |
| MON-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encryption and transport | Monitor-specific check missing | Policy and tests missing | No definition or assignment | Service encryption, endpoint and key evidence missing. Security and policy owners. |
| MON-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): taggable resources | Monitor-specific check missing | Policy and tests missing | No definition or assignment | Tag support, values and attribution unverified. Finance and policy owners. |

OPA is Open Policy Agent. No end-to-end control test or live policy assignment
is evidenced by the workspace component run. Coordinate control
implementation with the repository owner and engineering. Do not infer
enforcement.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| MON-REQ-001/002/003/005 | [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), AZMON-STD-006–013 and LAW-STD-017 | [Workspace controls](../../../infra/policy-as-code/LogAnalytics.md) include CKV_AAC_LAW_007 retention from 30 to 730 whole days. Verify approved value, table overrides, source delivery, silence alerts and responder receipt separately. |
| MON-REQ-002/005 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) and [GR-005](../../standards/all-resources/GR-005-least-privilege.md), AZMON-STD-002 | Verify query access, shared alert administration and effective grants. Workspace flags are inherited evidence, not platform-wide enforcement. |
| MON-REQ-002/003/005 | [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md), AZMON-STD-003–005/016/019–022 | Approve telemetry locations, recreate routes, authorise changes and check drift. Integrated failure and alert exercises remain open. |
| MON-REQ-002/005 | [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) and [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Assess credentials and supported source/agent configuration. The [bounded monitoring review](../../../docs/architecture/monitoring-management-review.md) does not establish independent acceptance. |

## Promotion gates and acceptance

Example gates only, subject to owner agreement:

| Gate | Evidence to obtain | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, sources, traceability, contract and open risks reviewed. | Platform architecture owner. No acceptance recorded. |
| Architecture approval | Trade-offs, threat model, exceptions and ownership accepted separately. | Architecture, security, engineering and operations reviewers. All unverified. |
| Deployable | Versioned pattern, root, inputs, tests, guardrails and operational arrangements reviewed. | Engineering, security and operations reviewers. All unverified. |

Architecture approval is not deployability. Deployability is not a live
deployment or control assignment. Environment-specific verification and
authorisation are separate. General architecture approval does not require
them. No gate or reviewer acceptance has been agreed.

## Validation checklist

- [ ] Agree sourced requirements, criteria, provenance and traceability.
- [ ] Confirm contract, integrations, ownership and service expectations.
- [ ] Inventory machines with the Log Analytics agent.
- [ ] Inventory machines with the Azure Diagnostics extension (WAD or LAD).
- [ ] Inventory senders that use the legacy HTTP Data Collector API.
- [ ] Record the workspace layout, access model and ingestion authentication.
- [ ] Assess DNS impact and choose access modes before any private link.
- [ ] Pass the onboarding success checks.
- [ ] Review threat model, controls, tests and residual risk.
- [ ] Verify all five WAF assessments and product behaviour.
- [ ] Verify pattern, deployment root, lifecycle controls and evidence.
- [ ] Exercise onboarding, recovery, change and offboarding.
- [ ] Agree gates and collect separate dated reviewer acceptances.

## Open items

| ID | Related IDs | Gap and impact | Owner and action | Status |
| --- | --- | --- | --- | --- |
| MON-OPEN-001 | MON-REQ-001/003 | Contract, owners, objectives and retention missing, so adoption cannot be assessed. | Platform and consumer owners: agree criteria and service expectations. Date TBD. | Open |
| MON-OPEN-002 | MON-DEC-001/002/006 | Workspace layout, region, data boundaries, endpoint support and limits unverified for this estate. | Architecture and evidence-verifier: check current Microsoft sources and document choices. Date TBD. | Open |
| MON-OPEN-003 | MON-REQ-002/005 | Threat model, lifecycle controls and risk acceptance missing. | Security and policy owners: assess and test. Date TBD. | Open |
| MON-OPEN-004 | MON-REQ-001–005 | Workspace and diagnostic-setting components exist. Integrated root, alerts, action groups, AMPLS and operating evidence remain missing. | Repository owner to coordinate engineering and operations. Date TBD. | Open |
| MON-OPEN-005 | MON-REQ-004 | Usage, pricing, budget and attribution unknown. | Platform and finance owners: estimate and reconcile. Date TBD. | Open |
| MON-OPEN-006 | MON-REQ-005 | Logical view available. Native drawing visual review, shared traceability and reviewer acceptance remain outstanding. | Repository owner and reviewers. | Open |

## Related artefacts and sources

- [Management pattern index](../../patterns/management/README.md). No Monitor
  service guide, selection guide or workload composition is identified.
- [Azure Monitor platform standard](../../standards/azure-monitor.md) and
  [Azure Monitor runbook](../../runbooks/azure-monitor.md). An evidence verifier read the
  cited pages on 2026-12-10. The runbook has not been run.
- [ADR catalogue](../../standards/decisions/README.md). No Monitor-specific
  accepted ADR.
- [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars):
  opened and checked 2026-12-08.
- [Azure Monitor overview](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/overview):
  checked by the author on 2026-12-08, with no independent design review
  recorded. The check covers the limited claims in SRC-003.
- [SRC-005] — [HTTP Data Collector API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-collector-api):
  checked 2026-12-08.

## Appendix: traceability records

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and MON-DEC-001–007 | This design v0.1, from the request and repository sources above. Enterprise source of truth unverified. | MON-REQ-001–005. Platform owner to agree criteria and decision authority. |
| Pattern and component | SRC-004. Central monitoring, workspace and diagnostic-setting components exist. Alert-rule and action-group modules are missing. | MON-REQ-001–005. Engineering to confirm revision and integration. |
| Guardrails and controls | SRC-002 files, working-tree revision unverified. [Control inventory](../../../infra/policy-as-code/README.md). | MON-REQ-002, 004–005. Policy owner to establish applicable coverage. |
| Deployment, tests and evidence | [11 December workspace test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md) covers only a workspace configuration, lock and drift. No integrated monitoring deployment result. | MON-REQ-001–005. Engineering and operations to supply integration evidence. |

No shared machine-readable traceability model, or agreed single record across
artefacts, was identified. The repository owner must confirm provenance,
revision and source of truth. Links and IDs do not prove implementation.
