# Private Databricks workspace for classic compute module

Deploy a Premium workspace with dedicated compute subnets and a private API endpoint.

## Overview

**Workspace replacement risks losing definitions and managed storage. Export notebooks and verify a recovery copy first.**

Read the [resource standard](../../../../../architecture/standards/databricks.md). Use the [runnable example](../../../examples/databricks/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/databricks_workspace) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Prepare the delegated subnets, associated security groups, restricted egress, connector permissions and [private DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns). Use a third subnet with private routing from clients and compute.

## Install

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

Prepare [module inputs](variables.tf) in the calling root. Check formatting before changing the profile.

```sh
terraform fmt -check -recursive
```

| Input | Contract |
| --- | --- |
| `name` | Use a lower-case resource name of 3 to 24 letters or digits. Start with a letter. |
| `resource_group_name` | Use an existing resource group of 1 to 90 letters, digits, underscores or hyphens. |
| `location` | Supply an approved Azure region code in lower case. |
| `tags` | Set cost_centre, environment, owner and data_classification to approved non-blank values. Keep tag keys unique regardless of case. |
| `virtual_network_id` | Supply the virtual network resource ID in this subscription. |
| `host_subnet_name` | Give a delegated host subnet name of 2 to 64 letters, digits, underscores or hyphens. |
| `container_subnet_name` | Use a separate delegated container subnet name of 2 to 64 letters, digits, underscores or hyphens. |
| `access_connector_id` | Supply the existing managed identity access connector resource ID in this subscription. |
| `private_endpoint_subnet_id` | Supply the private endpoint subnet ID in the deployment subscription. |
| `private_dns_zone_id` | Supply the existing privatelink.azuredatabricks.net DNS zone ID. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Check API resolution and denial from a public client. Test both control plane and default storage connectivity. Verify storage grants and the regional browser authentication endpoint separately.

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

The network owner must complete browser authentication and storage endpoints before enabling users. Verify serverless restrictions outside Terraform. Compute, Unity Catalog, access grants, audit and jobs remain separate.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../../LICENSE).
