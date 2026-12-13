---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Publish a read-only service health dashboard

Guidance version 0.1, 13 December 2026. Proposed owner is the management service owner. Azure tests have not run for this profile.

**A shared tile can reveal sensitive labels or queries. Retain a sanitised version of the previous layout.**

## Use this pattern?

Start with a private layout. Publish a separate reviewed dashboard to the operations group with read-only access for consumers.
[New dashboards are private by default](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboards).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/management/azure-portal-dashboards-platform.md) to check fit.
Operators need resource tiles, metrics, Markdown notes and links to portal tasks in one place.

| Outside this profile | Decision |
| --- | --- |
| Only Azure Monitor data is needed, where Microsoft recommends dashboards with Grafana first. Assess workbooks, Power BI or Azure Managed Grafana for richer analysis, business reporting or Grafana alerts. | Revisit the service choice with the workload owner before committing capacity. |

Estimate query frequency and underlying log retention against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Inventory every tile query, data scope, refresh interval and audience. Separate permission to edit layout from access to telemetry. | Management service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

A shared tile can reveal sensitive labels or queries. Retain a sanitised version of the previous layout.
Agree who may publish the shared view before granting edit access.

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Publish a read-only service health dashboard. The service owner checks the scope and operations checks the outcome.](../../diagrams/management-dashboards-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/management-dashboards-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Inventory every tile query, data scope, refresh interval and audience. Separate permission to edit layout from access to telemetry.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Inventory every tile query, data scope, refresh interval and audience. Separate permission to edit layout from access to telemetry.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Start with a private layout. Publish a separate reviewed dashboard to the operations group with read-only access for consumers.
4. Open the published view as a reader and as a user without source access. Verify time range and freshness against the underlying query.

## Requirement inheritance

Apply the [resource standard](../../standards/portal-dashboards.md) at the stated level. The [operating procedure](../../runbooks/portal-dashboards-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| PD-STD-001 | Inherited | [Operator check 001](../../runbooks/portal-dashboards-operations.md) applies. Inspect resource and inherited roles and test editor and reader access. |
| PD-STD-002 | Inherited | [Operator check 002](../../runbooks/portal-dashboards-operations.md) applies. Test allowed and denied access to each protected data source. |
| PD-STD-003 | Inherited | [Operator check 003](../../runbooks/portal-dashboards-operations.md) applies. Inspect source definition and successful redeployment to a test scope. |
| PD-STD-004 | Inherited | [Operator check 004](../../runbooks/portal-dashboards-operations.md) applies. Inspect linked alert rules and tested notification delivery. |
| PD-STD-005 | Inherited | [Operator check 005](../../runbooks/portal-dashboards-operations.md) applies. Inspect tile content, embedded links and approved data classification. |
| PD-STD-006 | Inherited | [Operator check 006](../../runbooks/portal-dashboards-operations.md) applies. Inspect ownership records and periodic review of queries and links. |
| PD-STD-007 | Inherited | [Operator check 007](../../runbooks/portal-dashboards-operations.md) applies. Inspect reviewed definition and representative query results. |
| PD-STD-008 | Inherited | [Operator check 008](../../runbooks/portal-dashboards-operations.md) applies. Inspect query usage where available and dependent cost records. |

## Run it

For a blank tile compare source access, resource references and time filters. Check that an editor did not publish a personal query dependency.
Use the [recovery procedure](../../runbooks/portal-dashboards-operations.md). Republish the last sanitised layout and retest as a reader. Remove sensitive content through the incident process if it was exposed.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/dashboards-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
