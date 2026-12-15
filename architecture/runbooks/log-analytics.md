---
type: runbook
maturity: guidance
sources_checked: null
review_by: '2027-03-09'
---

# Log Analytics workspace operations and recovery

Maturity: guidance. The [11 December Azure test](../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md)
verified configuration, lock enforcement and drift correction on one workspace.
The [module](../../infra/terraform/modules/management/log-analytics-workspace/README.md)
and example root have mock-provider tests. Recovery, retention changes,
ingestion, query access and alert delivery still require rehearsal. The
recover, list-deleted and table delete commands and the retention, delete and cap
behaviour were checked against Microsoft Learn but never run. Anything marked
unverified is unchecked. Rehearse outside production before relying on it.

## Scope

Recovery of a deleted workspace, changing retention and removing a table, for a
workspace built from the
[private workspace pattern](../patterns/management/private-log-analytics-workspace.md).
It supports lines LAW-STD-011, LAW-STD-014, LAW-STD-015, LAW-STD-017,
LAW-STD-018 and LAW-STD-020 of the
[standard](../standards/log-analytics.md).

It does not cover data purge, regional failure, data export operations, sender
faults, customer-managed keys, Microsoft Sentinel or alert rule content. The
module sets the workspace, but this runbook's steps are done by hand. Plan before
the next apply, and stop if the plan replaces or destroys the workspace.

## Data loss and one-way choices

The full list is in the
[pattern](../patterns/management/private-log-analytics-workspace.md#data-loss-and-one-way-choices).
For this runbook, remember these:

- **A permanent delete cannot be undone.** No recovery window applies.
- **Shortening retention can remove data for good.** The approver must agree
  first (LAW-STD-020).
- **Deleting a table has table-specific effects.** See [Remove a table](#remove-a-table).
- **The recovery window is 14 days.** After an ordinary delete, nothing can be
  recovered once it ends. The name stays reserved for the same 14 days.
- **Logs sent while the workspace was deleted are not kept.** Expect a gap.

The lock does not stop a permanent delete by someone who can lift the lock, and
the approval in LAW-STD-014 is a procedure, not a technical block. Owner
question: which roles in your tenancy hold the `Microsoft.Authorization/locks`
rights that lift a lock? Record them, and limit who holds them.

## Roles

Generic roles. No person or team is assigned.

| Role | Does | Approves |
| --- | --- | --- |
| Platform operator | Recovery, retention changes, table removal and rehearsals | Nothing |
| Monitoring owner | Alerts, action groups and responders | Alert changes |
| Workload owner | Checks that their senders and queries still work | Table removal for their tables |
| Network owner | Private link scope, endpoint and DNS after a recovery | Network changes |
| Identity and security owner | Role assignments after a recovery | Role changes |
| Approver | Adopter input | Recovery, retention reduction, table removal and permanent delete |

## Prerequisites

- Inputs the adopting organisation supplies: recovery targets, rehearsal
  cadence, approvers, escalation path (who receives a security incident) and
  communication channel.
- A workspace record: name, resource group, region, subscription ID, retention
  (workspace and tables), cap, pricing tier, scope, senders and consumers. Check
  it matches the
  [read-back](../patterns/management/private-log-analytics-workspace.md#build-it)
  now.
- Recovery rights agreed in advance. A recovery needs the
  `Microsoft.OperationalInsights/workspaces/write` permission at resource group
  or subscription scope. A role on the workspace alone does not work. Confirm who
  holds it before an incident.
- Query audit logs flowing to the approved destination (LAW-STD-010). Prove delivery with a uniquely marked user-context query and a matching destination record.
  Use the Activity Log separately for workspace deletion and configuration changes. Query audit is not deletion evidence.
- A network path to the workspace for queries.

Never put credentials, workspace keys or log content in tickets or in this
repository.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Workspace missing | The activity log shows a delete on the workspace. **No alert on it exists.** Owner question: who adds a workspace-delete activity log alert, and who responds? | [Recover a deleted workspace](#recover-a-deleted-workspace) |
| Logs stop for every sender | The daily cap may have been reached. Run the query below on the workspace. The cap does not apply to Auxiliary plan tables and its reset hour is not configurable | Ask the cost owner. Do not raise the cap without approval |
| Logs stop for one sender | No verified signal | The sender's workload owner |
| Queries refused | No verified signal | Check the role, then the network path |
| Cost jumps | LAW-STD-022 cost alert at a supported parent scope, with verified workspace filtering and a named recipient | The cost owner |

The cap query. The event also goes to the `Operation` table:

```kusto
_LogOperation
| where Category =~ "Ingestion"
| where Detail contains "OverQuota"
```

## Recover a deleted workspace

When to use this: a workspace is gone and the delete was not agreed. Recovery
works only inside the 14-day window. If the workspace was deleted with its
resource group, re-create the group first. A replicated workspace cannot be
deleted.

`<subscription-id>` is the ID of the subscription that held the workspace, from
your workspace record.

1. Get approval. Do not create a workspace with the same name, because the name
   stays reserved for 14 days after an ordinary delete and a new workspace would
   not hold the old data. Do not use the permanent delete option. Expected: the
   approver is recorded.
2. Find who deleted it, from the activity log or the audit logs. Expected: the
   caller and time are recorded. If not, raise a security incident with the
   escalation path named in the [prerequisites](#prerequisites).
3. List deleted workspaces.

   ```sh
   az monitor log-analytics workspace list-deleted-workspaces \
     --subscription <subscription-id> -o table
   ```

   Expected: the workspace is listed. If not, it is outside the window or was
   permanently deleted. Its data cannot be recovered. Build a new workspace from
   the pattern and tell consumers the history is lost.
4. Recover it.

   ```sh
   az monitor log-analytics workspace recover \
     --resource-group <resource-group> --workspace-name <workspace-name>
   ```

   Expected: the workspace shows again with a succeeded state.
5. Read the settings back, as in
   [Build it](../patterns/management/private-log-analytics-workspace.md#build-it)
   step 6. Expected: values match the workspace record. Recovery restores the
   configuration, retained data, and agent and SCOM connections. You must set up
   solutions and linked services again. Microsoft states nothing either way for
   the lock, scope membership, role assignments, diagnostic settings that pointed
   at it, data export rules, alert rules and tags, so check each and set again
   anything missing.
6. Query a table for the newest record time. Expected: records exist up to the
   delete, then a gap until senders reconnect. Record the gap.
7. Run `terraform plan` and read it before any apply. How the recovered
   workspace reconciles with state is untested.
8. Ask each workload owner to check their sender and one query. Expected: logs
   arrive and queries return. If a sender fails, check its private path and
   whether it used a workspace key (LAW-STD-003).

## Recovery rehearsal

When to use this: before production use, then on your rehearsal cadence
(LAW-STD-015). Run it outside production, on a throwaway workspace with no real
data. The platform operator runs it.

Build a throwaway workspace from the
[example root](../../infra/terraform/examples/log-analytics-workspace/README.md),
with its own state, a test name and the shortest retention the module accepts.
Note its `id` and `workspace_id` outputs.

1. Send one test record. Use a test Azure resource with a diagnostic setting that
   points at the workspace, or your usual sender. Then query for it, for example:

   ```sh
   az monitor log-analytics query --workspace <workspace_id-output> \
     --analytics-query "<a query that returns your record>"
   ```

   Expected: the record appears. The command and the delivery time are
   untested.
2. Try an ordinary delete.

   ```sh
   az monitor log-analytics workspace delete \
     --resource-group <resource-group> --workspace-name <workspace-name>
   ```

   Expected: refused because of the lock (LAW-STD-016). If it deletes, the lock is
   missing, so check production workspaces.
3. Lift the lock through a plan, then repeat the ordinary delete from step 2.
   Expected: the workspace appears in the list from
   [Recover a deleted workspace](#recover-a-deleted-workspace), step 3.
4. Run [Recover a deleted workspace](#recover-a-deleted-workspace), steps 3 to 7.
   Expected: the workspace returns with the test record (LAW-STD-015). Expect some
   things to differ. The lock, scope membership, role assignments, diagnostic
   settings and tags may be missing, and Microsoft states nothing either way.
   Record the time taken, the rights used and every setting you had to set again.
5. Destroy the rehearsal resources with their own state. To free the name, delete
   the workspace with the permanent option. Microsoft's
   [delete page](https://learn.microsoft.com/azure/azure-monitor/logs/delete-workspace)
   gives the command, which is not copied here. **Check the name twice, because it
   cannot be undone.**

If any result differs, record it and correct this runbook before you rely on it.

## Change retention

When to use this: a workspace or table needs a different retention period
(LAW-STD-017, LAW-STD-018). The
[retention page](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure)
explains the 30-day grace period for reductions in total table retention. Check workspace retention separately.

1. Record the current values from the read-back. Match workspace days to the approved value and pricing plan (LAW-STD-017).
   Check each affected table's plan, analytics retention and total retention separately. Basic table inputs must omit analytics retention (LAW-STD-018).
2. Decide the direction. Lengthening keeps data and raises cost. If shortening,
   get the approver's agreement (LAW-STD-020) and [verify the retained copy](#verify-the-retained-copy)
   where the data must be kept (LAW-STD-019). If not, stop. Leave the
   `immediatePurgeDataOn30Days` flag alone without the approver, because it
   makes removal at day 30 irreversible for a workspace with 30-day retention.
3. Change the value in your infrastructure code, plan, read the plan and apply
   the saved plan. Expected: the plan shows only that value.
4. Read the value back. Expected: it equals the agreed number.
5. Check the cost alert still fits the new volume (LAW-STD-022). Confirm its supported parent scope, workspace filter and named cost owner.
   Reconcile the included charges and shared charges separately, then test notification receipt. Expected: the owner confirms the evidence.

## Verify the retained copy

Before shortening retention or removing a table, record the table, time range, destination, region and network path (LAW-STD-019).

1. Check [export support](../standards/log-analytics.md) for each table. An unsupported table can accept a rule without sending data.
2. Trace a new record to the destination. Compare source and destination counts and record identifiers for each required time window.
3. Check historical records separately. Continuous export only handles new arrivals. For earlier records or unsupported tables, test a separate copy method.
4. Record the evidence and reviewer. Stop if any required records are missing or unreadable. Keep the existing retention and table until the gap is closed.

## Remove a table

Treat deletion as irreversible. Identify the table type and plan before removal.
Check current service guidance for deletion, recovery, billing and name reuse for that type.
Record the source and applicable period with the approval. Stop if any consequence is unknown.
Do not assume a grace period or apply the retention change rules to deletion.

1. List what uses the table. Search your code, alert rules, workbooks, data
   collection rules and export rules for its name. Expected: no consumer, or each
   consumer's owner agrees to the removal.
2. Match the named approver's agreement to each affected table (LAW-STD-020). Record the table-specific deletion and recovery consequences checked above.
   If data must be kept, export it first (LAW-STD-019) and [verify the retained copy](#verify-the-retained-copy).
   Stop while required copies, restoration evidence or name-reuse consequences are unresolved.
3. Remove the data collection rule target first. Expected: no sender writes to
   the table. If one still does, what happens to its data is unverified.
4. Delete the table. The `--yes` option skips the confirmation prompt, so leave
   it off until the approval is recorded.

   ```sh
   az monitor log-analytics workspace table delete \
     --resource-group <resource-group> --workspace-name <workspace-name> \
     --name <table-name>
   ```

   Expected: the resulting table state matches the table-specific deletion guidance recorded with the approval. Retain the service response and verification evidence.
   A query returning no rows is not proof of deletion. Stop on any unexplained state or missing evidence.
5. Update the code so the next apply does not recreate the table.

## Checks for other standard lines

Run these before production use, then on your review cadence. None has been run.
Record each result and give each gap an owner.

| ID | Who | Check | Expected |
| --- | --- | --- | --- |
| LAW-STD-029 | Monitoring owner | Where alerts rely on the data, test a volume alert before the daily cap. Then stop a test sender for each critical table | Both alerts reach the named responder, separately from the cap alert. Record the freshness delay |
| LAW-STD-030 | Workload owners | List each sender's method and each API client's TLS version | No Log Analytics agent or HTTP Data Collector API sender. Logs API clients use TLS 1.2 or higher. Record any exception the standard allows |
| LAW-STD-031 | Network owner | From a connected network, send a test record to a workspace outside the scope, then to the scoped workspace | The first is denied and the second is allowed. Record both |

## Rollback

- Retention lengthened: set the old value. Data removed under an earlier,
  shorter value is not restored.
- Retention shortened: restore the old setting before the applicable grace period ends and verify retained records. Do not promise recovery of removed data.
- Table deleted: use the verified independent copy. Recreating the table does not demonstrate recovery.
- Permanent delete: no rollback.
- Ordinary delete: recover inside the window.
- Lock or setting changed by hand: apply the saved plan again.

## Not covered

Data purge, regional failure and failover, data export operations, sender
faults, customer-managed key recovery, private link scope faults and Microsoft
Sentinel. These are gaps. The platform operator's organisation owns writing
them.

## Evidence to keep

Keep outside source control, with restricted access: approvals, times, workspace
and table names, rehearsal results, the gap in records and incident notes. Do not
store keys, credentials, identifiers or addresses in this repository.
