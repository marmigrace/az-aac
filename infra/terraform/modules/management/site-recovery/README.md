# Zone-to-zone Site Recovery module

Deleting the protected item stops replication. A failover commit removes earlier recovery point choices. Replication can copy damaged data.
`prevent_destroy` blocks a planned deletion or replacement while these resource blocks remain in configuration. It cannot stop portal changes or removal of the blocks.
Changes to VM, disk, zone, policy identity or container placement can require replacement. Review the saved plan before authorising any change.

This module configures one existing standalone Azure VM for recovery into another zone in the same region.
It creates one regional fabric, two protection containers, a replication policy, a container mapping and a protected VM item.
It does not run failover, commit, reprotection, failback or cleanup jobs.

## Prerequisites

The adopter supplies an existing vault, target resource group, dedicated cache, update Automation account, networks, subnets, VM, NIC and every managed disk.
All dependencies must be in one subscription and region. No sibling modules are called.
The cache lookup reads metadata without requesting storage keys.

Read the [pattern](../../../../../architecture/patterns/management/management-siterecovery-standard.md) before supplying inputs.
Microsoft documents [supported regions and zonal restrictions](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-enable-zone-to-zone-disaster-recovery).
This profile excludes unmanaged disks, ZRS VM disks, multiple NICs or IP configurations, VM scale sets and cross-region recovery.
Terraform checks the supplied NIC and disks. The adopter must verify the full VM attachment inventory, actual VM zone, OS and feature compatibility.

Supply six `readiness` references to completed reviews. Blank references fail validation. These declarations do not authenticate an approval or prove Azure configuration.
The reviews cover compatibility, dedicated cache, network paths and isolated tests, encryption, independent backup and recovery authority.
Keep references free of secrets. They become part of configuration and state.

The cache review must resolve soft-delete exclusions, supported redundancy, firewall and trusted-service behaviour, vault identity and storage access.
Do not reuse the shared blob module's soft-delete defaults for this cache.
Resolve applicable network and storage-standard exceptions through the adopter's approval process before providing the review reference.
The module does not create an exception, relax cache controls or grant a role.

## Inputs

| Input | Purpose |
| --- | --- |
| `name`, `location`, `vault` | Dedicated object prefix, approved region and existing vault |
| `source_vm` | Standalone VM, source zone, private NIC and source VNet IDs |
| `target` | Different resource group and zone, recovery/test VNets and subnet names, recovery VM size |
| `managed_disks` | Full disk inventory and explicit LRS replica/recovery types, optional target disk encryption sets |
| `cache_storage_account_id` | Existing dedicated and compatible cache |
| `automation_account_id` | Existing account authorised for automatic Mobility service updates using system-assigned identity |
| `policy` | Recovery point retention and application-consistent snapshot frequency, in whole minutes |
| `readiness` | References to all six completed adopter reviews |

The profile accepts 60 to 4320 minutes of retention. The snapshot interval must be between 60 minutes and the chosen retention.
These are example limits. Retention and snapshot intervals do not guarantee a recovery point or recovery time objective.
The target VM size is explicit. Operators must verify quota and capacity before enabling replication.

## Outputs

Outputs expose the regional fabric, source/target containers, mapping, policy and protected item IDs.
Treat a protected item ID as configuration output. It does not establish replication health or recoverability.

## Validation

1. Run `terraform init -backend=false` in this directory with the pinned AzureRM provider available.
2. Run `terraform validate` and `terraform test`. Tests mock every dependency read and perform no Azure operation.
3. Inspect both positive setting assertions and refusal cases in `tests/requirements.tftest.hcl`.
4. Use the [example root](../../../examples/site-recovery/) for environment inputs and a separately configured backend.

AzureRM is pinned to 4.81.0. Its [same-region fixture](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/recoveryservices/site_recovery_replicated_vm_resource_test.go#L1336) uses one fabric for both zones.
No Azure deployment, recovery exercise or independent acceptance is recorded for this module.

## Requirement mapping and remaining work

| Requirement | Terraform scope | Still requires external verification |
| --- | --- | --- |
| ASR-STD-001 | Recovery resource group, networks, existing subnets, source NIC and disk dependencies | DNS, traffic redirection and dependency reachability |
| ASR-STD-002 | Distinct test VNet and explicit test subnet, no recovery public IP attached | Effective isolation, routes, peering and denied production access |
| ASR-STD-004 | Explicit cache and optional target disk encryption set mapping | Transport, key access, cache configuration and host encryption before releasing recovered VMs |
| ASR-STD-005 | One region, different zones and supported profile disk types | Current service support and acceptance of regional-loss exposure |
| ASR-STD-008 | Explicit retention and application-consistent snapshot interval | Measured lag, consistency, workload RPO and recovery-point age |
| ASR-STD-014 | Automatic Mobility updates with system-assigned authentication | OS/kernel support, account roles, agent update success and complete VM inventory |
| Other requirements | Review references and the linked runbook preserve operator decisions | Privileges, capacity, backups, health alerts, drift response, rehearsal, return and costs |

No service-specific Checkov, OPA or Azure Policy coverage is claimed. Follow the [runbook](../../../../../architecture/runbooks/site-recovery-operations.md).
