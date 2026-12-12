# Pooled Azure Virtual Desktop example

Publish a desktop application group to a private workspace for an externally operated host fleet.

**Replacing a pool or workspace can break sessions and feeds. Drain the hosts and confirm profile recovery before removing the old deployment.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the locked AzureRM 4.81.0 provider.
For a future authorised lab, confirm `Microsoft.DesktopVirtualization` is already registered.
Ask the access owner for host pool, workspace, application group and association permissions in the test group.
Use an isolated group and a dedicated state key. Budget VM uptime, licences, private endpoints, profile storage, backup and telemetry. Stop without a funded test window, eligible users, private connectivity or recovery evidence.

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

For a later lab, supply `subscription_id` and the [module inputs](../../modules/compute/virtual-desktop/README.md#prerequisites) privately.
Keep `lab.tfvars`, backend settings, state and plans outside the repository.
Provide `storage_account_name`, `container_name`, `key` and `use_azuread_auth = true` for the `azurerm` backend.
Arrange separate state access with the storage owner. Use federated authentication and no stored keys.

Follow the [pattern](../../../../architecture/patterns/compute/virtualdesktop-standard.md#build-it) only with separate authorisation.
Expect one private pool, a private workspace, one desktop application group and their association. Reject unrelated changes and replacement.
Drain before replacement. Preserve profiles, shared discovery, private networking and external VMs. Remove only isolated test entitlements and registrations under their owners.
