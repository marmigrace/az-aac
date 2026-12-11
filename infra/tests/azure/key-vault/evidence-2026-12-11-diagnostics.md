# Key Vault diagnostics: Azure test evidence, 11 December 2026

Issue #42. One passing run of `infra/tests/azure/run.sh key-vault` in East US
(location code `eus`, instance `001`) against a personal test subscription. The
subscription and tenant are not recorded here. The run took about 12 minutes from
start to the group being deleted.

## Result

The run used the signed-in owner of the test subscription, not the test managed
identity. Whether that identity's roles are enough to write the setting and read
the workspace is not checked.

`RESULT: PASS`, on the second attempt.

- Attempt 1 failed at step 3 before anything was applied. The checkout used for
  the run had no `.venv`, so the kit could not find Checkov (`exit 127`). The kit
  stopped, tore down and deleted its group. This was a tool problem in the
  checkout, not a problem in the kit, and no check was weakened.
- Attempt 2 passed every step.

## What the new step proved

The Key Vault example now calls the diagnostic-setting module with
`log_categories = ["AuditEvent"]` and `log_analytics_destination_type = "Dedicated"`,
and sends to the shared Log Analytics workspace. Step 5b then queried the shared
workspace for `AZKVAuditLogs` rows for this vault.

- Rows seen: 14, for the vault this run made.
- First row seen: 131 seconds after the first audit event. The step polled every
  30 seconds, so the figure is accurate to about 30 seconds.
- Azure's own ingestion delay (the time from an event's `TimeGenerated` to its
  `ingestion_time()`, for the earliest row): 133 seconds.
- Audit events sent by the kit: 1. The step waits up to 15 minutes (900 seconds)
  and sends the event again every 5 minutes. It fails if no row arrives in that
  time. Neither was needed in this run.
- Caveat: the 14 rows include the vault's own creation, lock and configuration
  requests as well as the kit's event. The count does not say which of them was
  the first row. The delay is the kit's wait before any row showed, not the delay
  of one named event.

## How the audit event was made

The kit gives the test identity no data role, and the vault is private with
public network access off. A data-plane call from the test machine is stopped by
the firewall before it reaches the vault, and Azure does not log it. So the kit
sends a management-plane update, `az keyvault update --bypass None`. It sets
the network bypass to the value the module already set, so it changes nothing and
causes no drift. Azure logs vault-level requests as `AuditEvent`. Terraform's own
create, lock and tag requests are logged the same way.

## Cleanup and cost

- `az group exists` printed `false` for the kit group after the run. The diagnostic
  setting is a child of the vault, so it went with the vault.
- The shared workspace and its group were only read (the workspace's customer ID
  and one query). Afterwards the workspace was still `Succeeded` with 30 days
  retention.
- The vault stays soft-deleted for 7 days, as the kit README says.
- Estimated cost of both attempts: under AUD 1. One Standard vault, one private
  endpoint, one private DNS zone and the shared workspace's ingestion of a few
  hundred bytes of audit rows, for under an hour. This is an estimate from the
  resource types, not a figure read from a bill.

## Run output

| Step | Name | Result | Note |
| --- | --- | --- | --- |
| 1 | prerequisites | PASS | resource group, network, subnet, DNS zone and the shared workspace are ready. |
| 2 | plan | PASS | init succeeded and the plan adds 6 resources with no change or destroy. |
| 3 | policy-checks | PASS | all 4 expected resource types are in the plan, OPA denied nothing, Checkov passed 3 checks and failed 0. |
| 4 | apply | PASS | applied 6 resources and the outputs are present. |
| 5 | as-built | PASS | every as-built check it covers passed. See the evidence below for any not checked. |
| 5b | diagnostics | PASS | 14 AZKVAuditLogs rows. First row seen 131 seconds after the first audit event (1 sent, polled every 30 seconds). Azure's own ingestion delay was 133 seconds. The event was a management-plane vault update, because the kit gives no data role. |
| 6 | lock-refuses-delete | PASS | the CLI delete was refused with ScopeLocked, the vault remains and the lock is CanNotDelete. |
| 7 | drift | PASS | drift was detected by plan and as-built (KV-STD-003), then fixed and both were clean. |
| 8c | destroy | PASS | terraform destroyed everything. |
| 8d | delete-group | PASS | az group exists prints false. |

## Not covered

- The plan check (step 3) does not look inside the diagnostic setting's
  categories. Only the query proves what arrived.
- No data-plane event was logged, because the kit has no data role.
- No alert on the logs (KV-STD-006) was built.

## Diagnostics by kit

Only Key Vault is wired in this change. This table says whether each other kit's
resource can send diagnostics, and which log category a first proof could use. Each
category is in Azure Monitor's supported-logs reference for the resource type,
read on 11 December 2026
(`learn.microsoft.com/azure/azure-monitor/reference/supported-logs/<provider>-<type>-logs`).
The category is a suggestion for the follow-up issue, not a decision, and none of
these has been applied or queried.

| Kit | Resource type | Supports diagnostic settings | Log category to try first | Note |
| --- | --- | --- | --- | --- |
| `event-hubs` | `Microsoft.EventHub/namespaces` | Yes | `RuntimeAuditLogs` | Also `OperationalLogs`, `ArchiveLogs` and others. The kit sends no events through a data role, so a first proof needs one. |
| `virtual-network` | `Microsoft.Network/virtualNetworks` | Yes | `VMProtectionAlerts` | The only log category. It records DDoS protection alerts, so a test network with no DDoS plan may give no rows. Metrics only is a poor proof. |
| `container-registry` | `Microsoft.ContainerRegistry/registries` | Yes | `ContainerRegistryLoginEvents` | Also `ContainerRegistryRepositoryEvents`. A login event needs a sign-in to the registry. |
| `kubernetes-service` | `Microsoft.ContainerService/managedClusters` | Yes | `kube-audit-admin` | Also `kube-audit`, `kube-apiserver` and others. Costly and slow to build, so run it last. |
| `postgresql-flexible-server` | `Microsoft.DBforPostgreSQL/flexibleServers` | Yes | `PostgreSQLLogs` | Also session and query store categories. A connection needs a private path to the server. |
| `log-analytics-workspace` | `Microsoft.OperationalInsights/workspaces` | Yes | `Audit` | Out of scope for issue #42, which gives the workspace kit its own ticket. |
| `managed-identity` | `Microsoft.ManagedIdentity/userAssignedIdentities` | No evidence that it does | None | Azure Monitor's supported-logs and supported-metrics references have no page for this type (both returned not found). Treat it as not supported until a page says otherwise. |
| `hub-spoke-platform` | `Microsoft.Network/virtualNetworks` | Yes | `VMProtectionAlerts` | The same as `virtual-network`. |
