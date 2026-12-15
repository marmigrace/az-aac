# Zone-redundant MySQL Flexible Server example

Build a MySQL 8.4 server in a delegated subnet with encrypted connections and a zonal standby.

## Overview

**Deleting the server can remove recovery points. Obtain an independent copy before unlocking or replacing it.**

Read the [resource standard](../../../../architecture/standards/mysql.md). Use the [data module](../../modules/data/mysql/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/mysql_flexible_server) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

[Network mode](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-networking) is fixed after creation. Check the delegated subnet and DNS before the first plan.
Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Confirm GP D2ds v4 capacity across zones, subnet delegation and the existing linked private zone. Inject the same secret at plan and apply from a protected source. Rotate the bootstrap secret by increasing its revision. Never supply it in a committed file.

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
| `delegated_subnet_id` | Use the dedicated delegated MySQL subnet in this subscription. |
| `private_dns_zone_id` | Supply the existing private.mysql.database.azure.com DNS zone ID. |
| `bootstrap_login` | Enter a distinct administrator name of 5 to 24 lower-case letters or digits starting with a letter. |
| `bootstrap_password` | Inject an ephemeral bootstrap secret of 16 to 32 characters from a protected secret provider. |
| `password_revision` | Supply a positive whole rotation revision of up to 999999. |
| `retention_days` | Select 7 to 35 whole days to cover the recovery window. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Verify DNS, standby zone and certificate checks. Try a plaintext session and require rejection. Rehearse recovery to another server and measure client reconnection.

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

The bootstrap password is ephemeral and passed to a write-only provider field. Provision application identities, Entra administration, grants, audit export, Defender and storage alerts separately. Keep application access closed until verified.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
