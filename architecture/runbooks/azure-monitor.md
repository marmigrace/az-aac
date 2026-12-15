---
type: runbook
maturity: guidance
sources_checked: '2026-12-10'
review_by: '2027-06-08'
---

# Azure Monitor platform operations and recovery

> **No step in this runbook has been tested.** A direct apply and destroy of the diagnostic setting
> example on 2026-12-15 did not run these steps.
> The writer did not open the Microsoft Learn pages cited here. An evidence verifier
> read them on 2026-12-10. A statement marked unverified was not confirmed there, and
> any statement with no mark has not been checked against the pages by a person. The commands
> and Azure property names were not run. Intervals, targets, thresholds and approvers
> are the adopting organisation's inputs.

## Scope

Operation of the shared monitoring capability: the link from each source to the central
Log Analytics workspace, the diagnostic settings that make the link, and alert routing.
It is built from the [central monitoring pattern](../patterns/management/central-monitoring.md)
against the [standard](../standards/azure-monitor.md). It covers onboarding, change,
removal, monitoring, drift review and recovery.

Terms. A **diagnostic setting** sends the logs and metrics of one Azure resource to a
destination such as a workspace. An **alert rule** watches a signal. An **action group**
is the list of people and tools an alert rule notifies. A **source** is a resource or
sender whose logs reach the workspace. A **data class** is the sensitivity label the
organisation gives the source's data, such as public or confidential. It decides who may
read the logs. A **trusted-services decision** is the recorded choice about whether a
network-restricted Event Hubs namespace or storage account lets Azure services such as
diagnostic settings through. A **source-silence alert** is an alert rule that fires when a
source that was sending stops. It is not the same as an ingestion volume alert.

The [diagnostic-setting module](../../infra/terraform/modules/management/diagnostic-setting/README.md)
creates one diagnostic setting on an existing resource, for a workspace only. No code
creates alert rules or action groups. Steps for those are done by hand or with code you
write, and the dated export is the record until code exists (AZMON-STD-004).

The workspace itself is in the [Log Analytics runbook](log-analytics.md) and the
[Log Analytics standard](../standards/log-analytics.md). Application Insights, alert rule
modules and an Azure Monitor workspace for Prometheus metrics are not covered.

## Data loss and one-way choices

None of these steps deletes data held in the workspace. These steps stop logs or are hard
to undo:

- **Removing or disabling a diagnostic setting stops that resource's logs at once.**
  The named approver agrees first (AZMON-STD-016). Logs already in the workspace stay
  until retention ends. Whether events produced during the gap can be recovered is
  unverified. Setting the module input `enabled` to `false`, or removing the module,
  deletes the setting.
- **Changing the `name` of a setting replaces it.** Terraform deletes the old setting and
  creates the new one, so logs can be missed during the swap (AZMON-STD-020).
- **Changing the table mode of a live setting changes where new rows go.** Queries and
  alerts that read the old table stop matching (AZMON-STD-007).
- **Deleting, renaming or moving a resource with its settings still in place can leave an
  orphaned setting.** Remove the setting first (AZMON-STD-015).
- **Recreating alert rules and action groups does not recover telemetry** sent while they
  were missing (AZMON-STD-005).
- **Migrating a custom table in place cannot be rolled back**, according to the reference
  architecture. That is unverified, and this runbook does not do it.
- **If the access test in Onboard a source, step 11, fails after the apply, the fix is to
  remove the setting.** Follow Remove or disable a diagnostic setting, with its approval.
  Removal stops new logs only. Rows already stored stay in the workspace until retention
  ends (LAW-STD-017) and stay readable by whoever has the wrong access, so the access
  must also be fixed.
- A daily cap stops collection of billable data, security data included. It is a
  workspace setting, so see the [Log Analytics runbook](log-analytics.md).

## Roles

Generic roles. No person or team is assigned.

| Role | Does | Approves |
| --- | --- | --- |
| Platform owner | Central workspace choice, onboarding records, the platform operator group | New sources and extra workspaces |
| Resource owner | The source resource, its owner and responder details, a test client | Their own source's onboarding record |
| Operations owner | Alert rules, action groups, tests, rehearsals, intervals | Alert rule changes and intervals |
| Alert responder | Receives alerts, follows the written response | Their own response entry |
| Security owner | Access, data classification, exceptions | Removal of a setting, restricted destinations |
| Network owner | Network paths to restricted destinations | The trusted-services decision |
| Identity owner | Role assignments, the identity that runs Terraform | Role assignments |
| Finance owner | Cost allocation rule | Allocation rule |

## Prerequisites

Check each one before an incident.

1. An onboarding record for each source (AZMON-STD-013). Expected: it holds an owner, a data
   class, an alert responder, and the expected volume and categories (these feed LAW-STD-024
   and LAW-STD-025). If not, stop and ask the platform owner.
2. Code and protected state for each diagnostic setting (AZMON-STD-019). Expected: a plan
   from stored code shows no changes. If it does, resolve that first.
3. Make the first dated export of the hand-built configuration (AZMON-STD-004). The
   operations owner does it. Export these for each resource group that holds them: the
   alert rules (log search, metric and activity log), the action groups, and the diagnostic
   settings of each source that is not in code.
   - Commands, none run or checked against Microsoft Learn. The `scheduled-query` command
     needs the Azure CLI extension of that name.
     - `az monitor action-group list --resource-group <rg> --output json`
     - `az monitor scheduled-query list --resource-group <rg> --output json`
     - `az monitor metrics alert list --resource-group <rg> --output json`
     - `az monitor activity-log alert list --resource-group <rg> --output json`
     - `az monitor diagnostic-settings list --resource <resource-id> --output json`
   - Portal path, not checked: open the resource group, then Export template. This may not
     include every alert type, so compare it with the alert rule list in Monitor.
   - Save each output as a file named `<yyyy-mm-dd>-<resource-group>-<type>.json`. The
     operations owner chooses where: a folder in a repository with restricted access, or a
     storage location with restricted access. Exports can hold receiver addresses and phone
     numbers, so treat them as sensitive. This is the owner's decision, not made here.
   - Read a difference. Export again into a new dated file. Compare it with the last file,
     for example `diff <(jq -S . old.json) <(jq -S . new.json)` (not checked). Fields that
     Azure sets by itself, such as timestamps and system data, are noise. Any other changed
     line is a difference.
   - Expected: one file per resource group and type, dated today, and a later export shows
     no difference apart from noise. If not, find out who changed it and update the export
     or the resource. If a type cannot be exported, record that gap with the operations
     owner. Replace the export with code by the date the operations owner sets.
4. Write access to shared action groups and alert rules limited to the platform operator
   group (AZMON-STD-002), set in [Platform setup](#platform-setup), step 1. Expected: a
   resource owner's write to a shared action group is refused. If not, tell the security
   owner.
5. Your Azure CLI sign-in with read access to the sources, the workspace and the alert
   resources. Expected: you can list the diagnostic settings of one source with
   `az monitor diagnostic-settings list --resource <resource-id> --output table`. The command
   is unverified. If it fails, ask the platform owner for access.
6. A test responder who can confirm a notification. Expected: the responder is named in the
   action group. If not, name one.

## Platform setup

Do this once, before the first source, and again when the owner changes. Nothing here is
in code.

1. The identity owner sets the role limit (AZMON-STD-002). Give write access to shared
   action groups and alert rules only to the platform operator group, at the scope that
   holds them. Remove or record a reason for every other write assignment. List the
   assignments, including those inherited from parent scopes, with
   `az role assignment list --scope <scope> --include-inherited --output table` (not checked).
   Look for the roles Monitoring Contributor, Contributor and Owner, and for any custom role
   that holds a write action such as `Microsoft.Insights/DiagnosticSettings/Write`,
   `Microsoft.Insights/ActionGroups/Write`, `Microsoft.Insights/ScheduledQueryRules/Write`,
   `Microsoft.Insights/MetricAlerts/Write` or `Microsoft.Insights/ActivityLogAlerts/Write`.
   Expected: only the platform operator group holds standing write, and each other
   assignment has a recorded reason. If not, tell the security owner.
2. The finance owner records the cost allocation rule (AZMON-STD-023). It says who pays for
   ingestion, retention and alert charges for each team that sends data. Expected: a
   written rule that the platform owner has read. If not, record the gap against the
   finance owner. Check monitoring, step 5, uses the rule.
3. The operations owner creates the region-failure decision record (AZMON-STD-003) where
   alerts must work during a region failure. The record names which alert rules and action
   groups are recreated in a second region, who recreates them, how they are tested, which
   recovery targets [your: recovery targets] the choice meets, and whether each action group
   is Global or Regional. Do not assume action groups are recreated. Expected: the record
   exists and the operations owner and platform owner have read it. If alerts need not work
   during a region failure, record that decision instead. The pattern has no regional design
   yet (it marks AZMON-STD-003 Not followed), so the record may say that the gap is open.

## Queries

None of these queries was run. The column names are unverified.

A recent row for one source, in the table the resource type writes to:

```kusto
<Table>
| where _ResourceId =~ "<resource-id>"
| summarize newest = max(TimeGenerated)
```

It works when `newest` is inside the delay the operations owner accepts. No row, or a null
`newest`, means no recent row.

Extensions with publisher `Microsoft.Azure.Diagnostics`, in Azure Resource Graph:

```kusto
resources
| where type =~ "microsoft.compute/virtualmachines/extensions"
| where properties.publisher =~ "Microsoft.Azure.Diagnostics"
| project name, id
```

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| A source's logs stopped arriving | Newest row for the source in the workspace. A source-silence alert (AZMON-STD-011) where one exists. Not tested | [Recover monitoring](#recover-monitoring) |
| A diagnostic setting is missing or changed | Settings list on the resource. Activity log of the resource. Not tested. Whether a setting delete appears as an activity log event you can alert on was not found, so any such alert is unverified | [Review drift](#review-drift) |
| An expected alert never arrived | Test notification result for the action group | [Recover monitoring](#recover-monitoring) |
| A sender stopped without a change | Legacy sender record (AZMON-STD-018) | [Recover monitoring](#recover-monitoring) |
| Charges rise | Cost report by source | [Check monitoring](#check-monitoring), last step |

## Onboard a source

When to use this: a team asks to send a resource's logs to the central workspace.

1. Collect the onboarding record: owner, data class, alert responder, and expected volume
   and categories (AZMON-STD-013). The last item feeds LAW-STD-024 and LAW-STD-025.
   Expected: the platform owner approves it. If not, stop.
2. Check whether the source uses the Log Analytics agent, the Azure Diagnostics extension or
   the HTTP Data Collector API (AZMON-STD-018). Expected: it uses none of them. If it does,
   record its owner and a move date, and onboard it by a supported route instead.
3. Confirm the destination is the central workspace. If the source needs another workspace,
   record the reason (AZMON-STD-014). Expected: one workspace, or a recorded reason for each
   extra one. If not, stop.
4. For Storage or Event Hubs destinations with virtual network rules, require the trusted-services bypass and recorded GR-001 approval (AZMON-STD-001).
   The network owner checks the approved destination and bypass configuration. Without approval, select another supported destination or stop.
   Expected before proceeding: approval and bypass configuration are recorded. The workspace-only module in steps 6 and 7 cannot create these routes.
   Use a separately reviewed implementation for that destination. After its authorised route is configured, generate a fresh diagnostic event and match it at the destination.
   Complete onboarding only after the matching event evidence is recorded. A setting or bypass flag alone does not prove delivery.
5. Read the log categories for the resource type from its reference page on Microsoft Learn,
   and write them in the change record with the page (AZMON-STD-008). Expected: every
   category appears on that page. If not, do not guess. Ask the resource owner.
6. List the existing settings on the resource with the command in Prerequisites, step 5. If
   a setting with your `name` already exists, import it with `terraform import` before you
   plan (AZMON-STD-020). The resource address is
   `module.<module-name>.azurerm_monitor_diagnostic_setting.this`, and the ID format is
   `<resource-id>|<setting-name>`. Both are unverified, because no Terraform registry
   page was checked. Then write the module call with `enabled = true`, a fixed `name`,
   `resource_id`, `workspace_id` and the categories. Add
   `log_analytics_destination_type = "Dedicated"` where the resource supports
   resource-specific tables (AZMON-STD-007). Do not set it for the Storage categories
   (`StorageRead`, `StorageWrite`, `StorageDelete`) or the Container Apps categories.
   Azure returns no value for it there, so every later plan shows drift. Run `terraform plan -out=tfplan` and then
   `terraform show tfplan`. Expected: the plan shows exactly one
   `azurerm_monitor_diagnostic_setting` to create, or no change after an import, and no
   change to the monitored resource (AZMON-STD-019). If not, reject the plan.
   Before step 7, check access. Confirm that the workspace access mode and the roles match
   the data class in the onboarding record (LAW-STD-001 and LAW-STD-002, in the
   [Log Analytics standard](../standards/log-analytics.md)). Expected: the platform owner
   confirms both. If not, do not go to step 7. Once the setting is applied, rows reach
   the workspace and stay until retention ends.
7. Get a second person who did not write the change to read the plan. Apply that saved plan
   only (AZMON-STD-006). Expected: the apply finishes with no error and the module output
   `diagnostic_setting_id` is not null. If it fails, follow [Rollback](#rollback).
8. Run the recent-row query in [Queries](#queries) for the source, in the table the
   resource type writes to. For Key Vault with `Dedicated`, the module README names
   `AZKVAuditLogs`, and that is unverified. Expected: a recent row exists. Allow up to 90
   minutes for the first rows. That number is unverified, because the standard has no
   matching statement. If nothing arrives in 24 hours, there is a problem (also unverified). Check the categories
   and the table, then go to [Recover monitoring](#recover-monitoring).
9. Create the alert rule for the source. Route it to an action group that has a receiver
   (AZMON-STD-009). The alert condition is an input from the resource owner and the
   operations owner. The pattern's baseline ingestion alert is a volume alert only. Write
   the owner and the response (AZMON-STD-010). Add a source-silence alert only if the owner
   has chosen and recorded a signal for it (AZMON-STD-011, gap: manual check only).
   Otherwise do [Check monitoring](#check-monitoring), step 1, for this source and record
   that choice. Then export again as in Prerequisites, step 3, so the new rule and group
   are in the dated export. Expected: the rule is enabled, the group lists a receiver,
   and the new export shows the rule and group. If not, correct it before you go on.
10. Send a test notification (AZMON-STD-021). Expected: the named responder confirms it. If
    not, fix the receiver and test again.
11. Sign in as a user who should not see the source's data and run the same query. Expected:
    no rows return. Read access is LAW-STD-001 and LAW-STD-002. If rows return, do not
    release the source. Tell the security owner, and remove the setting under
    [Remove or disable a diagnostic setting](#remove-or-disable-a-diagnostic-setting) with
    its approval. Rows already stored stay until retention ends, so fix the access too.
12. Record the owner and approvals. Expected: the platform record lists the source. If not,
    add it before you close the request.

## Change a diagnostic setting or alert routing

When to use this: any change to a diagnostic setting, alert rule or action group.

1. Compare the change with the source's onboarding record (AZMON-STD-013). Expected: the
   categories, destination and responder still match the record, or the record is updated
   first. If not, stop.
2. Do not change the `name` of a setting in use unless the change record says a replacement
   is meant (AZMON-STD-020). Expected: the name is unchanged, or the approver is named. If
   not, stop.
3. Where code exists, create a plan, save it to a file and read it. Where none exists, write
   the exact commands in the change record (AZMON-STD-019). Expected: no unplanned deletion
   or replacement. If any, reject the plan or the commands.
4. Get the operations owner's approval, and a second person's. Then apply that saved plan or
   those commands only. Expected: every approval is recorded and the apply finishes with no
   error. If an approval is missing, do not apply. If the apply fails, follow
   [Rollback](#rollback).
5. Send a test notification for each changed action group or alert rule (AZMON-STD-021).
   Expected: the named responder confirms it. If not, follow [Rollback](#rollback).
6. For a setting change, query the workspace for a row after the change. Expected: a row
   arrives. If not, follow [Rollback](#rollback).
7. Export again as in Prerequisites, step 3, for each changed alert rule and action group,
   and keep the plan or commands and the test result. Expected: all of them are stored. If not, store them
   before you close the change.

## Remove or disable a diagnostic setting

When to use this: a source retires, a resource is to be deleted, renamed or moved, or
logging must stop. Logs stop at once.

1. Get the named approver's approval (AZMON-STD-016). In an incident, act and record the
   approval after the event. Expected: the approval is recorded. If not, stop unless harm is
   under way.
2. Check that logs already in the workspace are kept as long as needed. Retention is a
   workspace setting (LAW-STD-017 and LAW-STD-018). Expected: the owner confirms what must
   be kept. If not, raise it with the workspace owner before you go on.
3. Remove the setting before you delete, rename or move the resource (AZMON-STD-015). Set
   `enabled` to `false`, or remove the module call, and read the plan. Expected: the plan
   shows only that one `azurerm_monitor_diagnostic_setting` destroyed. If it shows more,
   reject it. Where no code holds the setting, remove it by hand with
   `az monitor diagnostic-settings delete --name <setting-name> --resource <resource-id>`
   (not checked, unverified), and record the command in the change record.
4. Apply the saved plan, then list the settings with the command in Prerequisites.
   Expected: the setting is gone. If not, find which setting remains and remove it by the
   same steps.
5. For a retired source, remove the alert rules and routes that refer to it (AZMON-STD-017),
   and update the export. Expected: no rule or receiver refers to the source. If one does,
   remove it.
6. Add the source to the retired list with the date. Expected: the list shows it. If not,
   add it.

## Check monitoring

Run it at the interval the operations owner sets.

1. For each source group, run the recent-row query in [Queries](#queries) (AZMON-STD-011,
   gap: manual check only, not a source-silence alert). Expected:
   each is recent. The acceptable delay is the operations owner's input. If not, go to
   [Recover monitoring](#recover-monitoring).
2. Send a test notification to each action group (AZMON-STD-012). Expected: the named
   responder confirms each one. If not, fix the receiver and test again.
3. List the alert rules (AZMON-STD-009, 010). Expected: each rule is enabled, routes to a
   group with a receiver, and has an owner and a written response in the register. If not,
   correct it.
4. Look for legacy senders (AZMON-STD-018). Use the Azure Monitor Agent Migration Helper
   workbook for the Log Analytics agent. Use the Azure Resource Graph query in
   [Queries](#queries) for extensions with publisher `Microsoft.Azure.Diagnostics`. Both
   come from the reference architecture and are unverified. Expected: the list matches the record and no sender was added. If not,
   tell the sender's owner.
5. Review the charges against the allocation rule (AZMON-STD-023). Expected: each charge has
   an owner, and any rise has an explanation. If not, raise it with the finance owner.

## Review drift

Run it at the interval the operations owner sets (AZMON-STD-022).

1. Create a plan from the stored code for the diagnostic settings. Expected: no changes. If
   there are some, check the activity log for who made them (whether a setting change is
   logged there was not found, so this check is unverified) and whether an approved change
   explains each one. Do not apply a plan to hide a drift that may be an emergency fix.
2. Export the alert rules and action groups as in Prerequisites, step 3, and compare the
   new file with the latest earlier export (AZMON-STD-004). Expected: no differences apart
   from noise. If there are some, find who changed them.
3. For each in-scope resource, list its diagnostic settings (AZMON-STD-006, 015). Expected:
   each sends to the central workspace, and none belongs to a deleted resource. A setting
   with another name that the module does not manage can also appear. If one is missing or
   unexpected, raise it with the resource owner.
4. List the role assignments that allow writes to shared action groups and alert rules
   (AZMON-STD-002). Expected: only the platform operator group holds standing write. If
   not, tell the security owner.
5. Record each difference with an owner and a date. Expected: each has both. If not, ask the
   operations owner to name an owner.

## Checks for other standard lines

Run these when the resource is added, then with [Review drift](#review-drift).
None has been run. Record each result and give each gap an owner.

| ID | Who | Check | Expected |
| --- | --- | --- | --- |
| AZMON-STD-024 | Operations owner | List alert processing rules that suppress action groups. After a change, allow up to 30 minutes, then fire a test alert outside any approved window | Each rule has an owner, scope, schedule or end date and reason. The test reaches the named responder |
| AZMON-STD-025 | Operations owner | Read the identity of each log search alert rule and its role assignments | A managed identity with the reader role on every workspace the query reads |
| AZMON-STD-026 | Resource owner | Where Application Insights exists, read `WorkspaceResourceId` | It names the workspace in the monitoring contract. No classic resource exists |
| AZMON-STD-027 | Resource owner | Where Application Insights exists, read `DisableLocalAuth`, the sender roles and the policy assignment | `true`. Each sender uses Microsoft Entra ID with Monitoring Metrics Publisher. The local authentication policy is assigned |
| AZMON-STD-028 | Resource owner | For each Storage or Event Hubs destination, compare its region with a regional source resource | The same region, or a recorded reason |

## Recover monitoring

When to use this: a source's logs stopped, a setting, alert rule or action group was removed
or changed wrongly, or the region of the alert resources failed. Recovery was never tested.
Rehearse it at the interval the operations owner sets (AZMON-STD-005).

1. Decide whether this is a rehearsal or a real recovery. For a rehearsal, use a test
   source and a test action group, never a production source. Create the test setting as
   in Onboard a source. Then break it on purpose with the steps in
   [Remove or disable a diagnostic setting](#remove-or-disable-a-diagnostic-setting),
   including the approval (AZMON-STD-016). For alert rules and action groups, create a test
   alert rule and a test action group, delete them, then recreate them from code or from
   the latest export and send a test notification (AZMON-STD-005). Expected: the notes
   name the test source, the test rule and the test action group, and the approval is
   recorded. If a production source is the only one available, do not rehearse. Record the
   gap.
2. Record what is affected and when it began. Expected: the notes name the sources and the
   alerts. If not, ask the resource owners what is missing.
3. Check the symptom against the cause.
   - **A setting was removed or changed:** reapply the last approved code as a saved plan.
     Expected: new rows arrive. Rows for the gap are not recovered (unverified, Learn
     says resource logs are not completely lossless). If not, check the
     categories and the destination against the onboarding record.
   - **An alert rule or action group was lost or changed:** recreate it from code, or from
     the latest export. Expected: the rule is enabled, and a test notification reaches the
     named responder. If not, check the receiver.
   - **The region of the alert resources failed:** follow the decision record for your
     design, created in [Platform setup](#platform-setup), step 3 (AZMON-STD-003). Expected: the record's alert rules and groups are recreated and
     tested. If no record exists, stop and escalate.
   - **A retired agent or API stopped delivering:** move the sender (AZMON-STD-018). Check
     the new data before you remove the old agent or extension, to avoid duplicates.
     Expected: the new route delivers rows. If not, go back to the sender's owner.
4. If the configuration is lost, recover state from the protected backend for what code
   manages, and the export for the rest. Inventory what exists before you recreate anything.
   Expected: a plan from stored code shows no changes, and each hand-built resource matches
   its export. If code, state and the export are all lost, stop and escalate.
5. Send a test notification and run the recent-row query in [Queries](#queries) for each
   affected source (AZMON-STD-021). Expected: the responder confirms and rows are recent.
   If not, go back to step 3 for that source.
6. After a rehearsal, write the record (AZMON-STD-005): the date, who ran it, what was
   recreated, the result and each gap found. Expected: the record is stored with the
   evidence and is dated inside the rehearsal interval. If not, the rehearsal does not count.

## Rollback

- Where code exists, revert the source change, then create and approve a new plan. Do not
  apply a stale plan.
- Where no code exists, use the export. Recreate the resource from the last export, or run
  the commands that undo the last change. Have a second person read them first, then update
  the export.
- A removed diagnostic setting is recreated from code. Logs for the gap are not recovered
  (unverified, Learn says resource logs are not completely lossless).
- A rollback must not remove a setting, receiver or alert that a recorded decision requires.

## Not covered

The owners named in the roles table must write each of these.

- Application Insights, alert rule modules and an Azure Monitor workspace for Prometheus
  metrics. They are follow-ups to this standard.
- Workspace recovery, retention, the daily cap alert and private link. See the
  [Log Analytics runbook](log-analytics.md).
- Alert rule noise review and alert tuning. No standard line covers them yet.
- A verified signal for a source that stops sending. Only a manual check exists.
- Senders that use the HTTP Data Collector API. The Migration Helper workbook and the
  Resource Graph query in Check monitoring, step 4, do not find them. Record them from
  each sender owner's account (Onboard a source, step 2).
- A verified route for diagnostic logs to restricted Event Hubs or storage destinations.
- SIEM design and incident tooling.

## Evidence to keep

Keep with restricted access, in a place the operations owner chooses (a repository folder
or a storage location, see Prerequisites, step 3): onboarding records, plans, change
records, exports, approvals, test notification results, source-silence checks, drift
reviews, legacy sender records, the retired list, rehearsal records, cost allocation and
incident notes. Protect state and plans. The owner of this evidence and its retention period
are not set here. The adopting organisation must set both.

The pages behind these steps are the
[diagnostic settings page](https://learn.microsoft.com/azure/azure-monitor/data-collection/diagnostic-settings),
the [action groups page](https://learn.microsoft.com/azure/azure-monitor/alerts/action-groups)
and the [alerts overview](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview).
None was opened by the writer.
