# Active-active VPN gateway example

Create one route-based virtual private network (VPN) gateway in a supplied hub.

**Changing the gateway name, region, generation or address bindings can replace the gateway and interrupt both paths. Preserve peer settings first.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the locked AzureRM 4.81.0 provider.
For a future authorised lab, confirm `Microsoft.Network` is already registered.
Ask the access owner for gateway permissions plus read and join on the subnet and both public IPs.
Keep the subnet and both public IPs in the lab subscription. The example rejects mismatched IDs. Use an isolated group and a dedicated state key. Budget gateway hours, both addresses, data transfer and monitoring. Stop without approved public exposure, test funding, a peer owner or a withdrawal plan.

## Usage

Run the offline checks here with no Azure credentials.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

Expect all runs to pass against the mock provider.
The [test fixture](tests/baseline.tftest.hcl) uses synthetic values. Never deploy them.

For a later lab, supply `subscription_id` and the [module inputs](../../modules/networking/hybrid-connectivity/README.md#prerequisites) privately.
Keep `lab.tfvars`, backend settings, state and plans outside the repository.
Provide `storage_account_name`, `container_name`, `key` and `use_azuread_auth = true` for the `azurerm` backend.
Arrange separate state access with the storage owner. Use federated authentication and no stored keys.

Follow the [pattern](../../../../architecture/patterns/networking/hybrid-standard.md#build-it) only with separate authorisation.
Expect one new VPN gateway with two IP configurations and BGP off. Reject unrelated changes and replacement.
Keep both supplied IPs and the hub outside this state. Confirm later connections are removed or migrated before retiring the gateway.
