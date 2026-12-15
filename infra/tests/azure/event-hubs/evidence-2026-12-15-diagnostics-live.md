# Event Hubs diagnostics: Premium run produced RuntimeAuditLogs rows, 15 December 2026

Issue #156. This runs the idea in the [12 December evidence](evidence-2026-12-12-diagnostics.md): a Premium namespace, a data role and a client inside the network. It was not a run of `run.sh`. It was a direct Terraform run of `infra/terraform/examples/event-hubs` in East US (`eus`, instance `001`), in the same new group as the [registry run](../container-registry/evidence-2026-12-15-diagnostics-live.md). Subscription, tenant, object and workspace IDs are not recorded.

## Result

`PASS`. The `AZMSRunTimeAuditLogs` table in the shared test workspace held 15 rows for the namespace.

| Step | Result |
| --- | --- |
| Plan | 6 to add, 0 to change. Premium, 1 processing unit, one event hub with one partition, `lock = null` so the namespace could be deleted at once, the module's private endpoint |
| Apply (saved plan) | 6 added in about 2.5 minutes, exit 0. The six are the namespace, the event hub, the private endpoint, a diagnostic setting for `RuntimeAuditLogs` to the shared workspace (`Dedicated`), and the `Azure Event Hubs Data Sender` and `Azure Event Hubs Data Receiver` roles for the client's identity |
| Second plan, `-detailed-exitcode` | exit 0, no changes |
| Client, run 1 (virtual machine in the same network, identity token, Python AMQP client) | the namespace name resolved to a private address. It sent a batch of 5 events and received 5 |
| Client, run 2, about 6 minutes later | sent 5 more and received 10 (the first 5 again) |
| KQL, first seen between 4 and 6 minutes after the first send | 15 rows |
| Teardown | the Premium namespace was the first thing deleted, by `terraform destroy` (6 destroyed, exit 0), immediately after the query. Then the group was deleted and `az group exists` printed `false` |

Rows by activity, all over AMQP and all `Success`:

| ActivityName | Rows |
| --- | --- |
| ConnectionOpen | 6 |
| Authorization | 3 |
| ConnectionClose | 3 |
| SendMessage | 1 |
| GetRuntimeInfo | 1 |
| ReceiveMessage | 1 |

Send and receive are logged as aggregates: five events in one batch gave one `SendMessage` row, as Microsoft Learn says. The second run's rows had not arrived when the query was run, so 15 rows cover the first run only.

## What the run shows

- A Premium namespace, a data role and a client in the network are enough. The kit's Standard namespace is not.
- The `lock` was set to `null` for this run. The module's default `CanNotDelete` lock would need removing first, as `teardown.sh` does.
- The module for Event Hubs has no `diagnostic_settings` input, so the setting and roles were added in the work directory, not in the repository.

## Cost

One Premium processing unit existed for about 11 minutes (20:04 to 20:15 UTC). At the list price of about US$1.2 an hour that is about US$0.25, not read from a bill. The shared group's client machine and network cost a few cents more.
