# Container Registry diagnostics: not wired, 12 December 2026

Issue #118. Two runs of `infra/tests/azure/run.sh container-registry` in East US
(location code `eus`, instance `001`) against a personal test subscription. The
subscription and tenant are not recorded here. Both runs ended with the group
deleted and `az group exists` printing `false`.

## Result

`BLOCKED`. No `ContainerRegistryLoginEvents` row arrived, and the kit has no way to
make a sign-in that Azure accepts. The example root and the kit do not call the
diagnostic-setting module. This was not left as a failing step, because a step that
always fails proves nothing.

- **Attempt 1 failed at step 2, before anything was built.** The registry example
  declares an empty `backend "azurerm" {}` block (added after the 11 December run),
  so `terraform init` asked for storage settings the test does not have. This was a
  defect in the kit, not in the diagnostics work. The fix is kept: the kit's copy of
  the example drops the block and keeps state in the work directory. A stub test
  shows the repository file is unchanged.
- **Attempt 2 passed steps 1 to 5, then failed step 5b.** The example, with the
  diagnostic setting added, planned and applied (2 resources), Checkov and OPA
  passed, and the as-built check passed. The kit then sent a login-token request
  (`az acr login --expose-token`) three times, five minutes apart, and polled for
  905 seconds. Every request was refused by the registry's network rules ("Looks
  like you don't have access to registry ... connectivity_forbidden_error"). No row
  arrived.
- Teardown ran. No third attempt was made, because the registry stays private and
  the next run would send the same refused request.

## Why it is blocked

The registry has public network access off and, by design, no private endpoint,
role assignment or client in this kit. A request from the test machine is refused
by the network rules before it authenticates. This is the problem found for Key
Vault: a blocked call is not logged as a sign-in. Microsoft says only that the
table "may help diagnose an attempted connection that is blocked"; that did not hold
for a request refused by a registry with public access disabled.

The run cannot tell this apart from a setting that does not work. The same module
call, with `log_analytics_destination_type = "Dedicated"`, worked for Key Vault, and
the category name below is from Microsoft Learn, so a wrong setting is unlikely. It
is not ruled out.

No workaround was added. Allowing the test machine's address, turning public access
on, adding a private endpoint and a client inside the network, or giving the identity
a role would each change what the kit proves for ACR-STD-001 and ACR-STD-002.

## What was checked

Read on 12 December 2026.

| Claim | Source |
| --- | --- |
| `ContainerRegistryLoginEvents` is a category of `Microsoft.ContainerRegistry/registries`, to the table of the same name | [Supported logs for Microsoft.ContainerRegistry/registries](https://learn.microsoft.com/azure/azure-monitor/reference/supported-logs/microsoft-containerregistry-registries-logs) |
| The table holds registry authentication events and status, with the incoming identity and IP address | [Azure Container Registry monitoring data reference](https://learn.microsoft.com/azure/container-registry/monitor-container-registry-reference) |
| Disabling public access stops all clients outside the virtual network reaching the registry endpoints | [Connect privately to an Azure container registry](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints) |

## What would unblock it

A client inside a network that has a private endpoint for the registry, with a role
that lets it sign in. That is a larger kit and a cost the repository owner decides.

## Cost

Premium registry, charged by the day. The two runs held a registry for about 25
minutes in all. Estimated well under US$0.10, not read from a bill.
