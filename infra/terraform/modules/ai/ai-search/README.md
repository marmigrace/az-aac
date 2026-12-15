# Private Azure AI Search module

Create one S1 service for direct indexing and querying through a separately supplied private endpoint.

**Deleting the service removes searchable data. Preserve source records and schema definitions. Never expose plan files or state, as AzureRM reads key material even with local authentication disabled.**

## Overview

Direct AzureRM keeps the S1 allocation, key prohibition and network controls explicit. Indexes, semantic options, skills, indexers, endpoints and role grants have separate owners.

## Prerequisites

Use Terraform 1.11 or later within 1.x and the example lock for AzureRM 4.81.0. Check the [pattern](../../../../../architecture/patterns/ai/search-standard.md) before choosing this configuration.

- Supply `name`, `resource_group_name`, `location`, `tags`, `replicas` and `partitions`. Use 1, 2 or 3 for each count. This candidate deliberately supports a subset of S1 capacity.
- A single replica is for a disposable lab. Check the selected availability target, regional capacity and total units before proceeding.
- Confirm Microsoft.Search registration, service rights and permission to list admin and query keys. Keep state readers restricted. The network owner provides private access and DNS.
- Grant schema management, ingestion and query access separately. Enforce document entitlements in the application and test them independently.
- Use nonblank `cost_centre`, `owner`, `environment` and `data_classification` tags. Use 3 to 63 lower-case letters, digits and interior single hyphens for the service name, starting with a letter.

## Usage

Start from the [isolated example](../../../examples/ai-search/README.md). The [input definitions](variables.tf) are the contract.

Pass `service_id` to the network owner. Compare `service_name` with the expected DNS prefix. Price `search_units`, the planned replica count multiplied by partitions.

Dedicated capacity incurs cost while idle. Include ingestion, private connectivity, logging and storage. Stop without a funded duration, rebuild source and cleanup owner.

## Testing

Run locally with the provider available and no cloud credentials.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

Test key rejection settings, network controls, tags, capacity and service name. Rehearse the three-record access and rebuild test in the runbook separately.
Check the [mock cases](tests/baseline.tftest.hcl) and [operating steps](../../../../../architecture/runbooks/ai-search.md) before changing defaults.

## Security

Use restricted, encrypted state. Review provider changes for replacements, network defaults, permissions and deletion behaviour before refreshing the lock.
Repeat the negative cases and inspect a saved plan before any authorised deployment.

Provider resources checked on 13 December 2026 include [search_service](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/search_service).
