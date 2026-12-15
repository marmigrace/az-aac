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
| Maturity | Guidance. Diagnostic-setting and workspace modules exist. The [workspace test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md) covers selected settings, lock and drift. There is no integrated alerting deployment. Workspace controls are partial; see the [private workspace pattern](private-log-analytics-workspace.md). |
| Version | 0.2 |
| Domain | Management |
| Owner | Monitoring platform owner (recommended role; not appointed) |
| Last reviewed | Technical comparison on 2026-12-13. See the [source excerpts](../../../sources/claims/central-monitoring.yaml). Deployment and owner acceptance remain open. |

## Purpose and selection

Provide a baseline Log Analytics workspace with alerting that teams send
telemetry to. It does not design application instrumentation, a SIEM or
incident processes. Platform context is in the
[Azure Monitor platform reference architecture](../../reference-architectures/management/azure-monitor-platform.md).

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Fewest workspaces that meet needs | [Start with one workspace](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design); split for a recorded reason | For example tenant, region, ownership, billing, retention, access or resilience can justify more. Separating operational from security data and commitment tiers are other reasons. |
| Resource logs are collected | [Diagnostic settings per resource](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings); they are not collected by default | More categories cost more. |
| Controlled access. Check role assignments separately from encryption and TLS. | Role-based access, with resource-context or table-level access as needed | Workspace-wide read exposes all data. |
| Private access, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Assess an [Azure Monitor Private Link Scope](https://learn.microsoft.com/azure/azure-monitor/fundamentals/private-link-security) | Apply LAW-STD-007. Verify private DNS from each client and record named GR-001 exceptions. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Require its four tag keys on taggable resources | Operators supply approved values. |

### When to use

Use it where several teams can share a workspace and agree access, retention,
alert ownership and cost allocation.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Data that must not share a boundary | Residency, ownership or tenant rules conflict | Separate workspaces |
| SIEM design | Security operations needs its own decisions and pricing assessment | A security design |
| Long-term archive as the only purpose | A workspace is priced and designed for querying | Assess storage export |
| Using a daily cap to control routine cost | Collection of all billable data, including security data, stops when it is reached. Tables on the Auxiliary plan are an exception | Collect less and filter at ingestion |

### Use cases

Illustrative, none tested:

- Platform and workload resource logs queried in one place.
- Shared alert routing with workload-owned alert content.

## Logical diagram

**Central monitoring with Azure Monitor and Log Analytics, logical view.** Maturity: guidance; not deployed. Version 0.2,
2026-12-08; owner as above. [Source](../../diagrams/central-monitoring-logical.mmd).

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

Legend: module available does not mean deployed. External dependencies and
unbuilt alerting are labelled. Subgraphs mark responsibility and network boundaries.

Text description: resources and machines send telemetry through diagnostic
settings and data collection rules to a workspace. Alert rules evaluate data
and trigger action groups, which notify external incident tooling. A private
link scope is an optional path.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Workspace | Log Analytics workspace | Stores and queries logs | Required | Monitoring platform |
| Collection | Diagnostic settings, data collection rules | Selects and routes telemetry | Required | Resource owners |
| Alerting | Azure Monitor alert rules and action groups | Detects and notifies | Required | Platform and workload owners |
| Private connectivity | Private Link Scope, private endpoint, DNS | Private ingestion and query | Verify each path under LAW-D03 and LAW-STD-007 | Network owner |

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
| Private link scope and DNS | Network owner | Use [one scope for networks that share DNS](https://learn.microsoft.com/azure/azure-monitor/fundamentals/private-link-security); apply LAW-STD-028 and test outbound restrictions separately. |
| Incident tooling and on-call | Operations owner | Test notification end to end. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Separate diagnostic setting and workspace components. Alert automation is outside this profile. |
| Terraform component | [`infra/terraform/modules/management/diagnostic-setting/`](../../../infra/terraform/modules/management/diagnostic-setting/README.md) creates one diagnostic setting on an existing resource, for a workspace only. The workspace comes from the [Log Analytics workspace module](../../../infra/terraform/modules/management/log-analytics-workspace/README.md). A `monitor/` module for alert rules and action groups is a planned path and does not exist |
| Version or revision | Workspace component and separate diagnostics evidence exist. No complete central monitoring composition or alert-delivery test. |
| Preconfigured baseline | Workspace module sets selected access, network and tag settings. Role assignments, cap and ingestion alerts, AMPLS and integrated routing remain external. |

### Deployment entrypoint

The [diagnostic-setting example](../../../infra/terraform/examples/diagnostic-setting/README.md) targets an existing vault and workspace.
It sends AuditEvent records. The [workspace example](../../../infra/terraform/examples/log-analytics-workspace/README.md) has separate state.
Run both sets of mock tests independently. Prove ingestion by locating a test operation in the destination and verify alert receipt separately.
The table describes the wider alerting design.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| Name, location, resource group, tags | Required | Not designed | Residency and cost allocation |
| Retention, workspace and table level | No value chosen | [Service ranges apply](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure) | Obligations and cost |
| Daily cap | None | Optional safeguard | Budget |
| Access control mode | No value chosen | Resource or workspace permissions; workspace permissions only | Data sensitivity |
| Action group receivers | Required | Not designed | Alert ownership |

The component modules have outputs; no composition-level output contract exists. A change to the baseline above needs architecture review.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Single workspace | Default | Zone and region behaviour not assessed; unverified | Separate diagnostic-setting and workspace examples |
| Multiple workspaces | A design criterion requires it | Depends on placement; unverified | Not designed |
| Dual ingestion to a second region | Data must be available during a region failure | Alerts and workbooks do not switch automatically | Not designed |
| Private Link Scope | Monitoring traffic must be private | Unverified | Not designed |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | A [daily cap stops collection](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap) of all billable data types, security data included (tables on the Auxiliary plan are an exception), and can blind alerts and security monitoring. Data collected above the cap is still billed, so the cap is not a hard cost limit. |
| Security | Logs can hold sensitive data; control access and avoid collecting secrets. |
| Cost Optimization | Collect only needed categories; filter with transformations; set [retention per table](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure). |
| Operational Excellence | Every alert needs an owner and response; review noise. |
| Performance Efficiency | Query and alert needs are a gap. Collection has latency. |
| Identity | Resource-context access lets resource readers see their logs unless changed. |
| Network | Private link is optional and not designed. |
| Data | Classification, residency and retention values are gaps. |
| Operations | Include Service Health and workspace health alerts; not designed. |

## Before adoption

Review AZMON-STD-003 and LAW-STD-013 together where regional continuity is required.
The patterns do not provide that design. AZMON-STD-011 still needs a tested silence signal per sender.
AZMON-STD-019 still needs reviewed alert and action group code.
Record any decision to depart from these recommendations and retain the interim checks until replacement tests pass.

## Requirement inheritance

Standard: [Azure Monitor platform](../../standards/azure-monitor.md). It covers the
shared link to the workspace, diagnostic settings and alert routing. The workspace itself
meets the [Log Analytics workspace standard](../../standards/log-analytics.md), recorded in
the [private workspace pattern](private-log-analytics-workspace.md), and those lines are not
repeated here. Inherited here means a section of this pattern or a task in the
[runbook](../../runbooks/azure-monitor.md) delivers it, not that it is met. Guardrail
coverage is in the [coverage register](../../standards/all-resources/coverage.yaml).
AZMON-STD-004 is Excepted only once a person records the acceptance, and none is recorded
(Known limitations).

| ID | Disposition | Reason |
| --- | --- | --- |
| AZMON-STD-001 | Inherited | Restricted destinations: Operations section and [Onboard a source](../../runbooks/azure-monitor.md#onboard-a-source), step 4. It applies only to an Event Hubs or storage destination. The module sends to a workspace only. |
| AZMON-STD-002 | Inherited | Write access: the identity owner sets the limit in [Platform setup](../../runbooks/azure-monitor.md#platform-setup), step 1. Prerequisites, step 4, checks it and [Review drift](../../runbooks/azure-monitor.md#review-drift), step 4, repeats the check. No code assigns roles. |
| AZMON-STD-003 | Not followed | Region failure: not designed (Implementation variants). Alerts that must survive a region failure need a separate design. |
| AZMON-STD-004 | Inherited | The owner must supply alert rules and action groups in code before adoption or record a dated exception. No acceptance is recorded. The runbook's Prerequisites, step 3, makes the first dated export. |
| AZMON-STD-005 | Inherited | Recovery rehearsal: [Recover monitoring](../../runbooks/azure-monitor.md#recover-monitoring), last step. The interval is an input. |
| AZMON-STD-006 | Inherited | Diagnostic setting to the workspace: Golden component and Operations section, and Onboard a source, steps 6 to 8. |
| AZMON-STD-007 | Inherited | Resource-specific tables: Onboard a source, step 6. The module input is `log_analytics_destination_type`. |
| AZMON-STD-008 | Inherited | Log categories: Onboard a source, step 5. The example requests Key Vault AuditEvent. Check each resource and destination before relying on a category. |
| AZMON-STD-009 | Inherited | Alert routing: Components table (Alerting) and Onboard a source, step 9. |
| AZMON-STD-010 | Inherited | Alert owner and response: Design considerations (Operational Excellence) and Onboard a source, step 9. |
| AZMON-STD-011 | Not followed | Source-silence alert: no verified signal exists and no alert is built. Until the owner records a signal, the manual check in [Check monitoring](../../runbooks/azure-monitor.md#check-monitoring), step 1, stands in, as Onboard a source, step 9, says. |
| AZMON-STD-012 | Inherited | Action group test: Check monitoring, step 2. The interval is an input. |
| AZMON-STD-013 | Inherited | Onboarding record: Onboard a source, step 1. |
| AZMON-STD-014 | Inherited | Workspace count: Purpose and selection, first row. Onboard a source, step 3, records each reason. |
| AZMON-STD-015 | Inherited | Setting removed before the resource: Operations section and [Remove or disable a diagnostic setting](../../runbooks/azure-monitor.md#remove-or-disable-a-diagnostic-setting), step 3. |
| AZMON-STD-016 | Inherited | Approver for removal: Remove or disable a diagnostic setting, step 1. |
| AZMON-STD-017 | Inherited | Retired source: Remove or disable a diagnostic setting, step 5. |
| AZMON-STD-018 | Inherited | Legacy senders: Onboard a source, step 2, and Check monitoring, step 4. The reference architecture lists them. |
| AZMON-STD-019 | Not followed | Reviewed infrastructure code: diagnostic settings go through the module in [Onboard a source](../../runbooks/azure-monitor.md#onboard-a-source), step 6. Alert rules and action groups have no code, so the dated export stands in. No complete alerting configuration has been planned or applied. |
| AZMON-STD-020 | Inherited | Fixed setting name: Onboard a source, step 6, and [Change a diagnostic setting or alert routing](../../runbooks/azure-monitor.md#change-a-diagnostic-setting-or-alert-routing), step 2. |
| AZMON-STD-021 | Inherited | Test after a change: Change a diagnostic setting or alert routing, step 5. |
| AZMON-STD-022 | Inherited | Drift review: [Review drift](../../runbooks/azure-monitor.md#review-drift). The interval is an input. |
| AZMON-STD-023 | Inherited | Cost allocation: the finance owner records the rule in Platform setup, step 2, and Check monitoring, step 5, uses it. The rule is an input. |
| AZMON-STD-024 | Inherited | The operations owner reviews suppression rules in [Checks for other standard lines](../../runbooks/azure-monitor.md#checks-for-other-standard-lines). This pattern creates no alert processing rule. |
| AZMON-STD-025 | Inherited | The operations owner gives each log search alert rule a managed identity ([Checks for other standard lines](../../runbooks/azure-monitor.md#checks-for-other-standard-lines)). No code creates alert rules. |
| AZMON-STD-026 | Not applicable | This pattern provisions no Application Insights resource. If you add one, the line applies and needs its own design. |
| AZMON-STD-027 | Not applicable | This pattern provisions no Application Insights resource. If you add one, the line applies and needs its own design. |
| AZMON-STD-028 | Inherited | It applies only to a Storage or Event Hubs destination. The module sends to a workspace only. The resource owner checks the region of any other destination ([Checks for other standard lines](../../runbooks/azure-monitor.md#checks-for-other-standard-lines)). |

## Guardrail lifecycle mapping

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md): private ingestion and query, or recorded exception | Workspace: `CKV_AAC_LAW_001` exists (public network access for query and ingestion `Disabled`). Diagnostic settings, alert rules, action groups and the private link scope: missing | Workspace: `opa/log-analytics` GR_001 and tests exist. The others: missing | Workspace: `azure-policy/log-analytics` definition exists. Assignment not checked here. The others: none | Workspace: see the [private workspace pattern](private-log-analytics-workspace.md) and [LogAnalytics.md](../../../infra/policy-as-code/LogAnalytics.md). Rest is a gap. Owners: network and policy |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encrypted transport and least-privilege access | Missing | Policy and tests missing | No definition or assignment | Gap; security and policy owners. LogAnalytics.md says no GR-002 workspace check exists |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): four required tags | Workspace: `CKV_AAC_LAW_003` exists. Alert rules and action groups: missing | Workspace: `opa/log-analytics` GR_003 and tests exist. The others: missing | Workspace: `azure-policy/log-analytics` definition exists. Assignment not checked here. The others: none | Workspace: see the private workspace pattern and LogAnalytics.md. Rest is a gap. Owners: governance and policy |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md): workspace default retention (LAW-STD-017) | Workspace: `CKV_AAC_LAW_007` exists (30 to 730 days). Alert rules and action groups: missing | Workspace: `opa/log-analytics` GR_007 and tests exist. The others: missing | Workspace: `azure-policy/log-analytics` definition exists. Assignment not checked here. The others: none | Workspace retention only. Event delivery, alerts and other senders remain gaps. Owners: operations and policy |

No policy check exists for diagnostic settings, alert rules or action groups. Policy-as-code
exists for the workspace only. OPA and Checkov ran against the real workspace
plan in the [11 December Azure test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md),
while Azure Policy definitions have not been assigned or evaluated in Azure. Runtime compliance, drift
monitoring and exception handling are not set up. Follow each guardrail's exception rules.

## Tests and validation

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Collection | A test resource's logs arrive; an unconfigured category does not | Not run | Monitoring platform |
| Access | Authorised query succeeds; unauthorised table or resource is denied | Not run | Security owner |
| Alerting | Test condition notifies the named receiver | Not run | Operations owner |
| Retention and cap | Settings match the approved values; cap alert fires | Not run | Monitoring platform |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | Gap; no controls for diagnostic settings, alert rules or action groups. Workspace controls are in LogAnalytics.md | Policy engineer |

## Operations

Review ingestion volume, cost, retention, access and diagnostic coverage.
Maintain [alert rules and action groups](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview);
fired alerts are kept for 30 days, so keep incident records elsewhere. Delete
diagnostic settings before deleting, renaming or moving a resource. Where
diagnostic settings write to Storage or Event Hubs destinations with virtual network rules, require the trusted-services bypass and GR-001 approval.
Without that approval, select another supported destination. Verify delivery of a fresh diagnostic event to the intended destination.
The workspace-only module cannot establish either restricted-destination path (AZMON-STD-001).
The [Azure Monitor runbook](../../runbooks/azure-monitor.md) covers onboarding,
change, removal, monitoring, drift review and recovery. No step has been tested.

## Known limitations

- Diagnostic-setting and workspace modules and component evidence exist. No
  alert-rule or action-group module, integrated entrypoint, or end-to-end alert
  and monitoring test. Workspace controls are partial.
- AZMON-STD-004 is Excepted only once the operations owner accepts the dated export as an
  interim control and supplies the date by which code replaces it. That acceptance is not
  recorded here, so the line is not met.
- AZMON-STD-019 is Not followed for alert rules and action groups until code exists.
- AZMON-STD-003 is Not followed. Alerts during a region failure are not designed.
- AZMON-STD-011 is Not followed. No source-silence signal is chosen or built.
- No agreed retention, alert thresholds, recovery targets or cost estimate.
- Application Insights, metrics workspaces for Prometheus, Microsoft Sentinel
  and private link are not designed. The Application Insights follow-up must target
  workspace-based Application Insights resources, because classic Application Insights
  is retired.

## Related artefacts and sources

- [Azure Monitor platform reference architecture](../../reference-architectures/management/azure-monitor-platform.md),
  [standard](../../standards/azure-monitor.md) and [runbook](../../runbooks/azure-monitor.md)
- [Management patterns](README.md)
- Microsoft Learn pages used to check the design on 2026-12-13:
  [Workspace design](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design),
  [Diagnostic settings](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings),
  [Data retention](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure),
  [Daily cap](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap),
  [Alerts overview](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview),
  [Private Link for Azure Monitor](https://learn.microsoft.com/azure/azure-monitor/fundamentals/private-link-security).
