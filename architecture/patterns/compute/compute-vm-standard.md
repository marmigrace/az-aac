---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# Run one private Ubuntu virtual machine in an availability zone

Guidance, version 0.1, 13 December 2026. Proposed owner role is the compute platform owner.
Azure plan, deployment, recovery and client tests are **NOT RUN**.

## Use this pattern?

Treat the operating system disk as disposable. Replacement can erase guest files.
Keep all committed work outside the virtual machine (VM).

Use [compute-vm-standard](../../pattern-catalogue.yaml) when one server needs operating system control and the workload can wait for a rebuild.
The [module](../../../infra/terraform/modules/compute/virtual-machines/README.md) creates one Linux VM with host encryption and boot diagnostics.
The example deletes its `StandardSSD_LRS` operating system disk with the VM. Secure Boot and a virtual trusted platform module are enabled.
It attaches an existing private network interface and user-assigned managed identity.
The workload team supplies the application, patch process, telemetry and recovery tests.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Service must survive a zone outage | One VM stops serving during an outage | Distribute replicas and dependencies across zones |
| Records must survive on attached disks | No retained data disk or detach contract | Design a separate disk lifecycle and prove retention |
| A managed host meets the need | Guest maintenance adds work | Follow the [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md) |

Estimate compute hours, managed disk, monitoring, security, network and optional backup charges before reserving capacity.

### What you supply

Use the [VM example](../../../infra/terraform/examples/virtual-machines/README.md). Replace all synthetic values outside the repository.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `zone`, `name` | Approved scope, one supported zone and unique name | Platform owner |
| `image_version`, `size` | Exact supported [Ubuntu 22.04 Gen2 image](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/cli-ps-findimage) version and measured size | Image owner |
| `network_interface_id`, `subnet_id` | Unattached interface in the designated private subnet, no public address or inbound translation | Network owner |
| `identity_id` | Existing identity with only the workload grants | Identity owner |
| `admin_username`, `ssh_public_key` | Named bootstrap administrator and public Ed25519 Secure Shell (SSH) key | Guest owner |
| `tags` | Approved cost_centre, owner, environment and data_classification | Finance and workload owners |
| Deployer identity | VM and disk creation, interface read and join, identity assignment and state access at the required scopes | Access owner |
| State backend | Dedicated key in the protected Azure Storage backend, separate from network, identity and backup | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Change zone, image or SSH key via [AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/linux_virtual_machine) | Replacement can remove the current guest | Stage a new VM on a separate interface and retain the old route for rollback |
| [Delete attached resources](https://learn.microsoft.com/en-us/azure/virtual-machines/delete) | Delete removes the resource permanently | Review every delete option and the provider settings. Stop if any required disk or external interface is at risk |
| Reuse a legacy encrypted image or disk | [Azure Disk Encryption retires on 15 September 2028](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate) | Exclude these workloads and their backups until a separate migration and restore pass |

## Logical diagram

The view follows the VM's private access and the services the platform owner must arrange.

![A zonal Ubuntu VM uses an external private interface and identity. Operations receives health signals.](../../diagrams/compute-vm-standard-logical.drawio.svg)

The VM owns no subnet or identity. Trace each external path before releasing the guest.
[Editable logical view](../../diagrams/compute-vm-standard-logical.drawio)

## Assumptions, dependencies and constraints

The workload tolerates planned and unplanned downtime.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Regional release | Image owner | Match `Canonical:0001-com-ubuntu-server-jammy:22_04-lts-gen2:<version>` to signed-off inventory. Reject `latest` and unavailable versions. `22.04.202501010` is synthetic test data |
| [Host encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/disks-enable-host-based-encryption-cli) | Compute owner | Check feature registration, size support and quota in the chosen zone |
| Access and egress | Network owner | Inspect the interface, effective security rules, routes and name resolution. Include load balancer paths. The provider can omit inbound translation rules |
| Guest support | Operations | Verify patch deadline, approved update path, heartbeat collector and Defender for Servers coverage |

## Build it

Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the repository. Never publish a plan.

Require external controls for disk and snapshot tags at creation and `NetworkAccessPolicy=DenyAll`. Stop if either is missing.
Obtain approval for local key bootstrap and the transition to controlled administration.
These Azure steps are untested. Proceed only after deployment approval, cost review and confirmation of the isolated backend.

1. Open `infra/terraform/examples/virtual-machines`. Confirm the approved input and backend files target the test scope.
2. Run `terraform init -input=false -backend-config="${BACKEND_FILE:?}"` and `terraform validate`. It worked if both succeed against the expected backend.
3. Run `terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"`, then `terraform show "${PLAN_FILE:?}"`. Keep the plan private.
4. Check one new VM, a pinned image, host encryption, password sign-in disabled, one private interface and the agreed identity. Reject unexpected changes or deletion.
5. Run the [saved plan check](#check-the-saved-plan-before-applying-it). Apply only that reviewed file with `terraform apply "${PLAN_FILE:?}"`. It worked if the VM readback matches the plan and the boot log shows a healthy guest.
6. Test private SSH and a denied public route. Verify approved package downloads, blocked egress and least-privilege workload access. Hold release on any unexpected result.
7. Run the [guest checks](../../runbooks/virtual-machines-operations.md). Record the VM ID privately for separate backup intake. No protection follows automatically.

### Check the saved plan before applying it

From the example directory, run the [Open Policy Agent check](../../../infra/policy-as-code/opa/virtual-machines/VM_STD_003.rego) and review its [tests](../../../infra/policy-as-code/opa/virtual-machines/VM_STD_003_test.rego).
It checks one VM with host encryption enabled. It rejects deletion or replacement of the checked resources.
Stop on any error or denial. A passing check does not cover the other settings.

```sh
set -o pipefail
terraform show -json "${PLAN_FILE:?}" | opa eval --stdin-input --data ../../../policy-as-code/opa/virtual-machines --fail 'count(data.virtualmachines.candidate.deny) = 0'
```

## Requirement inheritance

The [Virtual Machines standard](../../standards/virtual-machines.md) applies. Inheritance assigns work, without claiming it passed.

| ID | Disposition | Reason |
| --- | --- | --- |
| VM-STD-001 | Not applicable | No disk may hold state that must outlive this VM. Stop on any exception to that scope |
| VM-STD-002 | Not applicable | Only new images without legacy disk encryption qualify |
| VM-STD-003 | Inherited | The module enables host encryption. Read it back on the running VM |
| VM-STD-004 | Inherited | Check the supplied interface and attempt denied public access |
| VM-STD-005 | Inherited | Network owner tests the update route and a denied destination |
| VM-STD-006 | Inherited | Guest owner limits the bootstrap key and checks effective administrators |
| VM-STD-007 | Inherited | Supply the identity and verify allowed and refused operations |
| VM-STD-008 | Not applicable | Select only where one-zone downtime is acceptable |
| VM-STD-009 | Inherited | Rebuild each image and size combination in isolation |
| VM-STD-010 | Not applicable | Workload records live outside this VM |
| VM-STD-011 | Inherited | Operations tests the missing heartbeat alert |
| VM-STD-012 | Inherited | Security checks effective protection on supported machines |
| VM-STD-013 | Inherited | Guest owner checks patch deadlines and restarts |
| VM-STD-014 | Inherited | Pin the version and verify image provenance and support |
| VM-STD-015 | Inherited | Compare peak use with cost before renewal |
| VM-STD-016 | Inherited | Check VM tags and reconcile the attached resource tags separately |

## Run it

Compute owns image replacement. Operations owns guest visibility. The workload owner accepts service recovery.

| Alert | Signal | Note |
| --- | --- | --- |
| Guest silent | Last heartbeat by VM and boot diagnostics | Check [guest recovery](../../runbooks/virtual-machines-operations.md) before restarting |
| Unexpected privileged login | Guest authentication and activity logs | Isolate access and preserve evidence |
| Capacity pressure | Processor, guest memory, disk latency and throughput | Compare with service latency before resizing |

| Change | How to do it safely |
| --- | --- |
| Patch or replace | Preserve the approved image and guest configuration. Test one isolated successor and switch only after the service check |
| Remove | Check protection and retained assets before deleting the VM. Verify the external interface survives |

### Well-Architected trade-offs

| Pillar | Choice and consequence |
| --- | --- |
| Reliability | One zone lowers standing capacity. Agree a measured rebuild time |
| Security | Key-only bootstrap still needs named custody, rotation and access review |
| Cost Optimization | Review idle hours and continuing disk and service charges |
| Operational Excellence | Pair boot logs with guest heartbeat and patch reports |
| Performance Efficiency | Measure peak guest memory and disk saturation alongside processor demand |

## Gaps and limits

The [control register](../../standards/all-resources/coverage.yaml) (`compute/virtual-machines`) records no VM-specific Checkov, OPA or Azure Policy rules for GR-001, GR-002 or GR-003. The isolated `VM_STD_003.rego` plan check above needs an explicit invocation.
Partial [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) controls (`VM-STD-014`: Checkov, OPA and an Audit Azure Policy definition) check pinned VM images against an owner-supplied approved-image list, without verifying provenance, patching or live assignments.
Check effective routes, encrypted transports and all taggable resources manually.
No image availability, quota, telemetry, backup, recovery time or workload result has been verified.

## Sources

[VM design and decisions VM-DEC-001 to VM-DEC-005](../../reference-architectures/compute/azure-virtual-machine-platform.md) and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) guide placement.
Apply the [virtual network](../../standards/virtual-network.md), [network security](../../standards/network-security-inspection.md), [managed disks](../../standards/managed-disks.md),
[managed identity](../../standards/managed-identity.md), [monitoring](../../standards/azure-monitor.md) and [backup](../../standards/backup.md) standards where used.
See [source evidence and open checks](../../../sources/claims/compute-vm-standard.yaml).
