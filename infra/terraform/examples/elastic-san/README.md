# Private Elastic SAN example

Attach a private volume group to an existing Elastic SAN or create a new private SAN and its volumes.

## Overview

**Deletion can destroy volumes. Never retire a group until every initiator disconnects and every child is accounted for.**

Read the [resource standard](../../../../architecture/standards/elastic-san.md). Use the [data module](../../modules/data/elastic-san/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/elastic_san_volume_group) keeps the planned settings visible to the tests.
The [SAN API](https://learn.microsoft.com/azure/templates/microsoft.elasticsan/2025-09-01/elasticsans) lets the module disable public access in the creation request.
AzAPI 2.14.0 manages the parent. AzureRM 4.81.0 manages the group, private endpoint and [volumes](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/elastic_san_volume).
Keep all volumes in one host trust boundary.

## Prerequisites

Use Terraform 1.11 or later within version 1 and both pinned providers.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Require signed GR-002 approval for unencrypted iSCSI and evidence of disabled public SAN access. AzureRM 4.81 does not expose that switch on its SAN resource. Verify scope and expiry outside Terraform.

## Install

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

Choose one parent. Supply `elastic_san_id` to keep the existing group-only profile.
To create storage, omit that ID and supply the following input alongside the endpoint and review inputs.
These values illustrate sizing only. Check regional zone redundancy, capacity limits, throughput and cost first.

```hcl
managed_san = {
  name              = "sanexample"
  base_size_tib     = 1
  extended_size_tib = 1
  volumes_gib       = { journal = 256, payload = 1024 }
}
```

The new SAN uses the endpoint resource group and region. The subnet ID supplies its subscription.
Base capacity and extra capacity use tebibytes. The volume map uses gibibytes.
The profile limits each volume to 16,384 GiB and the total to the provisioned capacity.
Keep volume keys stable. Review every replacement or reduction before proceeding.
Terraform blocks destruction of managed volumes and the SAN while the lifecycle rules remain in the configuration.
Removing a resource block can remove this protection.

| Requirement | What the module sets | What the operator verifies |
| --- | --- | --- |
| ESAN-STD-001, ESAN-STD-002, ESAN-STD-005 | One volume group, private endpoint and DNS zone group | Check host separation, DNS links and allowed and denied initiators. |
| ESAN-STD-003, ESAN-STD-008 | New SAN with public access disabled and Premium_ZRS | Verify private access and regional support. Check existing SAN settings separately. |
| ESAN-STD-006, ESAN-STD-007 | Mandatory decision references and platform encryption at rest | Verify the signed transport exception before deployment. |
| ESAN-STD-014, ESAN-STD-015 | Deletion protection for the new SAN and volumes | Confirm initiator disconnects, independent recovery and child inventory before removal. |
| ESAN-STD-016, ESAN-STD-017 | Separate capacity inputs and tags for the new SAN and endpoint | Review headroom, budget, quotas and tags. |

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
| `elastic_san_id` | Existing private SAN ID. Omit when creating a SAN. |
| `managed_san` | Optional new SAN name, base size, extra size and volume sizes. |
| `transport_exception_ref` | Give a signed GR-002 exception reference of 4 to 64 letters, digits, dots, dashes or underscores. |
| `private_san_review_ref` | Give a private SAN verification reference of 4 to 64 letters, digits, dots, dashes or underscores. |
| `private_endpoint_subnet_id` | Supply the private endpoint subnet ID in the deployment subscription. |
| `private_dns_zone_id` | Supply the existing privatelink.blob.core.windows.net DNS zone ID. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Confirm [the volume group connection](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-configure-private-endpoints) and [DNS zone](https://learn.microsoft.com/azure/private-link/private-endpoint-dns). Check the SAN ID and group name. Test both allowed and denied initiators before writing data.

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

The sensitive `iscsi_targets` output returns volume resource IDs, hostnames, ports and target names.
The host team configures initiators, multipath, access rules and writer coordination separately.
Run a reconnect test and verify independent backups, alerts and access reviews before writing data.
The module grants no initiator access. Separate host populations. Limit endpoint traffic to approved clients. Decision identifiers cannot authenticate approvals. Verify the existing SAN tags independently.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
