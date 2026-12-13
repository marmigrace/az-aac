---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Attach a recoverable data disk to one private writer

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Creating a replacement disk does not restore its contents. Capture an application-consistent copy before resizing or reattaching the volume.**

## Use this pattern?

Create an empty Premium ZRS data disk for one writer with network export denied. The compute owner controls attachment and deletion behaviour.
[DenyAll blocks export of the individual disk or snapshot](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-storage.md) and the [reference architecture](../../reference-architectures/data/azure-managed-disks-platform.md) to check fit.
You need operating system disks, or per-VM or clustered data disks.

| Outside this profile | Decision |
| --- | --- |
| You need a file share. For many large, input and output heavy workloads, Elastic SAN can be more cost effective. | Revisit the service choice with the workload owner before committing capacity. |

Estimate provisioned capacity, snapshots and throughput against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/managed-disks/README.md) through its [example](../../../infra/terraform/examples/managed-disks/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/managed-disks/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `size_gib`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm host and regional compatibility, expected throughput, cache encryption and the intended detach behaviour on host removal. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Creating a replacement disk does not restore its contents. Capture an application-consistent copy before resizing or reattaching the volume.
[Microsoft recommends restricting disk transfers](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-disk-storage).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Attach a recoverable data disk to one private writer. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-disks-managed-logical.drawio.svg)

[Editable logical view](../../diagrams/data-disks-managed-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm host and regional compatibility, expected throughput, cache encryption and the intended detach behaviour on host removal.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/managed-disks` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/managed-disks` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm the host supports this disk and agree who retains the disk after the test. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Arrange attachment to an authorised test host and recovery storage separately.
6. Mount a test disk, write a known file and verify it through a separate recovery copy. Check that an export request is refused.

## Requirement inheritance

Apply the [resource standard](../../standards/managed-disks.md) at the stated level. The [operating procedure](../../runbooks/managed-disks-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| MDISK-STD-001 | Inherited | [`MDISK_STD_001_deny_disk_export`](../../../infra/terraform/modules/data/managed-disks/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| MDISK-STD-002 | Not applicable | This is a new data disk with platform keys, one writer and no export. |
| MDISK-STD-003 | Inherited | [Operator check 003](../../runbooks/managed-disks-operations.md) applies. Review effective permissions and a failed transfer attempt by a routine machine operator. |
| MDISK-STD-004 | Inherited | [Operator check 004](../../runbooks/managed-disks-operations.md) applies. Inspect disk encryption, host cache coverage and key ownership against GR-002. |
| MDISK-STD-005 | Not applicable | This is a new data disk with platform keys, one writer and no export. |
| MDISK-STD-006 | Inherited | [`MDISK_STD_006_zone_redundant_media`](../../../infra/terraform/modules/data/managed-disks/tests/baseline.tftest.hcl). Confirm the live result in check 006. |
| MDISK-STD-007 | Not applicable | This is a new data disk with platform keys, one writer and no export. |
| MDISK-STD-008 | Inherited | [Operator check 008](../../runbooks/managed-disks-operations.md) applies. Inspect the attachment deletion setting and the planned deletion scope. |
| MDISK-STD-009 | Inherited | [Operator check 009](../../runbooks/managed-disks-operations.md) applies. Check a restore from a consistent recovery point including keys, attachment order and application integrity. |
| MDISK-STD-010 | Inherited | [Operator check 010](../../runbooks/managed-disks-operations.md) applies. Check a test alert distinguishes the virtual machine limit from a disk limit. |
| MDISK-STD-011 | Inherited | [Operator check 011](../../runbooks/managed-disks-operations.md) applies. Verify a test grant reaches the security responder with the caller and resource. |
| MDISK-STD-012 | Not applicable | This is a new data disk with platform keys, one writer and no export. |
| MDISK-STD-013 | Not applicable | This is a new data disk with platform keys, one writer and no export. |
| MDISK-STD-014 | Not applicable | This is a new data disk with platform keys, one writer and no export. |
| MDISK-STD-015 | Inherited | [Operator check 015](../../runbooks/managed-disks-operations.md) applies. Compare the host limits and peak demand with the proposed disk cost. |
| MDISK-STD-016 | Inherited | [Operator check 016](../../runbooks/managed-disks-operations.md) applies. Check every detached disk has an owner, retention reason and review date. |
| MDISK-STD-017 | Inherited | [`MDISK_STD_017_require_cost_tags`](../../../infra/terraform/modules/data/managed-disks/tests/baseline.tftest.hcl). Confirm the live result in check 017. |

## Run it

For elevated latency compare host limits, disk queue and throughput with application timings. Check attachment identity before attempting a mount.
Use the [recovery procedure](../../runbooks/managed-disks-operations.md). Fence the original writer. Restore an isolated disk and validate the file system and application checkpoint before attaching a replacement.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/disks-managed.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
