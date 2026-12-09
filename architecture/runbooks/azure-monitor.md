---
type: runbook
maturity: guidance
sources_checked: '2026-12-10'
review_by: 2027-06-08
---

# Azure Monitor platform operations and recovery

> **No step in this runbook has been tested.** Nothing has been deployed to Azure.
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
sender whose logs reach the workspace.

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

- An onboarding record for each source (AZMON-STD-013). Expected: it holds an owner, a data
  class and an alert responder. If not, stop and ask the platform owner.
- Code and protected state for each diagnostic setting (AZMON-STD-019). Expected: a plan
  from stored code shows no changes. If it does, resolve that first.
- A dated export of each alert rule and action group, kept outside source control with
  restricted access (AZMON-STD-004). Expected: the latest export matches the live resource
  when you list it. If not, find out who changed it and update the export or the resource.
  Replace the export with code by the date the operations owner sets.
- Write access to shared action groups and alert rules limited to the platform operator
  group (AZMON-STD-002). Expected: a resource owner's write to a shared action group is
  refused. If not, tell the security owner.
- Your Azure CLI sign-in with read access to the sources, the workspace and the alert
  resources. Expected: you can list the diagnostic settings of one source with
  `az monitor diagnostic-settings list --resource <resource-id> --output table`. The command
  is unverified. If it fails, ask the platform owner for access.
- A test responder who can confirm a notification. Expected: the responder is named in the
  action group. If not, name one.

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

1. Collect the onboarding record: owner, data class and alert responder (AZMON-STD-013).
   Expected: the platform owner approves it. If not, stop.
2. Check whether the source uses the Log Analytics agent, the Azure Diagnostics extension or
   the HTTP Data Collector API (AZMON-STD-018). Expected: it uses none of them. If it does,
   record its owner and a move date, and onboard it by a supported route instead.
3. Confirm the destination is the central workspace. If the source needs another workspace,
   record the reason (AZMON-STD-014). Expected: one workspace, or a recorded reason for each
   extra one. If not, stop.
4. If the destination is an Event Hubs namespace or a storage account that restricts network
   access, record the trusted-services decision with the network owner (AZMON-STD-001). The
   module cannot create these settings. Expected: the decision is recorded. If not, stop.
5. Read the log categories for the resource type from its reference page on Microsoft Learn,
   and write them in the change record with the page (AZMON-STD-008). Expected: every
   category appears on that page. If not, do not guess. Ask the resource owner.
6. Write the module call with `enabled = true`, a fixed `name`, `resource_id`, `workspace_id`
   and the categories. Add `log_analytics_destination_type = "Dedicated"` where the resource
   supports resource-specific tables (AZMON-STD-007, 020). Run `terraform plan -out=tfplan`
   and then `terraform show tfplan`. Expected: the plan shows exactly one
   `azurerm_monitor_diagnostic_setting` to create and no change to the monitored resource
   (AZMON-STD-019). If not, reject the plan. If a setting with that name already exists,
   import it first.
7. Get a second person who did not write the change to read the plan. Apply that saved plan
   only (AZMON-STD-006). Expected: the apply finishes with no error and the module output
   `diagnostic_setting_id` is not null. If it fails, follow [Rollback](#rollback).
8. Query the workspace for a recent row from the source, in the table the resource type
   writes to. For Key Vault with `Dedicated`, the module README names `AZKVAuditLogs`, and
   that is unverified. Expected: a recent row exists. Allow up to 90 minutes for the first rows.
   If nothing arrives in 24 hours, there is a problem (diagnostic settings page). Check
   the categories and the table, then go to [Recover monitoring](#recover-monitoring).
9. Create the alert rule for the source. Route it to an action group that has a receiver
   (AZMON-STD-009). Write the owner and the response (AZMON-STD-010). Add a source-silence
   alert for the source (AZMON-STD-011). Add the rule and group to the dated export.
   Expected: the rule is enabled and the group lists a receiver. If not, correct it before
   you go on.
10. Send a test notification (AZMON-STD-021). Expected: the named responder confirms it. If
    not, fix the receiver and test again.
11. Sign in as a user who should not see the source's data and run the same query. Expected:
    no rows return. Read access is LAW-STD-001 and LAW-STD-002. If rows return, tell the
    security owner and do not release the source.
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
7. Update the export of each changed alert rule and action group, and keep the plan or
   commands and the test result. Expected: all of them are stored. If not, store them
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
   reject it.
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

1. For each source group, read the newest row in the workspace (AZMON-STD-011). Expected:
   each is recent. The acceptable delay is the operations owner's input. If not, go to
   [Recover monitoring](#recover-monitoring).
2. Send a test notification to each action group (AZMON-STD-012). Expected: the named
   responder confirms each one. If not, fix the receiver and test again.
3. List the alert rules (AZMON-STD-009, 010). Expected: each rule is enabled, routes to a
   group with a receiver, and has an owner and a written response in the register. If not,
   correct it.
4. Look for legacy senders (AZMON-STD-018). Use the Azure Monitor Agent Migration Helper
   workbook for the Log Analytics agent. Use Azure Resource Graph for extensions with
   publisher `Microsoft.Azure.Diagnostics`. Both come from the reference architecture and
   are unverified. Expected: the list matches the record and no sender was added. If not,
   tell the sender's owner.
5. Review the charges against the allocation rule (AZMON-STD-023). Expected: each charge has
   an owner, and any rise has an explanation. If not, raise it with the finance owner.

## Review drift

Run it at the interval the operations owner sets (AZMON-STD-022).

1. Create a plan from the stored code for the diagnostic settings. Expected: no changes. If
   there are some, check the activity log for who made them (whether a setting change is
   logged there was not found, so this check is unverified) and whether an approved change
   explains each one. Do not apply a plan to hide a drift that may be an emergency fix.
2. List the alert rules and action groups and compare them with the latest export
   (AZMON-STD-004). Expected: no differences. If there are some, find who changed them.
3. For each in-scope resource, list its diagnostic settings (AZMON-STD-006, 015). Expected:
   each sends to the central workspace, and none belongs to a deleted resource. A setting
   with another name that the module does not manage can also appear. If one is missing or
   unexpected, raise it with the resource owner.
4. List the role assignments that allow writes to shared action groups and alert rules
   (AZMON-STD-002). Expected: only the platform operator group holds standing write. If
   not, tell the security owner.
5. Record each difference with an owner and a date. Expected: each has both. If not, ask the
   operations owner to name an owner.

## Recover monitoring

When to use this: a source's logs stopped, a setting, alert rule or action group was removed
or changed wrongly, or the region of the alert resources failed. Recovery was never tested.
Rehearse it at the interval the operations owner sets (AZMON-STD-005).

1. Record what is affected and when it began. Expected: the notes name the sources and the
   alerts. If not, ask the resource owners what is missing.
2. Check the symptom against the cause.
   - **A setting was removed or changed:** reapply the last approved code as a saved plan.
     Expected: new rows arrive. Rows for the gap are not recovered (unverified, Learn
     says resource logs are not completely lossless). If not, check the
     categories and the destination against the onboarding record.
   - **An alert rule or action group was lost or changed:** recreate it from code, or from
     the latest export. Expected: the rule is enabled, and a test notification reaches the
     named responder. If not, check the receiver.
   - **The region of the alert resources failed:** follow the decision record for your
     design (AZMON-STD-003). Expected: the record's alert rules and groups are recreated and
     tested. If no record exists, stop and escalate.
   - **A retired agent or API stopped delivering:** move the sender (AZMON-STD-018). Check
     the new data before you remove the old agent or extension, to avoid duplicates.
     Expected: the new route delivers rows. If not, go back to the sender's owner.
3. If the configuration is lost, recover state from the protected backend for what code
   manages, and the export for the rest. Inventory what exists before you recreate anything.
   Expected: a plan from stored code shows no changes, and each hand-built resource matches
   its export. If code, state and the export are all lost, stop and escalate.
4. Send a test notification and query for a recent row for each affected source
   (AZMON-STD-021). Expected: the responder confirms and rows are recent. If not, go back
   to step 2 for that source.
5. After a rehearsal, write the record (AZMON-STD-005): the date, who ran it, what was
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
- A verified route for diagnostic logs to restricted Event Hubs or storage destinations.
- SIEM design and incident tooling.

## Evidence to keep

Keep outside source control, with restricted access: onboarding records, plans, change
records, exports, approvals, test notification results, source-silence checks, drift
reviews, legacy sender records, the retired list, rehearsal records, cost allocation and
incident notes. Protect state and plans. The owner of this evidence and its retention period
are not set here. The adopting organisation must set both.

The pages behind these steps are the
[diagnostic settings page](https://learn.microsoft.com/azure/azure-monitor/data-collection/diagnostic-settings),
the [action groups page](https://learn.microsoft.com/azure/azure-monitor/alerts/action-groups)
and the [alerts overview](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview).
None was opened by the writer.
