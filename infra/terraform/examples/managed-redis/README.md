# Managed Redis cache example

Build a high-availability Managed Redis cache with encrypted, keyless connections.

## Overview

**Replacement discards cached values. Require an independent source and bound the refill rate.**

Read the [resource standard](../../../../architecture/standards/managed-redis.md). Use the [data module](../../modules/data/managed-redis/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/managed_redis) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Confirm Balanced B3 availability, tested working set and zone placement. Test cluster-aware client behaviour when the cache rejects writes at capacity.

## Install

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

Use the example only from an authorised checkout. Provide `subscription_id` and all [service inputs](variables.tf) through private deployment settings.
Configure a separate state key with Microsoft Entra authentication and scoped blob permissions.
The protected backend file supplies the storage account, container and key.

```sh
terraform init -input=false -backend-config="$BACKEND_FILE"
```

| Input | Contract |
| --- | --- |
| `name` | Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter. |
| `resource_group_name` | Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens. |
| `location` | Supply an approved Azure region code in lower case. |
| `tags` | Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case. |
| `private_endpoint_subnet_id` | Supply the private endpoint subnet ID in the deployment subscription. |
| `private_dns_zone_id` | Supply the existing privatelink.redis.azure.net DNS zone ID. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Resolve the normal cache name from the application subnet and verify the endpoint address. Test token renewal, client denial, memory pressure and safe refill from the source.

## Repository Structure

See the [configuration](main.tf), [inputs](variables.tf) and [mock plans](tests/baseline.tftest.hcl).

## Testing

```sh
terraform test
```

Run the mock plans in both directories. Keep synthetic values out of live deployments.
Azure tests have not run. Verify privileges, cost, recovery and cleanup with the owner before approval.

## Contributing

Open a draft pull request linked to an issue. Review changes to defaults and replacement behaviour before upgrading the provider.

## Security

The network owner supplies the subnet, [private DNS zone](https://learn.microsoft.com/azure/private-link/private-endpoint-dns) and virtual network links. Verify [Private Link](https://learn.microsoft.com/en-us/azure/redis/private-link) client resolution independently. Use the normal regional cache hostname on port 10000 for TLS. Confirm that it resolves to the private address. The identity owner supplies Microsoft Entra data access. Leave the cache inaccessible until both are verified. No export, persistence or replication to another region is enabled.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
