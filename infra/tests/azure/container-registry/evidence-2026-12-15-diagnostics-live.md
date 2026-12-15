# Container Registry diagnostics: login rows arrived from inside the network, 15 December 2026

Issue #156. This answers the open question in the [12 December evidence](evidence-2026-12-12-diagnostics.md): a refused login is not logged, so does a login made from inside the network reach Log Analytics? It does. This was not a run of `run.sh`. It was a direct Terraform run of `infra/terraform/examples/container-registry` in East US (`eus`, instance `001`), plus the kit's `private-endpoint.tf`, in a new group that held everything and was deleted at the end. Subscription, tenant, object and workspace IDs are not recorded.

## Result

`PASS`. The `ContainerRegistryLoginEvents` table in the shared test workspace held 3 rows for this registry.

| Step | Result |
| --- | --- |
| Network | one virtual network with a subnet for the private endpoint and one for a client, a `privatelink.azurecr.io` zone linked to it |
| Client | one Ubuntu virtual machine (`Standard_B1s`) in the client subnet with a system-assigned identity, no inbound rule, and no SSH or password login used. Commands ran through the Azure run-command extension |
| Apply (saved plan) | 4 added: registry (Premium, public network access Disabled), manual private endpoint, a diagnostic setting for `ContainerRegistryLoginEvents` to the shared workspace (`Dedicated`), and an `AcrPull` role for the client identity. Exit 0 |
| Private endpoint | created `Pending` (the kit makes a manual connection), approved with `az network private-endpoint-connection approve` |
| Client request, three times 20 seconds apart | the registry name resolved to a 10.x private address. The client exchanged its identity token for a registry token and called `/v2/_catalog`. Each call returned HTTP 200 |
| KQL `ContainerRegistryLoginEvents` | 3 rows, `OperationName` `Login`, `ResultDescription` 200, `CallerIpAddress` the client's private address, one row per request. Row times 20:01:08, 20:01:31 and 20:01:51 UTC |
| Second plan, `-detailed-exitcode` | exit 2. One change: the diagnostic setting's `log_analytics_destination_type = "Dedicated"` reads back empty and Terraform wants to set it again (see below) |
| Teardown | the group was deleted and `az group exists` printed `false`. No lock was made |

The first count query that worked ran about 5 minutes after the requests and already saw all 3 rows. The polling loop in this run parsed its output badly, so the exact first-seen time was not recorded.

## What the run shows

- A login made through the private endpoint, by an identity with a role, is logged. A refused login is not. The 12 December run needed the endpoint, the client and the role, as that evidence guessed.
- The module for the registry has no `diagnostic_settings` input. The setting and the role were added in the work directory, not in the repository. A kit step would need the same: a client in the network, an approved private endpoint and an `AcrPull` role.
- **Finding, plan drift.** After the apply, `terraform plan -detailed-exitcode` exits 2 with an in-place update of `log_analytics_destination_type`. Azure does not return the value, so every plan wants to set it again. The setting still worked. A kit that keeps that argument would fail its drift check, so a kit step should leave it out, or accept the drift.

## Cost

Premium registry, charged by the day, held for about 20 minutes. Client machine about 35 minutes, a Standard public IP address (outbound access for the installs only), two private endpoint hours at most. Estimated about US$0.05 in all, not read from a bill.
