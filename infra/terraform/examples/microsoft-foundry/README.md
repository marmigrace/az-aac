# Microsoft Foundry account and project example

Create a private AIServices account and one project. Only an explicit model object requests a deployment.

**Account removal can destroy every child. The example disables immediate purge. Other callers must set `features.cognitive_account.purge_soft_delete_on_destroy = false`. Do not promise restoration or immediate name reuse.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the example lock for AzureRM 4.81.0. Supply `subscription_id` and the [module inputs](../../modules/ai/microsoft-foundry/README.md#prerequisites).
Use only synthetic data. Keep identities, backend settings and real test values outside version control.

## Usage

Run these steps from this directory without Azure credentials. Use a trusted provider mirror when offline.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

The [mock fixture](tests/baseline.tftest.hcl) demonstrates the required input shape. Never deploy the fixture.
For a separately approved lab, use the [build steps](../../../../architecture/patterns/ai/foundry-standard.md#build-it).
The partial `azurerm` backend uses Entra authentication. Supply `resource_group_name`, `storage_account_name`, `container_name` and a unique `key` in a protected backend file.

Use `account_id` for network handover and `project_id` for scoped access. Confirm `project_name` and nullable `deployment_id`. The deployment belongs to the account. No role grants are created.

## Testing

Compare token charges, allocated capacity, monitoring and endpoint hours. Stop without an approved geography, quota, budget or safety policy for inference.
Use the [runbook](../../../../architecture/runbooks/microsoft-foundry.md) for client, denial, monitoring and recovery checks.
Azure tests are **NOT RUN**. A successful mock plan cannot establish live access.
