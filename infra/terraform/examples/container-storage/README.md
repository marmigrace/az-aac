# Azure Container Storage example

Install Azure Container Storage v2 on an existing cluster. Optionally add a Linux node pool for disposable local NVMe storage.

## Overview

**Node loss can destroy local data. Stop if existing storage pools, workloads or previous extensions could be disrupted.**

Read the [resource standard](../../../../architecture/standards/container-storage.md). Use the [data module](../../modules/data/container-storage/README.md).
The [direct AzureRM resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/kubernetes_cluster_extension) keeps the planned settings visible to the tests.
This profile has a single service boundary and requires no additional module provider.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 release.
Pre-register the required resource providers. Limit write access to this change and its named dependencies.
Require a compatible private cluster and a matching upgrade rehearsal. Use an existing dedicated pool or supply the optional pool settings. Accept automatic extension updates explicitly.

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
| `nvme_pool` | Optional. Use the [mock example](tests/nvme.tftest.hcl) for the object shape. Replace all example values, including the image digest. |

### Prepare the cluster

Leave `nvme_pool` unset for the installer alone. Supplying it creates billable
compute. Confirm the selected size supports host encryption and has enough
unused NVMe capacity per node. Check subnet capacity, quota, image pull rights
and scheduling restrictions. The node selector places this pod on the new pool.
The cluster owner must restrict other workloads through admission controls.
Review pool rotation separately before changing its size or subnet.

Read back the resource at `id` and compare the [outputs](outputs.tf) with the reviewed plan.
Confirm installer health before the cluster phase.

### Hand over the Kubernetes objects

Terraform returns YAML in `cluster_manifests`. It does not connect to Kubernetes.
The [v2 local NVMe design](https://learn.microsoft.com/azure/storage/container-storage/use-container-storage-with-local-disk)
uses a StorageClass and node capacity instead of a legacy storage pool object.

1. Check [driver placement](https://learn.microsoft.com/azure/storage/container-storage/manage-local-container-storage-interface-driver-placement)
   against actual pool labels. Review every local class. An unscoped class can
   place drivers outside the selected pool. Compare `storage_class` with the
   pool-specific `local-nvme-<pool>` class. Reuse an identical class or reconcile it once through
   the approved cluster delivery process. Stop on an ownership conflict.
2. Check the local disk driver and available capacity before submitting
   `workload` in the existing namespace. Supply a reviewed image that runs as
   user 10000 with a read-only root and writes disposable files to `/scratch`.
3. Check scheduling, claim binding and write access. Rehearse node loss
   and rebuild. Remove the pod and check claim cleanup before removing
   the pool or extension. Keep shared storage classes in place.

| Requirement | Planned setting | Operator check |
| --- | --- | --- |
| ACST-STD-002, ACST-STD-006 | Rebuildable workloads, ephemeral claim and explicit class | Review class access, placement and recovery after node loss. |
| ACST-STD-008, ACST-STD-015 | Host encryption and required pool tags | Verify encryption coverage and inherited tags on backing resources. |
| ACST-STD-011, ACST-STD-014 | Upgrade rehearsal reference and explicit capacity request | Confirm the rehearsal, throughput and capacity for the chosen VM size. |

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
