# Private Data Explorer analytics cluster example

Create a three-zone Kusto cluster with a private endpoint and restricted outbound access.

## Overview

**Changing placement can replace the cluster. A read-only management lock cannot restore purged data or tables.**

Read the [resource standard](../../../../architecture/standards/data-explorer.md). Use the [data module](../../modules/data/data-explorer/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/kusto_cluster) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Confirm Standard E8ads v5 capacity and three-zone availability. Review charges for three nodes. Supply [four private DNS zones](https://learn.microsoft.com/azure/private-link/private-endpoint-dns), network links, join rights and lock permissions.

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
| `cluster_zone_id` | Supply the existing privatelink.{region}.kusto.windows.net DNS zone ID. |
| `blob_zone_id` | Supply the existing privatelink.blob.core.windows.net DNS zone ID. |
| `queue_zone_id` | Supply the existing privatelink.queue.core.windows.net DNS zone ID. |
| `table_zone_id` | Supply the existing privatelink.table.core.windows.net DNS zone ID. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Check query and ingestion resolution from approved clients. Test external rejection and outbound denial. Confirm encryption, zone placement and the lock.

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

No database, tenant grants, ingestion route, external destination or recovery copy is provisioned. Test the database definition restore before adding data. Remove the read-only lock only for an approved change, including database onboarding. Restore it immediately and verify that unauthorised changes fail.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
