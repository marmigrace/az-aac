# Private Elastic SAN volume group example

Attach one private volume group to an existing private Elastic SAN for one host trust boundary.

## Overview

**Deletion can destroy volumes. Never retire a group until every initiator disconnects and every child is accounted for.**

Read the [resource standard](../../../../architecture/standards/elastic-san.md). Use the [data module](../../modules/data/elastic-san/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/elastic_san_volume_group) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Require signed GR-002 approval for unencrypted iSCSI and evidence of disabled public SAN access. AzureRM 4.81 does not expose that switch on its SAN resource. Verify scope and expiry outside Terraform.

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
| `resource_group_name` | Use the existing endpoint resource group. |
| `location` | Supply the endpoint subnet region code in lower case. |
| `tags` | Tag the private endpoint with cost_centre, environment, owner and data_classification. Keep tag keys unique regardless of case. |
| `elastic_san_id` | Use the existing private Elastic SAN resource ID in this subscription. |
| `transport_exception_ref` | Give a signed GR-002 exception reference of 4 to 64 letters, digits, dots, dashes or underscores. |
| `private_san_review_ref` | Give a private SAN verification reference of 4 to 64 letters, digits, dots, dashes or underscores. |
| `private_endpoint_subnet_id` | Supply the private endpoint subnet ID in the deployment subscription. |
| `private_dns_zone_id` | Supply the existing privatelink.blob.core.windows.net DNS zone ID. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Confirm [the volume group connection](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-configure-private-endpoints) and [DNS zone](https://learn.microsoft.com/azure/private-link/private-endpoint-dns). Check the SAN ID and group name. Test both allowed and denied initiators before allocating storage.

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

The module never creates a SAN, volume or initiator grant. Separate host populations. Limit endpoint traffic to approved clients. Decision identifiers cannot authenticate approvals. Verify the existing SAN tags independently.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
