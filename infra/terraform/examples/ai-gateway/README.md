# AI policy on an existing API example

Attach a scoped policy to one isolated API on an existing internal Azure API Management service.

**Removing this child may leave a callable operation under inherited rules. Block the route independently before installation, replacement or removal. Never import an existing policy into this lab.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the example lock for AzureRM 4.81.0. Supply `subscription_id` and the [module inputs](../../modules/ai/ai-gateway/README.md#prerequisites).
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
For a separately approved lab, use the [build steps](../../../../architecture/patterns/ai/gateway-standard.md#build-it).
The partial `azurerm` backend uses Entra authentication. Supply `resource_group_name`, `storage_account_name`, `container_name` and a unique `key` in a protected backend file.

Compare `api_name`, `policy_id` and `policy_sha256` with the reviewed target. XML normalisation can change the digest. Inspect the effective policy and check the actual backend.

## Testing

Price gateway capacity, model tokens, logs and metrics. Stop on conflicting policies, unrestricted provider access or missing ownership. Never treat request counters as a spending cap.
Use the [runbook](../../../../architecture/runbooks/ai-gateway.md) for client, denial, monitoring and recovery checks.
Azure tests are **NOT RUN**. A successful mock plan cannot establish live access.
