# Chaos Studio Workspace example

Prepare a Workspace scoped to one dedicated test group without creating or running any scenarios.

**Removing the deployment can delete nested resources with default provider settings. The example retains the Workspace. Plan separate clean-up and preserve any reports first.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the committed AzureRM 4.81.0 lock.
Confirm the required Azure providers are registered and the owner has approved the cost, scope and rollback.
Arrange scoped deployment rights and separate state access. The example grants no permissions.

Use a fresh Workspace name and an isolated group tagged for test. Check [deployment regions](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-region-availability) and Microsoft.Chaos registration.
Stop if any group member falls outside the approved inventory. Recheck after membership changes. Do not authorise faults through this example.

## Usage

Supply `subscription_id` and the [module inputs](../../modules/management/chaos-studio/README.md#prerequisites) privately.
Use a dedicated Azure Storage backend with federated authentication.
Provide `storage_account_name`, `container_name` and a unique `key` outside the checkout.
Keep all input files, state, plans and raw evidence outside Git.

Run the following offline before requesting a live plan.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

The [synthetic fixtures](tests/baseline.tftest.hcl) must pass without Azure access. Never deploy them.
For authorised testing, follow the [pattern](../../../../architecture/patterns/management/chaos-standard.md). Stop on any unrelated change, deletion or unapproved replacement.

Review the decoded template before deployment. Expect one Workspace only, no role changes and no scenario runs. Inspect the actual scope afterwards.
Keep the example provider setting that retains nested resources. Removal and renaming can leave a Workspace behind.

The confirmation is an operator assertion. Mock plans cannot validate the ARM API or discover unexpected group members. Terraform tracks the deployment record and can miss nested drift.
