---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure portal dashboards platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; management domain
with identity and governance dependencies. Owner and review unverified.

Use [Azure portal dashboards](https://learn.microsoft.com/azure/azure-portal/azure-portal-dashboards)
for a shared operational view of Azure resources and quick access to day-to-day
tasks. A dashboard is a view. It is not an alerting service, a data store or
evidence that anyone is watching. Alerts and telemetry belong to the
[Azure Monitor platform](azure-monitor-platform.md).

The platform owner maintains shared dashboards and who can edit them. Consumers
own the content that describes their workloads and decide what to act on.
Audiences, required views and the operating split are inputs the adopting
organisation supplies.

## Capabilities and limits

From the [dashboard guide](https://learn.microsoft.com/azure/azure-portal/azure-portal-dashboards):

- Dashboards are private when created. Each user can have up to 100 private
  dashboards.
- A published dashboard is an Azure resource in a subscription and does not
  count towards that private limit.
- Tiles include metrics charts, pinned resource views and static Markdown.

From the [sharing guide](https://learn.microsoft.com/azure/azure-portal/azure-portal-dashboard-share-access):

- Azure role-based access control (RBAC) governs viewing and changing a
  published dashboard, and permissions are inherited from higher scopes.
- Each tile enforces access to the data it shows, so a person may open a
  dashboard and still not see some tiles.
- Publishing uses a resource group named `dashboards` unless you choose another.

Alternatives include Azure Monitor workbooks and
[dashboards with Grafana](https://learn.microsoft.com/azure/azure-monitor/app/app-insights-overview)
for application data. This outline does not compare them.

## Topology, flows and decisions

**Diagram placeholder:** operators, portal, published dashboard, resource group,
monitored resources and workspaces. No figure exists. Access to the dashboard
resource and access to the underlying data are separate checks.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| PD-D1 | Publish team dashboards to an agreed resource group with an owner; private copies are quicker but drift and are lost with their user. |
| PD-D2 | Grant view and edit access to groups, with few editors; this slows ad hoc changes. |
| PD-D3 | Keep shared dashboards as reviewed code and treat portal edits as temporary; code review adds effort. |
| PD-D4 | Do not put secrets, identifiers or sensitive notes in Markdown tiles; readers may be broader than the data on other tiles. |

PD-T1: a tile or note discloses information to a wider audience (PD-D2, PD-D4).
Security tests with a least-privileged reader.
PD-T2: a stale or partly hidden view is read as healthy. Operations checks that
critical conditions raise alerts independently of the dashboard.

## WAF and operations

Reliability: do not depend on a dashboard to detect failure. Security: review
role assignments and tile access (PD-D2). Cost Optimization: queries and the
data behind tiles may be charged; the cost effect is unverified here.
Operational Excellence: name an owner and review date for each shared dashboard
(PD-D1). Performance Efficiency: keep each dashboard to one audience and task.

Onboard a team by agreeing its views, group access and resource group. Review
dashboards when resources are retired, and delete those without an owner.

## Terraform and controls

Azure Verified Modules lists a
[Terraform resource module for portal dashboards](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/).
This repository implements no dashboard module, pattern or policy. Published
dashboards are resources, so check
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) tagging; coverage is
unverified.

## Sources and open items

PD-SRC-001: [create a dashboard](https://learn.microsoft.com/azure/azure-portal/azure-portal-dashboards)
and PD-SRC-002: [share dashboards with RBAC](https://learn.microsoft.com/azure/azure-portal/azure-portal-dashboard-share-access),
opened and checked 2026-12-08. The module index is outside Microsoft Learn,
checked the same day.

- PD-OPEN-001: operations owners agree audiences, ownership and review cycle.
- PD-OPEN-002: engineering establishes dashboard-as-code and policy coverage.
