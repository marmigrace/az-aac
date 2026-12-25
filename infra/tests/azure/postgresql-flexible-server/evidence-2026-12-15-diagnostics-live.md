# PostgreSQL diagnostics: East US refused to provision, 15 December 2026

Issue #156. A second attempt, with a client inside the network, to produce a `PGSQLServerLogs` row. See the [earlier attempt](evidence-2026-12-15-diagnostics.md) in Australia East, which got no rows from an idle server.

## Result

`BLOCKED`. The apply failed at server creation and built no server, so no log row was possible. Subscription, tenant and object IDs are not recorded.

On 15 December 2026 the plan was clean (6 to add) for `infra/terraform/examples/postgresql-flexible-server` in East US, with a client virtual machine identity as the Microsoft Entra administrator and a `diagnostic_settings` entry for `allLogs`. The apply then failed with `ParameterOutOfRange: The value of the 'Version' should be in: []`. `az postgres flexible-server list-skus --location eastus` explains it: the capabilities reply says `Provisioning is restricted in this region` and lists no server versions. The earlier run worked in Australia East, so the restriction is on this subscription and region, not on the module. Nothing was left in the group. The state held no resource.

The task was limited to East US, so no other region was tried.

## What would settle it

Either a support request for the exception the reply names (issue type "Service and subscription limits"), or an owner decision to run this in a region that is not restricted, such as Australia East. The client, the private endpoint and the `Entra` administrator set-up are the same as in the [registry run](../container-registry/evidence-2026-12-15-diagnostics-live.md): the client machine's identity can be the administrator, and it can connect with `psql` and its own token. `log_connections` should then give rows. That was not tried.

## Cost

None for the server. The shared group's client and network cost a few cents (see the registry evidence).
