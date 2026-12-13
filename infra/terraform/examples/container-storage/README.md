# Azure Container Storage installer example

Install the Azure Container Storage v2 installer on an existing cluster for disposable local storage.

## Overview

**Node loss can destroy local data. Stop if existing storage pools, workloads or previous extensions could be disrupted.**

Read the [resource standard](../../../../architecture/standards/container-storage.md). Use the [data module](../../modules/data/container-storage/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/kubernetes_cluster_extension) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Require a compatible private cluster, a dedicated node pool with free NVMe devices and a matching upgrade rehearsal. Accept automatic extension updates explicitly.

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
| `cluster_id` | Use an existing Azure Kubernetes Service cluster ID. |
| `upgrade_rehearsal_ref` | Give an upgrade rehearsal reference of 4 to 64 letters, digits, dots, dashes or underscores. |
| `workload_class` | Use only rebuildable workloads that tolerate loss of a node. |

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Confirm installer health. The cluster owner must create an approved StorageClass separately, verify the driver, test claim binding and rebuild after node loss.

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

Follow the [installer instructions](https://learn.microsoft.com/en-us/azure/storage/container-storage/install-container-storage-aks). The installer creates no storage class here. The cluster owner controls admission, node labels and backing resource tags. Durable claims and Elastic SAN are outside this profile.
Restrict state and plan access. Keep raw evidence private.
The operator must verify access, encryption and ownership separately from the mock plans.

## Licence

See the [repository licence](../../../../LICENSE).
