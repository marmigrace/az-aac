---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# Roll out stateless Linux workers in a Flexible scale set

Guidance, version 0.1, 13 December 2026. Proposed owner role is the compute platform owner.
Azure plan, deployment, scaling and recovery tests are **NOT RUN**.

## Use this pattern?

Scale-in can erase a worker and all local changes. Store committed records and work checkpoints outside every instance.

Choose [compute-vmss-standard](../../pattern-catalogue.yaml) for a group of interchangeable virtual machines (VMs) that need operating system control.
[Flexible orchestration](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes) gives operators standard VM interfaces and avoids a Uniform exception.
The [module](../../../infra/terraform/modules/compute/vm-scale-sets/README.md) defines one Linux model with manual upgrades and a local health check.
It leaves routing, job draining, guest installation and automatic scaling outside the model.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Each machine carries unique records | Replacing a worker may lose those records | Assess a separately protected VM design |
| Nobody can drain work or test health | Capacity changes can interrupt jobs | Review managed hosts in the [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md) |

Estimate peak instance hours, spare rollout capacity, disks, telemetry, traffic routing and egress.

### What you supply

Use the [scale set example](../../../infra/terraform/examples/vm-scale-sets/README.md) independently of the individual VM root.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `name`, `tags` | Approved placement and all four cost tags | Platform owner |
| `size`, `image_version` | Eligible size and exact Ubuntu 22.04 Gen2 version from the release record | Image owner |
| `zones`, `capacity` | Two or three distinct zones. Minimum covers the zone count, desired stays within bounds and maximum cannot exceed 100 | Capacity owner |
| `subnet_id`, `identity_id` | Private subnet with spare addresses and an existing user-assigned managed identity | Network and identity owners |
| `admin_username`, `ssh_public_key` | Named operator and public Ed25519 Secure Shell key for approved bootstrap only | Security owner |
| Deployer identity | Manage the scale set and extensions, join the subnet, assign the identity and access state | Access owner |
| State backend | Dedicated key in a protected Azure Storage backend, separate from workload and subnet state | State owner |

The 100-instance ceiling is a design choice. Strict zone balancing can prevent allocation if any selected zone lacks capacity. The bounds constrain Terraform input. They do not cap out-of-band changes or guarantee allocation.

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Orchestration mode | No in-place mode change | Confirm Flexible fits before creation |
| Change fault domain count, remove a zone or change upgrade mode | [AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/orchestrated_virtual_machine_scale_set) can replace the group | Budget a second set and a staged traffic switch |
| Reduce capacity, replace or reimage | In-flight work and local disk contents are at risk | Drain all possible removal candidates, checkpoint and test retries first |

## Logical diagram

Follow how a model update reaches workers and how their health affects the next rollout step.

![A Flexible scale set spreads private workers across zones. Health checks inform operator decisions and committed work stays external.](../../diagrams/compute-vmss-standard-logical.drawio.svg)

The operator controls batch size and progression. A healthy instance alone cannot confirm that accepted work finished.
[Editable logical view](../../diagrams/compute-vmss-standard-logical.drawio)

## Assumptions, dependencies and constraints

The workload can retry interrupted work without repeating a committed change.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Capacity and placement | Compute owner | Check zone and size support, host encryption registration, subnet headroom, boot time and regional quota |
| Private network | Network owner | Verify management restrictions, explicit outbound route and private name resolution on new workers |
| Local health response | Application owner | Install the application and check its dependencies before returning success. A bare image lacks that service |
| Monitoring | Operations | Collect instance health, guest access, patch and threat reports. Route alerts before accepting jobs |

## Build it

Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the repository. Never publish a plan.

Require an external control for disk and snapshot tags at creation and `NetworkAccessPolicy=DenyAll`. Verify that the bootstrap key has named custody and an expiry.
These Azure steps are untested. Require deployment authority, spend approval and protected private inputs first.

1. Open `infra/terraform/examples/vm-scale-sets` and run `terraform init -input=false -backend-config="${BACKEND_FILE:?}"` followed by `terraform validate`. Confirm the expected state key.
2. Save `terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"` and inspect `terraform show "${PLAN_FILE:?}"` privately.
3. Check Flexible mode, one fault domain for maximum spreading, host encryption, private interfaces, explicit image version and manual upgrades. Reject unapproved scale-in, replacement or automatic repair.
4. Run the [saved plan check](#check-the-saved-plan-before-applying-it). Run `terraform apply "${PLAN_FILE:?}"` only after review. It worked if the group reports the agreed mode, model and instance count. Check actual placement independently.
5. Supply the guest service. Verify [Application Health](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-health-extension) reports each local `/health` result on port 8080. Keep this probe on loopback only.
6. Test a failed dependency and a refused administrative connection on a new instance. Withhold traffic unless both controls respond correctly.
7. Rehearse [manual upgrades](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-upgrade-policy) in the [runbook](../../runbooks/vm-scale-sets-operations.md). Existing instances can still run the previous model.

### Check the saved plan before applying it

From the example directory, run the [Open Policy Agent check](../../../infra/policy-as-code/opa/vm-scale-sets/VMSS_STD_006.rego) and review its [tests](../../../infra/policy-as-code/opa/vm-scale-sets/VMSS_STD_006_test.rego).
It checks one model with host encryption enabled. It rejects deletion or replacement of the checked resources.
Stop on any error or denial. A passing check does not cover the other settings.

```sh
set -o pipefail
terraform show -json "${PLAN_FILE:?}" | opa eval --stdin-input --data ../../../policy-as-code/opa/vm-scale-sets --fail 'count(data.vmscalesets.candidate.deny) = 0'
```

## Requirement inheritance

The [VM Scale Sets standard](../../standards/vm-scale-sets.md) applies. The operator must verify guest controls on every new worker.

| ID | Disposition | Reason |
| --- | --- | --- |
| VMSS-STD-001 | Inherited | The orchestrated resource selects Flexible. Check actual mode |
| VMSS-STD-002 | Inherited | Replace one worker and compare external committed records |
| VMSS-STD-003 | Inherited | Inspect private interfaces and test denied public administration after scale-out |
| VMSS-STD-004 | Inherited | Verify the supplied subnet permits only required destinations |
| VMSS-STD-005 | Inherited | Check the assigned identity and effective grants on new workers |
| VMSS-STD-006 | Inherited | Read back host encryption on the model and each instance |
| VMSS-STD-007 | Inherited | Select zones and test surviving capacity during a simulated outage |
| VMSS-STD-008 | Inherited | Omit automatic scale-in and require a drain exercise before reduction |
| VMSS-STD-009 | Inherited | Validate bounds against measured load, quota and rollout headroom |
| VMSS-STD-010 | Inherited | Supply the endpoint and test the health extension on failed dependencies |
| VMSS-STD-011 | Inherited | Check effective Defender for Servers protection per eligible worker |
| VMSS-STD-012 | Inherited | Pause between manual batches for an explicit health decision |
| VMSS-STD-013 | Inherited | Restore both the old image and model in a drill |
| VMSS-STD-014 | Inherited | Review repeated capacity reversals and cost before another change |
| VMSS-STD-015 | Inherited | Set group tags and verify instance and attached resource tags separately |

## Run it

Operations owns health and rollout. The application owner drains jobs, verifies results and authorises return to service.

| Alert | Signal | Note |
| --- | --- | --- |
| Failing batch | Extension status and synthetic transaction | Stop rollout and use [rollback](../../runbooks/vm-scale-sets-operations.md) |
| Shortfall | Healthy capacity by zone versus demand | Check quota and addresses before adding workers |

| Change | How to do it safely |
| --- | --- |
| New image | Hold concurrent scaling. Check one new worker and roll back on failed health or lost work |
| Smaller group | Drain possible victims. Verify external results and inspect residual disks and interfaces |

### Well-Architected trade-offs

| Pillar | Choice and consequence |
| --- | --- |
| Reliability | Multiple zones require spare capacity for loss of a zone |
| Security | Shared identity increases exposure. Limit grants to one trust boundary |
| Cost Optimization | Price the maximum and temporary overlap during replacement |
| Operational Excellence | Manual rollout limits simultaneous change but needs an operator at each step |
| Performance Efficiency | Size for queue age, peak load and cold start time |

## Gaps and limits

No matching Checkov or Azure Policy rule enforces this profile. The isolated plan check above needs an explicit invocation.

The [control register](../../standards/all-resources/coverage.yaml) gives no scale set checks for GR-001, GR-002 or GR-003.
Check paths, encrypted connections and tags on actual workers. Subnet checks cannot prove these outcomes.
Microsoft's orchestration and upgrade pages differ on upgrade support. Verify effective manual mode before changing any model.
Actual zone spread, quota, guest readiness and safe draining remain unproven.

## Sources

See [scale set decisions SS-DEC-001 to SS-DEC-007](../../reference-architectures/compute/azure-virtual-machine-scale-sets-platform.md),
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and [source evidence](../../../sources/claims/compute-vmss-standard.yaml).
Apply the supporting [VM](../../standards/virtual-machines.md), [network](../../standards/virtual-network.md),
[security](../../standards/network-security-inspection.md), [disk](../../standards/managed-disks.md), [identity](../../standards/managed-identity.md) and [monitoring](../../standards/azure-monitor.md) standards.
