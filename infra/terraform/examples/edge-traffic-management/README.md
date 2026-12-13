# Traffic Manager priority routing example

Route DNS lookups to one of two public application sites.

**Deleting or renaming a referenced profile can leave dangling aliases. Remove external references and check cached answers before releasing the name.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the locked AzureRM 4.81.0 provider.
For a future authorised lab, confirm `Microsoft.Network` is already registered.
Ask the access owner for profile and external endpoint permissions in the test group.
Use an isolated group and a dedicated state key. Budget queries, monitoring, standby capacity and logs. Stop without owner consent for probes, approved public access and funding for both sites.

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

For a later lab, supply `subscription_id` and the [module inputs](../../modules/networking/edge-traffic-management/README.md#prerequisites) privately.
Keep `lab.tfvars`, backend settings, state and plans outside the repository.
Provide `storage_account_name`, `container_name`, `key` and `use_azuread_auth = true` for the `azurerm` backend.
Arrange separate state access with the storage owner. Use federated authentication and no stored keys.

Follow the [pattern](../../../../architecture/patterns/networking/edge-global.md#build-it) only with separate authorisation.
Expect one enabled profile and two enabled monitored endpoints with different priorities. Reject unrelated changes and replacement.
If the standby fails, restore readiness on the preferred site. Check both fresh and cached clients before withdrawing any test endpoint.
