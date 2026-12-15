---
type: pattern
maturity: buildable
sources_checked: null
review_by: '2027-03-09'
---

# Private Log Analytics workspace

Buildable, version 0.2, 2026-12-09. Owner role: monitoring platform owner
(recommended, not appointed). The [11 December Azure test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md)
verified selected settings, lock and local-authentication drift. It sent no
telemetry and created no AMPLS, private endpoint, role grants or alerts.
Buildable is not proof of the complete private monitoring service. The
[module](../../../infra/terraform/modules/management/log-analytics-workspace/README.md)
wraps the Azure Verified Module `avm-res-operationalinsights-workspace` 0.7.0,
which is before version 1.0. No claim for this pattern is yet in
`sources/claims/`, so `sources_checked` stays null and every product statement
below rests on a linked Microsoft Learn page that was not quoted. Anything marked
unverified is still unchecked. Lines named LAW-STD-nnn are in the
[standard](../../standards/log-analytics.md).

## Data loss and one-way choices

Read this before you build. These choices lose data or cannot be undone.

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Permanent delete | The workspace and its data, with no recovery window. An ordinary delete is [soft](https://learn.microsoft.com/azure/azure-monitor/logs/delete-workspace) and recoverable for 14 days | Name an approver (LAW-STD-014). Use the lock (LAW-STD-016) |
| Soft-deleted name | The name stays reserved for 14 days while the workspace is soft-deleted | Recover it, or choose another name |
| Resource group delete | A workspace deleted with its resource group needs the group re-created before recovery. Whether the lock stops this is unverified | Lock the workspace and read destroy plans |
| Shorter retention | [Reducing total table retention](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure) has a 30-day grace period. On a 30-day workspace, `immediatePurgeDataOn30Days` makes removal at day 30 irreversible. | Obtain approval under LAW-STD-020 and verify any required copy under LAW-STD-019. |
| Table delete | Effects depend on the table type and plan. Do not assume a retention grace period applies to deletion, or that recreating a table restores its records | Match named approval to the affected table. Verify required copies and current deletion, recovery, billing and name-reuse rules before [removal](../../runbooks/log-analytics.md#remove-a-table) (LAW-STD-020) |
| Data purge | The purged data. It is destructive and cannot be reversed. Purge is limited to 50 requests an hour with a 30-day service level | Restrict Data Purger and Log Analytics Contributor, which both hold the purge action (LAW-STD-004) |
| Reaching the daily cap | New billable data stops, security data included, except Auxiliary plan tables. Nothing collected in that time can be recovered. The reset hour cannot be configured | Alert (LAW-STD-011), and also before the cap is reached. Do not use a [cap as routine cost control](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap) |
| Public ingestion off, or local authentication off | Logs from a sender that cannot use the private path or Entra ID are lost while it fails | Check every sender first (steps 2 and 5) |
| Commitment pricing tier | A 31-day commitment from selection or change. You can lower it for 6 hours after configuring. Until the period ends you cannot move to pay-as-you-go or a lower tier. A higher tier restarts the 31 days. The minimum is 100 GB a day. The module does not set the tier, so this is outside it | Compare the volume first (LAW-STD-026) |
| Region or name change | We infer a new workspace is needed and old logs do not move (unverified). The module replaces the workspace if `name` or `location` changes | Choose them before the first apply |

The lock does not stop a permanent delete by someone who can lift it. The
approval in LAW-STD-014 is a procedure and no technical control enforces it.
Owner question: which roles in your tenancy can lift a lock? Record them and
limit who holds them.

## Use this pattern?

You get the design for one Log Analytics workspace that is reached only over
private links. It follows the
[Log Analytics workspace standard](../../standards/log-analytics.md). The
settings it fixes are:

- Public network access off for query and for ingestion
  ([GR-001](../../standards/all-resources/GR-001-network-isolation.md)).
- The workspace added to an Azure Monitor Private Link Scope.
- Access by Azure role for groups, at the narrowest scope.
- Default retention, a delete lock and the four required tags
  ([GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md)).
- A diagnostic setting that sends the workspace's own audit logs somewhere.

You do not get the private link scope, private endpoint, DNS zones, senders, alert rules, a security monitoring design or a
regional recovery design. The
[central monitoring pattern](central-monitoring.md) says what to collect and
alert on, and leaves private access undecided. This pattern decides it for the
workspace. Platform context is in the
[Azure Monitor reference architecture](../../reference-architectures/management/azure-monitor-platform.md).

Use it when senders and operators have a private path to Azure and one
workspace suits your access, residency and cost boundaries.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| A sender has no private path | Turning off public ingestion drops its logs | Fix the path first, or record a GR-001 exception |
| A consumer queries through Azure Resource Manager, such as Logic Apps, VM insights or Container insights | These queries cannot use private link and need public query access, so they conflict with LAW-STD-005 | A recorded GR-001 exception for that consumer, or another way to read the logs |
| Data must not share a boundary | One workspace shares read access and cost | One workspace for each boundary, built with this pattern |
| You need security analytics | Microsoft Sentinel and its pricing are a separate design | A security design (none here) |
| You only need a long-term archive | A workspace is priced for querying | Assess data export to storage |
| You need Prometheus metrics | An Azure Monitor workspace is a different resource | Not designed here |

The main costs are ingestion by volume and table plan, retention beyond what is
included, data export, private endpoints, and possibly a dedicated cluster for
zone resilience in some regions (unverified, see the LAW-STD-012 gap). Pricing
was not checked.

### What you supply

The
[example root](../../../infra/terraform/examples/log-analytics-workspace/README.md)
takes these inputs. Pricing tier is not an input yet.

| Input | What to give | From |
| --- | --- | --- |
| Subscription, resource group, `location` | An existing resource group. The region is unverified as fixed, so treat it as fixed | Platform operator |
| `name` | A name that follows your convention. Naming limits are unverified | Platform operator |
| `tags` | Non-blank `cost_centre`, `owner`, `environment` and `data_classification` | Governance owner |
| `retention_in_days` | LAW-STD-017. No default. The module accepts 30 to 730 workspace days. Check the approved value and workspace pricing plan. Table overrides are separate. For Basic table inputs, omit analytics retention and check total retention separately | Approver |
| `daily_quota_gb` | LAW-STD-023. No default. Leave unset only by decision | Approver |
| Pricing tier | LAW-STD-026. Not an input. The module leaves Azure's `PerGB2018` | Cost owner |
| `resource_only_permissions_allowed`, `local_authentication_enabled` | LAW-STD-002 and LAW-STD-003. Both default to `false` | Identity and security owner |
| Private link scope ID, endpoint subnet, DNS zones | An existing scope for the shared DNS. See [private connectivity](../../reference-architectures/management/azure-monitor-platform.md#private-connectivity) | Network owner |
| Reader groups and approver group | Entra ID groups. No person is named here | Identity and security owner |
| Audit log destination | A workspace or other destination you approve | Monitoring owner |
| Action group, cost budget | Receivers who respond, and the figure from LAW-STD-022 | Monitoring owner |
| Deployer identity | Rights to create the workspace and a lock. Other rights are not defined | Identity and security owner |
| State backend | An approved remote backend, with separate state for each workspace | Platform operator |

## Logical diagram

**Private Log Analytics workspace, logical view.** Maturity: buildable, not
deployed. Version 0.2, 2026-12-09, owner as above.
[Source](../../diagrams/private-log-analytics-workspace-logical.mmd). Related:
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
(recommended, not accepted).

```mermaid
flowchart LR
  senders["External: Azure resources, agents and applications"]
  operators["External: operators and workload teams"]
  identity["External: Microsoft Entra ID and role assignments"]
  dns["External: private DNS zones"]
  arm["External: Azure Resource Manager and infrastructure code"]
  audit["External: audit log destination"]
  export["External: data export destination"]
  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["External: private endpoint"]
  end
  subgraph monitor["Trust boundary: Azure Monitor service, outside the subnet"]
    ampls["External: Azure Monitor Private Link Scope"]
    law["In code: Log Analytics workspace<br/>public query and ingestion off, lock, retention"]
  end
  senders -.->|"resolve names"| dns
  senders -->|"ingest, private path"| pe
  operators -->|"get token"| identity
  operators -->|"query, private path"| pe
  pe -->|"Private Link"| ampls
  ampls -->|"includes"| law
  arm -->|"manage workspace"| law
  law -.->|"Audit logs, only if set"| audit
  law -.->|"export rule, only if set"| export
  classDef incode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class law incode
  class senders,operators,identity,dns,arm,audit,export,pe,ampls external
```

Legend: "In code" is the workspace component this module defines (component-tested
in Azure on 11 December 2026).
"External" comes from someone else. Subgraphs are trust boundaries. In words,
senders and operators resolve names, reach the scope through a private endpoint
and so reach the workspace, while management goes through Azure Resource Manager.

## Assumptions, dependencies and constraints

This pattern assumes one region, one workspace and senders that can use private
links. Logs that diagnostic settings send use a
[private Microsoft channel](../../reference-architectures/management/azure-monitor-platform.md#private-connectivity),
so the workspace's public access settings do not control them (unverified).

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| A private link scope for the shared DNS, an approved endpoint and its DNS zones | Network owner | The Azure Monitor endpoints in the [design guidance](https://learn.microsoft.com/azure/azure-monitor/fundamentals/private-link-design) resolve to private addresses from each client network |
| A network path for operators and pipelines that query | Network owner | A test query succeeds from that network (step 8) |
| Groups and role assignments | Identity and security owner | Step 8 passes |
| An audit log destination, action group and budget | Monitoring owner | Steps 7 and 10 pass |
| An approved backend and subscription access | Platform operator | A saved plan exists (step 3). The module and example passed the standalone [11 December Azure test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md). Backend setup and private-link integration remain untested |
| A list of every sender | Workload owners | Each sender is on the list and has a private path |

## Build it

The Terraform in steps 3 and 4 passes mock-provider tests and passed the
standalone [11 December Azure component test](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md)
(plan, policy checks, apply, as-built, lock refusal, drift and destroy). The
other steps (private link scope, ingestion, query, alerts and recovery) are
untested. The command names and property
names in them have been checked against Microsoft Learn, but no command has been
run. No backend commands are supplied.

1. **Decide and record.** The platform operator records region, name, tags,
   retention, cap, pricing tier, groups and approvers. Compare existing
   workspaces with the [layout guidance](https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design).
   It worked if the new workspace has a recorded reason to exist, the zone
   behaviour of its region is recorded (LAW-STD-012) and the region failure
   decision is recorded (LAW-STD-013).
2. **List the senders.** Workload owners list every resource, agent and
   application that will send logs, and its private path. It worked if each
   sender has a path, or a recorded GR-001 exception (LAW-STD-006).
3. **Plan and check.** Start from the
   [example root](../../../infra/terraform/examples/log-analytics-workspace/README.md).
   It sets the items in step 6 and takes the inputs in the table above. Save the
   plan, read it, then apply that file once your change approval allows
   (LAW-STD-021).
   - Reject a plan that replaces or destroys the workspace, shortens retention
     or sets a permanent delete. No policy rule checks this.
   - It worked if the plan creates the workspace, lock, diagnostic setting and
     tags. After the apply, read the diagnostic setting back (not run):

     ```sh
     az monitor diagnostic-settings list --resource <workspace-id-output> -o table
     ```

     It worked if a setting with the audit category and your approved
     destination is listed (LAW-STD-010).
4. **Apply the saved plan.** For a new workspace with no senders, create it with
   public access already off. For an existing workspace, do step 5 first. A new
   workspace is unreachable for queries and ingestion from the moment it exists
   until the network owner finishes step 5. That is the intended state, not a
   fault. It worked if the apply finishes without error, and the settings read
   back through Azure Resource Manager, which public access does not block
   (inferred, untested):

   ```sh
   terraform output
   az monitor log-analytics workspace show \
     --resource-group <resource-group> --workspace-name <workspace-name> \
     --query "{state:provisioningState, query:publicNetworkAccessForQuery, ingest:publicNetworkAccessForIngestion}"
   ```

   Expected: `Succeeded`, then `Disabled` twice.
5. **Add the workspace to the scope** (LAW-STD-007, LAW-STD-008: the scope lists
   the workspace, and one scope serves each set of networks that share DNS). The
   network owner does this, and moves existing senders to private paths before
   public access goes off. Set Private Only query mode under LAW-STD-009 and ingestion mode under LAW-STD-028 only when their conditions hold.
   Log Analytics ingestion does not follow the scope ingestion mode. Verify LAW-STD-006 independently and test sender egress denial to unintended public endpoints.
   It worked if the scope lists the workspace, private query and ingestion tests pass independently, and the outbound denial evidence is recorded.
6. **Read the settings back** (not run):

   ```sh
   az monitor log-analytics workspace show \
     --resource-group <resource-group> --workspace-name <workspace-name> \
     --query "{days:retentionInDays, query:publicNetworkAccessForQuery, ingest:publicNetworkAccessForIngestion, cap:workspaceCapping.dailyQuotaGb, onlyResourcePermissions:features.enableLogAccessUsingOnlyResourcePermissions, noLocalAuth:features.disableLocalAuth, tags:tags}"
   az lock list --resource-group <resource-group> \
     --resource-name <workspace-name> \
     --resource-type Microsoft.OperationalInsights/workspaces -o table
   ```

   It worked if workspace retention equals the approved value for its pricing plan (LAW-STD-017). Check table overrides separately. Both public
   values are `Disabled` (LAW-STD-005, LAW-STD-006), the cap matches
   LAW-STD-023, the tags have non-blank values for all four keys
   (LAW-STD-027) and a `CanNotDelete` lock shows (LAW-STD-016). It also worked
   if `onlyResourcePermissions` is `false` (workspace permissions required,
   LAW-STD-002) and `noLocalAuth` is `true` (LAW-STD-003).
7. **Prove the audit logs** (LAW-STD-010). Confirm the diagnostic setting selects `Audit` and the approved destination.
   Run a user-context query with a unique test marker and record its time. Match that query at the intended destination.
   For a workspace destination, inspect `LAQueryLogs` and correlate the marker and time rather than accepting any recent row.
   Scheduled alert queries are not a substitute. Record a delivery failure if no matching record appears within the owner-agreed test interval.
   No query-audit delivery result is established here.

   ```kusto
   LAQueryLogs
   | take 10
   ```

8. **Assign read roles** to groups at the narrowest scope (LAW-STD-001). Name
   the approver group for purge (LAW-STD-004). It worked if a member can query
   the tables it should, and a test account in no reader group is refused. Test
   the query from the private network with
   `az monitor log-analytics query --workspace <workspace_id-output> --analytics-query "<query>"`
   (not run), or in the portal. The refused account should get an authorisation
   error, not rows.
9. **Test refusal.** From a network with no private path, run the same query as step 8 and test the sender's actual ingestion protocol.
   Expected: the intended public query and ingestion attempts are refused. Investigate any successful request against its actual path and settings.
   Test Azure platform diagnostic routes separately. They cannot substitute for client-path refusal.
   Also attempt sender egress to an unintended public ingestion endpoint and confirm denial (LAW-STD-028). Record the private successes and both denial results.
   Reading settings through the management plane in step 4 or 6 does not establish data-plane access.
10. **Create the alerts and budget.** The monitoring owner creates the daily cap alert if a cap is set (LAW-STD-011).
    For LAW-STD-022, record a supported budget scope, such as the subscription or resource group, and the workspace filter.
    Compare the filtered charges with actual workspace charges and record shared charges separately. Stop if the scope or attribution is unverified.
    It worked if the named cost owner and cap responder acknowledge the applicable test notifications.
11. **Set table plans, categories and retention per table** (LAW-STD-018,
    LAW-STD-024, LAW-STD-025). For LAW-STD-019, check [table support](../../standards/log-analytics.md)
    before configuring export. Confirm new records arrive. Reconcile earlier records separately.
    If a table is unsupported, document the reason and test an alternative.
    Keep the source until the destination contains the required records.
12. **Rehearse recovery** outside production
    ([runbook](../../runbooks/log-analytics.md#recovery-rehearsal)). It worked
    if every result matches (LAW-STD-015).

## Before adoption

If logs must remain available during a regional failure, resolve LAW-STD-013 together with AZMON-STD-003.
Neither pattern demonstrates that recovery. Record the service owner's recovery targets and a tested design or the reason for deviation.

## Requirement inheritance

The [standard](../../standards/log-analytics.md) lines apply to this pattern.
"Inherited" means this pattern carries the line, not that it is met. "Set by
module, you verify" marks the lines the module sets (LAW-STD-002, 003, 005, 006,
010, 016, 017, 018, 023, 024 and 027). Mock tests prove what the module sends,
but only a read-back in your Azure subscription shows the result. Every other
line is yours to do through the steps named. All are recommended, not accepted.

| ID | Disposition | Reason |
| --- | --- | --- |
| LAW-STD-001 | Inherited | You do it (step 8). No code assigns roles. |
| LAW-STD-002 | Inherited | Set by module, you verify (step 6). The line applies only when the workspace holds logs that resource owners must not read. |
| LAW-STD-003 | Inherited | Set by module, you verify (steps 2 and 6). Check every sender first. |
| LAW-STD-004 | Inherited | You do it (step 8). No purge procedure is written. |
| LAW-STD-005 | Inherited | Set by module, you verify (steps 4, 6 and 9). |
| LAW-STD-006 | Inherited | Set by module, you verify (steps 2, 4, 6 and 9). Senders with no private path lose logs. |
| LAW-STD-007 | Inherited | You do it (step 5). The network owner supplies the scope and endpoint. |
| LAW-STD-008 | Inherited | You do it (step 5). |
| LAW-STD-009 | Inherited | You do it (step 5), only when its condition holds. |
| LAW-STD-010 | Inherited | Set by module when you pass a diagnostic setting, you verify (steps 3 and 7). |
| LAW-STD-011 | Inherited | You do it (step 10), when a cap is set. |
| LAW-STD-012 | Inherited | You do it (step 1). Region support is unverified. |
| LAW-STD-013 | Not followed | No regional recovery design exists. See [Gaps and limits](#gaps-and-limits). It applies only when logs must work through a region failure. |
| LAW-STD-014 | Inherited | You do it ([Run it](#run-it) and the [runbook](../../runbooks/log-analytics.md)). |
| LAW-STD-015 | Inherited | You do it (step 12). |
| LAW-STD-016 | Inherited | Set by module, you verify (steps 3 and 6). |
| LAW-STD-017 | Inherited | Set by module, you verify (steps 3 and 6). The value is yours. |
| LAW-STD-018 | Inherited | Set by module, you verify (step 11). Which tables need it is your decision. |
| LAW-STD-019 | Inherited | You do it (step 11), only when its condition holds. |
| LAW-STD-020 | Inherited | You do it ([Run it](#run-it) and the [runbook](../../runbooks/log-analytics.md)). |
| LAW-STD-021 | Inherited | You do it (step 3). The example root gives the code, and nothing shows that a plan was reviewed. |
| LAW-STD-022 | Inherited | You do it (step 10). |
| LAW-STD-023 | Inherited | Set by module, you verify (steps 3 and 6). The size is yours. |
| LAW-STD-024 | Inherited | Set by module, you verify (step 11). Which plan each table needs is your decision. |
| LAW-STD-025 | Inherited | You do it (step 11). |
| LAW-STD-026 | Inherited | You do it ([Run it](#run-it)). Commitment tiers are outside the module. |
| LAW-STD-027 | Inherited | Set by module, you verify (steps 3 and 6). |
| LAW-STD-028 | Inherited | Steps 5 and 9 check scope mode, LAW-STD-006 and outbound denial separately. Scope mode does not control Log Analytics ingestion. |
| LAW-STD-029 | Not followed | No volume or missing-data alert is built, and no signal is verified. The monitoring owner creates and tests them. |
| LAW-STD-030 | Inherited | Workload owners check each sender's method and TLS version ([runbook](../../runbooks/log-analytics.md#checks-for-other-standard-lines)). This pattern supplies no sender. |
| LAW-STD-031 | Inherited | The network owner supplies the egress deny rule and tests it (steps 5 and 9). No firewall code is supplied. It applies only when its condition holds. |

The [coverage register](../../standards/all-resources/coverage.yaml), entry
`management/log-analytics-workspace`, records partial GR-001, GR-003 and GR-007
controls and none for GR-002. The
[policy page](../../../infra/policy-as-code/LogAnalytics.md) says what each
checks:

- GR-001: public network access for query and ingestion are `Disabled` on the
  workspace.
- GR-003: the four tags are on the workspace.
- GR-007: default workspace retention is 30 to 730 days (LAW-STD-017).
- OPA and Azure Policy only: the workspace has a `CanNotDelete` lock
  (LAW-STD-016).

## Run it

The monitoring platform owner owns configuration, alerts and recovery. Workload
owners own their senders. Review cadence, thresholds and recipients are your
inputs.

| Alert | Signal | Note |
| --- | --- | --- |
| Daily cap reached | A log search alert on the [cap signal](../../runbooks/log-analytics.md#signals) | A cap stops collection of security data too. Also alert before the cap |
| Ingestion cost above budget | Cost alert at a supported parent scope with verified workspace filtering | Alerts on cost are not instant |
| Workspace deleted | Not alerted. No activity-log alert is defined here. Whether to add one is an owner question | Deletion shows only when someone reads the activity log |
| Logs stop from a sender | No verified signal. See the [runbook](../../runbooks/log-analytics.md#signals) | A sender with no private path fails silently |

Make every change through a saved, checked plan. Portal changes can differ from
state.

| Change | How to do it safely |
| --- | --- |
| Add a sender | Add it to the list (step 2), confirm its private path, then add its diagnostic setting. Only collect categories a named consumer uses |
| Change retention | [Change retention](../../runbooks/log-analytics.md#change-retention). Shortening needs the approver |
| Remove a table | [Remove a table](../../runbooks/log-analytics.md#remove-a-table) |
| Change the daily cap or pricing tier | The cost owner approves. Re-read the settings (step 6). Review the tier on your cadence (LAW-STD-026) |
| Add or remove access | Change group membership, not individual assignments. Review on your cadence |
| Delete the workspace | The approver agrees, then lift the lock through a plan. Never use the permanent option without LAW-STD-014 approval |

For recovery, use the [runbook](../../runbooks/log-analytics.md). It is untested.

## Gaps and limits

- **Controls and live evidence are partial.** Mock-provider tests and the
  linked Azure component run cover selected settings. No private ingestion,
  query, diagnostic delivery or alert tests were run. Azure Policy definitions
  default to audit. Actual assignment and enforcement remain unverified.
- **Module limits.** It does not accept Auxiliary tables, set the pricing tier
  or add the workspace to a scope. The [retention guidance](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure)
  documents a 30-day default and up to two years of analytics retention.
  The test used the module's 30-day minimum. Table limits differ.
- **No claims file exists.** The pages for availability zones, data export,
  table plans, diagnostic settings, locks, tags and cost usage were not opened by
  the verifier. LAW-STD-012, 013, 016, 019, 022, 024, 025 and 027 stay
  unverified. The query audit category name and the senders that fail under
  local authentication off are also unverified.
- **No regional recovery design (LAW-STD-013).** Replication, dual ingestion and
  export are options in the
  [reference architecture](../../reference-architectures/management/azure-monitor-platform.md#resilience-options).
  Recovery targets are not set.
- **Private link is partly outside this pattern.** The scope, endpoint, DNS
  zones and their effect on other monitoring clients on the same network belong
  to the network owner. Queries through Azure Resource Manager, such as from
  Logic Apps, VM insights and Container insights, cannot use private links and
  need public query access. A virtual network connects to only one scope.
- **Ingestion authentication.** Which senders fail when local authentication is
  off is unverified (LAW-STD-003).
- **Not designed:** customer-managed keys, dedicated clusters, Application
  Insights beyond the optional component the module can create, Azure Monitor
  workspaces, Microsoft Sentinel, alert rule content,
  a purge procedure and workspace data export operations.
- No ADR records these choices. Service level agreement values, pricing and
  region availability were not checked.

## Sources

Microsoft statements link to Microsoft Learn pages. The new pages are candidates in the
[source register](../../../sources/README.md): delete and recover a workspace,
data export, table plans, query audit, personal data purge, cost, and workspace
replication. Our answers to Microsoft's recommendations are not yet written. The
[resource standard](../../standards/log-analytics.md) has no Microsoft
recommendations block.
