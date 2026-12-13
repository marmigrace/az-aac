# Single Azure Firewall example

Plan one Standard virtual network firewall against supplied subnet, address and policy IDs.

**Replacing or deleting the firewall can interrupt dependent traffic.**
A different policy can change access immediately. Review the current policy,
routes and recovery plan before changing any dependency.

## Overview

This example calls only the [Azure Firewall module](../../modules/networking/azure-firewall/README.md).
It adds no routes or rules. **Offline testing only.** There is no backend
configuration. Do not apply this root as supplied.

## Prerequisites

1. Use Terraform 1.11 or later within major version 1 and the locked AzureRM
   4.81.0 package. The example disables automatic provider registration.
2. Before any later deployment, confirm Microsoft.Network registration,
   an approved remote backend and the required access to each dependency.
3. Check the dedicated `AzureFirewallSubnet` is /26 or larger, the Standard
   static public IP is available and zone-compatible, and the selected Standard
   policy matches the traffic matrix. No live lookup checks these inputs.

## Usage

Supply `subscription_id`, `resource_group_name`, `location`, `name`, `subnet_id`,
`public_ip_address_id`, `firewall_policy_id` and `tags` at runtime. Supply all
four module tags. The [mock test](tests/baseline.tftest.hcl) shows synthetic
inputs. Keep real IDs, credentials, plans and state outside the repository.
The outputs are `id`, `name`, `private_ip_address` and `firewall_policy_id`.
The root [redacts the private address](https://developer.hashicorp.com/terraform/language/values/outputs#sensitive-values-in-outputs)
in normal output. State, saved plans and raw output can still expose it.
Limit access to these files and keep them out of logs and source control.

## Testing

Run these commands separately in this directory and the module directory.
Initialisation needs the locked package in a mirror or registry access. Mock
plans need a local provider process. They require no Azure deployment.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

Expect all commands to pass. Before a later authorised deployment, inspect a
real plan for exactly one new firewall and the three selected resource IDs.
Stop on unexpected changes or deletions. Verify the private next hop, effective
routes, logs and fresh connections in both directions before routing clients.
A plan cannot prove capacity or recovery. No Azure test has run for this example.

## Operating limits and cost

This example has one primary address configuration and no management interface.
Confirm regional zone support and public IP compatibility. Budget for firewall
hours, processing, the public address, policy and logs using the
[module cost notes](../../modules/networking/azure-firewall/README.md#operating-limits-and-cost).
