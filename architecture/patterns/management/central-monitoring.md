---
type: pattern
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Central monitoring with Azure Monitor and Log Analytics

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance only, no Terraform yet; no policy-as-code or tests exist |
| Version | 0.1 |
| Domain | [Management](../../capabilities/azure-domain-register.yaml) |
| Owner | Monitoring platform owner (recommended role; not appointed) |
| Last reviewed | 2026-12-08; documentation only |

## Purpose and selection

Provide a baseline Log Analytics workspace with alerting that teams send
telemetry to. It does not design application instrumentation, a SIEM or
incident processes. Platform context is in the
[Azure Monitor platform reference architecture](../../reference-architectures/management/azure-monitor-platform.md).

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Fewest workspaces that meet needs | [Start with one workspace](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design); split for a recorded reason | Tenant, region, ownership, billing, retention, access or resilience can justify more. |
| Resource logs are collected | [Diagnostic settings per resource](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings); they are not collected by default | More categories cost more. |
| Controlled access, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Role-based access, with resource-context or table-level access as needed | Workspace-wide read exposes all data. |
| Private access, [GR-001](../../guardrails/GR-001-network-isolation.md) | Assess an [Azure Monitor Private Link Scope](https://learn.microsoft.com/azure/azure-monitor/logs/private-link-security) | DNS changes affect other monitoring clients on the same network. Not decided. |
| Cost metadata, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Require its four tag keys on taggable resources | Operators supply approved values. |

### When to use

Use it where several teams can share a workspace and agree access, retention,
alert ownership and cost allocation.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Data that must not share a boundary | Residency, ownership or tenant rules conflict | Separate workspaces |
| SIEM design | Security operations needs its own decisions and pricing assessment | A security design |
| Long-term archive as the only purpose | A workspace is priced and designed for querying | Assess storage export |
| Using a daily cap to control routine cost | Collection of all billable data, including security data, stops when it is reached | Collect less and filter at ingestion |

### Use cases

Illustrative, none tested:

- Platform and workload resource logs queried in one place.
- Shared alert routing with workload-owned alert content.

## Logical diagram

**Central monitoring with Azure Monitor and Log Analytics, logical view.** Maturity: guidance; not deployed. Version 0.1,
2026-12-08; owner as above. [Source](../../diagrams/central-monitoring-logical.mmd).

```mermaid
flowchart LR
  resources["External: Azure resources and activity log"]
  agents["External: agent-monitored machines"]
  operators["External: operators and workload teams"]
  settings["External: diagnostic settings and data collection rules"]
  subgraph subnet["Trust boundary: private endpoint subnet (external, optional)"]
    pe["External: private endpoint"]
  end
  subgraph monitor["Trust boundary: Azure Monitor service"]
    law["Not in code: Log Analytics workspace"]
    alerts["Not in code: alert rules"]
    actions["Not in code: action groups"]
  end
  ampls["External: Azure Monitor Private Link Scope"]
  incident["External: incident tooling"]
  resources -->|"emit"| settings
  agents -->|"collect by rule"| settings
  settings -->|"send"| law
  operators -->|"query"| law
  law -->|"evaluated by"| alerts
  alerts -->|"trigger"| actions
  actions -->|"notify"| incident
  agents -.->|"private path"| pe
  pe -.->|"Private Link"| ampls
  ampls -.->|"includes"| law
  classDef notincode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class law,alerts,actions notincode
  class resources,agents,operators,settings,pe,ampls,incident external
```

Legend: "Not in code" is within the recommended component and is not in source.
"External" is supplied by someone else. Subgraphs mark trust boundaries.

Text description: resources and machines send telemetry through diagnostic
settings and data collection rules to a workspace. Alert rules evaluate data
and trigger action groups, which notify external incident tooling. A private
link scope is an optional path.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Workspace | Log Analytics workspace | Stores and queries logs | Required | Monitoring platform |
| Collection | Diagnostic settings, data collection rules | Selects and routes telemetry | Required | Resource owners |
| Alerting | Azure Monitor alert rules and action groups | Detects and notifies | Required | Platform and workload owners |
| Private connectivity | Private Link Scope, private endpoint, DNS | Private ingestion and query | Not decided | Network owner |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Azure resource | Workspace | Platform sends logs by diagnostic setting | Azure platform; configuring principal needs access to both |
| Machine | Workspace | Azure Monitor Agent sends per collection rule | HTTPS; identity to be designed |
| Operator | Workspace | Query | HTTPS; Microsoft Entra ID and Azure roles |
| Alert rule | Action group | Notify | Per action type |

## Assumptions, dependencies and constraints

Platform metrics and the activity log are
[collected automatically](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings); a diagnostic setting
sends them elsewhere. A resource can have up to five diagnostic settings.
Most resources can send only to a workspace in the
[same tenant](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design).

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Telemetry inventory and volume | Workload owners | Needed for cost and retention; unknown now. |
| Access model | Identity and security owners | Test allowed and denied queries. |
| Private link scope and DNS | Network owner | Use [one scope for networks that share DNS](https://learn.microsoft.com/azure/azure-monitor/logs/private-link-security); choose open or private-only access modes. |
| Incident tooling and on-call | Operations owner | Test notification end to end. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Guidance only, no Terraform yet |
| Terraform component | `infra/terraform/modules/management/monitor/` (path in the domain register; does not exist) |
| Version or revision | Gap: no code |
| Preconfigured baseline | Recommended, not in code: one workspace, role-based access, an alert for daily cap if one is set, an ingestion alert, GR-003 tags |

### Deployment entrypoint

Gap for every field: root configuration or deployment mechanism,
Terragrunt orchestration, prerequisites, state and migration, deployment steps
and verification evidence. Nothing has been run. Parameter types, defaults and
validation below are not designed.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| Name, location, resource group, tags | Required | Not designed | Residency and cost allocation |
| Retention, workspace and table level | No value chosen | [Service ranges apply](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure) | Obligations and cost |
| Daily cap | None | Optional safeguard | Budget |
| Access control mode | No value chosen | Resource or workspace permissions; workspace permissions only | Data sensitivity |
| Action group receivers | Required | Not designed | Alert ownership |

No outputs exist in code. A change to the baseline above needs architecture review.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Single workspace | Default | Zone and region behaviour not assessed; unverified | Guidance only, no Terraform yet |
| Multiple workspaces | A design criterion requires it | Depends on placement; unverified | Not designed |
| Dual ingestion to a second region | Data must be available during a region failure | Alerts and workbooks do not switch automatically | Not designed |
| Private Link Scope | Monitoring traffic must be private | Unverified | Not designed |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | A [daily cap stops collection](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap) of all billable data types, security data included, and can blind alerts and security monitoring. Data collected above the cap is still billed, so the cap is not a hard cost limit. |
| Security | Logs can hold sensitive data; control access and avoid collecting secrets. |
| Cost Optimization | Collect only needed categories; filter with transformations; set [retention per table](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure). |
| Operational Excellence | Every alert needs an owner and response; review noise. |
| Performance Efficiency | Query and alert needs are a gap. Collection has latency. |
| Identity | Resource-context access lets resource readers see their logs unless changed. |
| Network | Private link is optional and not designed. |
| Data | Classification, residency and retention values are gaps. |
| Operations | Include Service Health and workspace health alerts; not designed. |

## Requirement inheritance

No requirement register exists for this service, so this pattern has no
`central-monitoring.requirements.yaml`. This is a gap. The table in Purpose and selection
lists recommended needs, not registered requirements.

## Guardrail lifecycle mapping

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../guardrails/GR-001-network-isolation.md): private ingestion and query, or recorded exception | Missing | Policy and tests missing | No definition or assignment | Gap; network and policy owners |
| [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encrypted transport and least-privilege access | Missing | Policy and tests missing | No definition or assignment | Gap; security and policy owners |
| [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): four required tags | Missing | Policy and tests missing | No definition or assignment | Gap; governance and policy owners |

No check runs at any stage. Runtime compliance, drift monitoring and exception
handling are not set up; follow each guardrail's exception rules.

## Tests and validation

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Collection | A test resource's logs arrive; an unconfigured category does not | Not run | Monitoring platform |
| Access | Authorised query succeeds; unauthorised table or resource is denied | Not run | Security owner |
| Alerting | Test condition notifies the named receiver | Not run | Operations owner |
| Retention and cap | Settings match the approved values; cap alert fires | Not run | Monitoring platform |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | Gap; no controls | Policy engineer |

## Operations

Review ingestion volume, cost, retention, access and diagnostic coverage.
Maintain [alert rules and action groups](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview);
fired alerts are kept for 30 days, so keep incident records elsewhere. Delete
diagnostic settings before deleting, renaming or moving a resource. Where
diagnostic settings write to a network-restricted Event Hubs namespace or
storage account, assess the trusted-services bypass under GR-001.
No runbook exists (gap).

## Known limitations

- No component, entrypoint, controls or tests.
- No agreed retention, alert thresholds, recovery targets or cost estimate.
- Application Insights, metrics workspaces for Prometheus, Microsoft Sentinel
  and private link are not designed.

## Related artefacts and sources

- [Azure Monitor platform reference architecture](../../reference-architectures/management/azure-monitor-platform.md)
- [Management patterns](README.md)
- Microsoft Learn, opened 2026-12-08 and not verified in a deployment:
  [Workspace design](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design),
  [Diagnostic settings](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings),
  [Data retention](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure),
  [Daily cap](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap),
  [Alerts overview](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview),
  [Private Link for Azure Monitor](https://learn.microsoft.com/azure/azure-monitor/logs/private-link-security).
