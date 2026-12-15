# PostgreSQL diagnostics: a restart did not produce a log row, 15 December 2026

Issue #156. This tests the idea left open in the [12 December evidence](evidence-2026-12-12-diagnostics.md): that a restart after the diagnostic setting is applied makes the server write a log line that reaches Log Analytics. It was not a run of `run.sh`, which needs a protected plan scope. It was a direct `terraform apply` of `infra/terraform/examples/postgresql-flexible-server` in Australia East, with a Log Analytics workspace made in the same test group. Subscription, tenant and object IDs are not recorded.

## Result

`FAIL`. No row arrived.

| Step | Result |
| --- | --- |
| apply with `diagnostic_settings` (`allLogs`, workspace) | exit 0. `az monitor diagnostic-settings list` showed one setting, `allLogs` enabled, destination type `Dedicated` |
| `az postgres flexible-server restart` after the setting existed | exit 0, server state `Ready` afterwards |
| KQL over every table in the workspace, `TimeGenerated > ago(3h)`, polled for 17 minutes after the restart | no rows in any table, including `PGSQLServerLogs` and `AzureDiagnostics` |
| teardown | server, workspace and group deleted, `az group exists` printed `false` |

So a restart alone does not prove the `PostgreSQLLogs` category. The setting is in place, so a wrong setting is unlikely, but this run cannot tell a slow table from a category that logs nothing for an idle, private server. The server had no client and no database role.

## What would settle it

A client inside the network with a database role, so the server logs a connection (`log_connections`) and checkpoints under write load. That needs a network client in the kit and an owner decision on the cost and the weaker network posture.

## Not attempted

- Event Hubs: needs a Premium namespace (about US$1.2 or more an hour for one processing unit by list price, not read from a bill) and a data-plane send or receive from inside the private network. Not run, because the cost and client need the owner's decision, as in the [12 December evidence](../event-hubs/evidence-2026-12-12-diagnostics.md).
- Container Registry: needs a client inside a network that has the private endpoint (the endpoint now exists in the kit, see #109) and a role that lets it sign in. Not run for the same reason.

## Cost

General Purpose D2ds v5 server, no high availability, held for about 1 hour including slow provisioning on a loaded machine. Estimated under US$0.50, not read from a bill.
