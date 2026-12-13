# Private Azure AI Search example

Create one S1 service for direct indexing and querying through a separately supplied private endpoint.

**Deleting the service removes searchable data. Preserve source records and schema definitions. Never expose plan files or state, as AzureRM reads key material even with local authentication disabled.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the example lock for AzureRM 4.81.0. Supply `subscription_id` and the [module inputs](../../modules/ai/ai-search/README.md#prerequisites).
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
For a separately approved lab, use the [build steps](../../../../architecture/patterns/ai/search-standard.md#build-it).
The partial `azurerm` backend uses Entra authentication. Supply `resource_group_name`, `storage_account_name`, `container_name` and a unique `key` in a protected backend file.

Pass `service_id` to the network owner. Compare `service_name` with the expected DNS prefix. Price `search_units`, the planned replica count multiplied by partitions.

## Testing

Dedicated capacity incurs cost while idle. Include ingestion, private connectivity, logging and storage. Stop without a funded duration, rebuild source and cleanup owner.
Use the [runbook](../../../../architecture/runbooks/ai-search.md) for client, denial, monitoring and recovery checks.
Azure tests are **NOT RUN**. A successful mock plan cannot establish live access.
