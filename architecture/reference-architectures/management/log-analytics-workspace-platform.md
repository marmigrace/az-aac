---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-12
---

# Log Analytics workspace reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance with one recorded component test, without end-to-end verification |
| Version | 0.1 |
| Scope | Azure Monitor Logs storage, access, private paths, retention, recovery and cost |
| Review | Targeted source review, 12 December 2026. Independent acceptance outstanding |
| Owner | Adopting organisation's monitoring platform owner |

## Purpose and scope

Use this architecture to choose and govern the log store for a shared monitoring
service. It complements [Azure Monitor platform](azure-monitor-platform.md),
which covers collection, alerts and operational response. It is not an Azure
Monitor workspace for Prometheus metrics. It does not design Microsoft Sentinel,
complete DCR topology or alert rules.

Start with the [resource standard](../../standards/log-analytics.md) and select
the [private workspace pattern](../../patterns/management/private-log-analytics-workspace.md)
if its prerequisites and access boundaries fit.

## Adoption decisions

| Decision | Recommended starting point and alternative | Trade-off |
| --- | --- | --- |
| LAW-D01: placement and tenancy | One workspace per compatible data, administration and recovery boundary. Split by residency, security, cost attribution or independent recovery when required. | Sharing reduces administration but increases exposure and shared outage impact. |
| LAW-D02: data authorisation | Require workspace permissions as in the private pattern. Choose resource-context permissions only where resource readers may see associated logs. | Shared sensitive data may require a separate workspace. |
| LAW-D03: connectivity | Disable public query and ingestion and local auth and use a supported private client path. Assess service-managed diagnostic delivery separately. | A private-only baseline can break incompatible clients or features. |
| LAW-D04: tables and retention | Retention per data class. Use Analytics for operational detection. Assess Basic or Auxiliary for appropriate lower-cost use. | Lower ingestion cost can change query, alert and recovery capabilities. |
| LAW-D05: resilience | Choose region, zone support, recovery paths and deletion protections from the adopter's objectives. | Replication and independent copies cost more and are not interchangeable. |
| LAW-D06: cost | Forecast volume and query/retention cost. Daily cap only as a safeguard where accepted. | A cap can blind monitoring and is not a hard billing limit. |

Microsoft describes single and multiple workspace criteria in its
[workspace architecture guidance](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design).
Region, subscription, targets, data classifications and budgets are adopter inputs.

## Logical architecture

**Log Analytics workspace, logical view.** Guidance, 12 December 2026.
[Editable Mermaid source](../../diagrams/log-analytics-workspace-platform-logical.mmd).

```mermaid
flowchart LR
  subgraph clients["External workload and operator boundaries"]
    res["Azure resource"]
    sender["Supported telemetry sender"]
    reader["Authorised query client"]
  end
  subgraph vnet["Connected virtual network (external)"]
    dns["Private DNS"]
    pe["Private endpoint"]
  end
  subgraph svc["Azure Monitor managed service boundary"]
    ampls["Azure Monitor Private Link Scope"]
    workspace["Log Analytics workspace"]
    tables["Analytics or Basic tables"]
  end
  auth["Microsoft Entra ID"]
  audit["Optional: approved independent audit or export destination"]
  res -->|"diagnostic setting via Microsoft channel"| workspace
  sender -->|"supported private ingestion"| pe
  reader -->|"private query"| pe
  sender -->|"resolve endpoint"| dns
  reader -->|"resolve endpoint"| dns
  sender -->|"token where supported"| auth
  reader -->|"authenticate"| auth
  pe -->|"Private Link"| ampls
  ampls -->|"includes workspace"| workspace
  workspace -->|"store logs"| tables
  workspace -.->|"configured audit or selected export"| audit
```

The managed workspace is outside the subnet. The private endpoint connects to
the Azure Monitor Private Link Scope (AMPLS), which includes the workspace.
Private DNS resolves supported endpoints. Collection rules, grants, alerts
and export destinations are external to the module. Dashed paths are optional.
Rendered visual review is pending.

## Identity and data access

Follow [Microsoft's access guidance](https://learn.microsoft.com/azure/azure-monitor/logs/manage-access).
Workspace-context queries may see all rows in permitted tables. Resource-context
queries use associated resources, only support Analytics tables and require
records associated with the resource.

| Persona | Recommended access |
| --- | --- |
| Workload operator | Narrow table or resource access according to LAW-D02. No blanket shared-workspace read. |
| Central operations | Explicit access to approved workspaces and tables. Separate change and read permissions. |
| Security investigator | Restricted security data access. Use separate workspaces when shared isolation is unproven. |
| Platform deployer | Narrow management permissions. Management rights do not demonstrate data isolation. |
| Recovery operator | Independently available authorised permissions at the containing scope. |

The workspace module defaults resource-only permissions and local authentication
to off. [Granular RBAC guidance](https://learn.microsoft.com/azure/azure-monitor/logs/granular-rbac-log-analytics)
requires workspace permissions mode for resource-context condition enforcement,
yet the access overview contains contradictory wording about that mode.
Do not assert row isolation from the mode or condition alone. Test allowed and
denied queries in both contexts, including inherited roles. Separate sensitive
workspaces if isolation cannot be demonstrated. Exported data does not retain
source ABAC conditions. Protect destinations separately. Protected tables are
preview in the access overview. Do not rely on them as the only protection.

## Private connectivity

The [AMPLS design guidance](https://learn.microsoft.com/azure/azure-monitor/fundamentals/private-link-design)
calls for one scope per shared DNS boundary. Inventory DNS consumers before adding
a scope. The workspace module does not create it.

- Use Private Only for applicable paths after all required resources join
  the scope. Open mode permits access to public resources outside it.
- Workspace ingestion uses resource-specific endpoints and does not follow
  AMPLS access modes. Restrict public egress separately where needed.
- Diagnostic settings deliver through a Microsoft service channel rather than
  the client's private endpoint. Workspace public-access flags do not govern it.
- Azure Resource Manager-based queries cannot use Azure Monitor Private Link.
  Assess Logic Apps connectors, VM insights, Container insights and log-based
  Application Insights charts. Choose an approved exception or supported alternative.
- Test local-authentication compatibility, DNS and access for every sender
  and reader. For workspace-based Application Insights assess both resources.

Test denied public queries, denied unapproved egress, expected diagnostic arrival
and each supported client path. Private connectivity does not replace authorisation.

## Table plan, retention and cost

Use the [retention guide](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure).
Workspace default retention applies to inheriting Analytics tables. Explicit
table settings are separate.

| Plan | Use | Design constraint |
| --- | --- | --- |
| Analytics | Operational detection and interactive queries | Analytics retention up to two years. Older retained data requires a search job. |
| Basic | Eligible lower-touch logs | 30-day query window. Check supported query, alert and search operations. |
| Auxiliary | Appropriate infrequently queried data | Assess separately. The repository's module and workspace replication do not support this plan. |

Specify total retention per table. Microsoft documents up to 12 years. Check
ingestion, retention, queries, export, replication and alert costs for the actual
data mix. The module accepts Analytics and Basic and does not expose pricing-tier
selection. Module validation does not establish all service configurations.

The [daily cap documentation](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap)
warns that billable Analytics and Basic ingestion stops at the cap. Auxiliary
is exempt. Excess data can be ingested and billed before enforcement. For
workspace-based Application Insights the lower of its own and workspace caps
applies. Forecast peak and incident volumes, filter unnecessary records at
supported collection points, alert before the cap and monitor source silence
independently. Use the cap only where interruption is accepted.

## Availability, recovery and irreversible changes

Use [Azure Monitor Logs reliability guidance](https://learn.microsoft.com/azure/reliability/reliability-monitor-logs)
to select supported regions and zone capabilities.

| Failure or change | Design response |
| --- | --- |
| Zone outage | Confirm regional capability and any dedicated-cluster prerequisite. Verify ingestion and query behaviour against objectives. |
| Regional outage | Compare replication, independent dual ingestion and selected export. Replication requires manual switching, excludes Auxiliary and does not automatically replicate alerts. Test secondary paths, DCRs, alerts and switchback. |
| Soft delete | Recover within 14 days with required write permissions at resource group or subscription. Reinstall solutions and recreate linked services. Verify paths, grants, collection and alerts. |
| Permanent delete | No recovery. Authorised deletion and a separate retained copy where required. |
| Retention reduction | Review affected tables and export before apply. Shortening total retention allows a 30-day grace period. A strict immediate 30-day purge is irreversible. |
| Terraform replacement | Stop on replacement or destruction. A new workspace is not a backup of the old one. |

See [delete and recover](https://learn.microsoft.com/azure/azure-monitor/logs/delete-workspace).
Soft-delete recovery restores retained data and configuration but is not a
point-in-time restore or regional recovery design.

## Standards, implementation and evidence

| Concern | Implementation | Evidence and boundary |
| --- | --- | --- |
| LAW-STD-002, 003, 005, 006 | Access mode, local auth and public query/ingestion in [module](../../../infra/terraform/modules/management/log-analytics-workspace/README.md) | Settings read back in the 11 December run. Client paths were not tested. |
| LAW-STD-007–009, 028 | AMPLS, endpoints, DNS and scope membership | External dependencies, not created or tested. |
| LAW-STD-016, 017, 023, 027 | Delete lock, retention, cap and tags | Selected live settings and ordinary delete-lock test passed. |
| LAW-STD-010, 011, 019, 025 | Query audit, alerts, export and collection | Supply and test separately. |
| GR-001, GR-003, GR-007, LAW-STD-016/017 | [Partial Checkov, OPA and Azure Policy controls](../../../infra/policy-as-code/LogAnalytics.md) | GR-007 checks default retention from 30 to 730 whole days. Approved retention, table overrides, source delivery and alerts need separate evidence. No live assignment is proved. |

The [example root](../../../infra/terraform/examples/log-analytics-workspace/README.md)
and [11 December workspace test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md) are the starting implementation and evidence.
The test used 30 days' retention and a 1 GB cap as test inputs, sent no data,
and detected and corrected local authentication drift (LAW-STD-003). Do not
adopt those values as production targets. The old run did not exercise the later GR-007 control.
Use the [current guardrail coverage register](../../standards/all-resources/coverage.yaml) for its contribution and gaps. Review pinned Azure Verified Module
version and sensitive state handling before use.

## Well-Architected assessment

| Pillar | Design response | Verify |
| --- | --- | --- |
| Reliability | Regional options, deletion protection, independent copies where needed | Recovery, ingestion and alert continuity |
| Security | Explicit data authorisation, sensitive boundaries and private paths | Allowed/denied queries, public path tests, audit |
| Cost Optimization | Table plan, retention, attribution and cap monitoring | Actual cost and peak source volumes |
| Operational Excellence | IaC, drift checks, monitoring and named responders | Onboarding, change, restore and alert exercises |
| Performance Efficiency | Choose table plans and workspace boundaries from demand | Query latency, ingestion delay and peak volume |

## Operations and acceptance

Platform owners operate workspace configuration, costs, collection health
and recovery. Network and identity owners supply and validate paths and
grants. Workload owners supply source inventory, classification and sample
records. Security and operations approve retention, access and response.
Use the [runbook](../../runbooks/log-analytics.md).

- [ ] Confirm placement, data classes, owners, service limits and retention.
- [ ] Verify plan and as-built settings against the standard at the chosen revision.
- [ ] Prove ingestion for every source and denied data access in both query contexts.
- [ ] Test each private-link exception and independently monitored silence/cap alerts.
- [ ] Rehearse recovery and regional failure where required.
- [ ] Verify allocation and review destructive plans.
- [ ] Independently review sources, drawings and residual risk.

No adopter approval, full source verification or new live test is claimed.
