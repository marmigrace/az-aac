# PostgreSQL diagnostics: not wired, 12 December 2026

Issue #118. Three attempts of `infra/tests/azure/run.sh postgresql-flexible-server`
against a personal test subscription, which is the limit. The subscription and tenant
are not recorded here. Every attempt ended with the group deleted and
`az group exists` printing `false`.

## Result

`FAIL` on the one attempt that reached step 5b, and the kit is left unwired. The
example root and the kit do not call the diagnostic-setting module. A step that
fails on every run would break the "run all" workflow and prove nothing.

| Attempt | Where | Outcome |
| --- | --- | --- |
| 1 | East US | Stopped in step 1 before anything was built. The signed-in user is a guest whose sign-in name is 68 characters, over the 63 the kit allows for the Microsoft Entra administrator (see the kit README). |
| 2 | East US | Passed steps 1 to 3, then step 4 failed: Azure refused the server with `ParameterOutOfRange: The value of the 'Version' should be in: []`. PostgreSQL provisioning is restricted in East US on this subscription, as the [11 December evidence](evidence-2026-12-11.md) found. Teardown destroyed what was made. |
| 3 | Australia East | Passed steps 1 to 5, with the diagnostic setting applied (6 resources). Step 5b found no `PGSQLServerLogs` row in 923 seconds. Teardown needed a second destroy after the first failed, then the group was deleted. |

Attempts 2 and 3 used the Microsoft Entra administrator of the test managed identity
(`PG_ENTRA_ADMIN_NAME`, `PG_ENTRA_ADMIN_OBJECT_ID` and `PG_ENTRA_ADMIN_TYPE`), as the
kit allows. Attempt 3 ran in Australia East by setting `TEST_LOCATION` for that run,
and sent logs to the shared workspace in East US by setting `LAW_NAME` and `LAW_GROUP`.
That is a departure from the East US default, made because the server cannot be
built there.

## What was seen

After the run, the shared workspace held no row in `PGSQLServerLogs` and no
PostgreSQL row in `AzureDiagnostics` from the last three hours. Every query in step
5b succeeded, so the table exists and the setting reached the workspace's side.

## Why it is blocked

This is a reading, not a proof. The server was idle, private and Microsoft Entra
only, and the kit makes no connection. PostgreSQL logs checkpoints only when it
writes data, and it logs a connection only when one is made. The server's start-up
lines were written before the diagnostic setting existed. So a server nobody uses
may write no log line in 15 minutes. A connection needs a client inside the network
and a database role, which the kit does not have.

An untested idea: make a management-plane change after the setting is applied, such
as a server restart or a parameter change, which writes log lines. That is like the
Key Vault kit's no-op update. The attempt limit was reached, so it was not tried.
Step 7 already changes a parameter, but it runs after step 5b.

No workaround that weakens the kit was added. Turning public access on, adding a
firewall rule or giving the kit a database role would each change what it proves
for PG-STD-001.

## What was checked

Read on 12 December 2026.

| Claim | Source |
| --- | --- |
| `PostgreSQLLogs` is a category of `Microsoft.DBforPostgreSQL/flexibleServers` | [Supported logs for Microsoft.DBforPostgreSQL/flexibleServers](https://learn.microsoft.com/azure/azure-monitor/reference/supported-logs/microsoft-dbforpostgresql-flexibleservers-logs) |
| With resource-specific tables the rows go to `PGSQLServerLogs`, otherwise to `AzureDiagnostics` with `Category == "PostgreSQLLogs"` | [Configure and access logs in Azure Database for PostgreSQL flexible server](https://learn.microsoft.com/azure/postgresql/monitor/how-to-configure-and-access-logs) |
| The server writes standard Postgres logs by its logging parameters, such as `log_checkpoints` and `log_connections` | [Logs in Azure Database for PostgreSQL flexible server](https://learn.microsoft.com/azure/postgresql/monitor/concepts-logging) |

## What would unblock it

The restart or parameter-change event above, tried once in a later run, or a client
inside the network with a database role. Either is the repository owner's call. The
patch that wired the example and the kit is not kept in the repository.

## Cost

General Purpose D2ds v5 server, no high availability, in Australia East. The three
attempts held a server for about 40 minutes in all. Estimated well under US$1, not
read from a bill.
