---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Stage restartable jobs on a scratch file system

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Deleting the scratch system loses unexported output. Compare the full result manifest including metadata before decommissioning.**

## Use this pattern?

Use a single-zone Managed Lustre file system with root squash and a dedicated subnet. Require a separately managed import and export process.
[A content export can miss file permission changes](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/export-data).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-storage.md) and the [reference architecture](../../reference-architectures/data/azure-managed-lustre-platform.md) to check fit.
A job needs Lustre semantics or throughput that a managed file share cannot give, using supported Linux clients over IPv4.

| Outside this profile | Decision |
| --- | --- |
| Shared files do not need parallel throughput, or you need durable or authoritative storage. | Revisit the service choice with the workload owner before committing capacity. |

Estimate provisioned storage, performance tier and time spent idle against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/managed-lustre/README.md) through its [example](../../../infra/terraform/examples/managed-lustre/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/managed-lustre/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `subnet_id`, `zone`, `maintenance_start_utc`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm client compatibility, subnet capacity, transport protection and the external checkpoint location. Do not assume a Blob link exists. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Deleting the scratch system loses unexported output. Compare the full result manifest including metadata before decommissioning.
[Enabling network encryption alone does not exclude cleartext connections](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/vnet-encryption).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Stage restartable jobs on a scratch file system. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-lustre-managed-logical.drawio.svg)

[Editable logical view](../../diagrams/data-lustre-managed-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm client compatibility, subnet capacity, transport protection and the external checkpoint location. Do not assume a Blob link exists.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/managed-lustre` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/managed-lustre` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check the dedicated subnet, zone, maintenance window and cost cap. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Confirm client access and an external copy destination.
6. Mount from one test node, verify the intended permissions and compare an exported result and its metadata with the local copy.

## Requirement inheritance

Apply the [resource standard](../../standards/managed-lustre.md) at the stated level. The [operating procedure](../../runbooks/managed-lustre-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| AMLFS-STD-001 | Inherited | [Operator check 001](../../runbooks/managed-lustre-operations.md) applies. Rebuild a test job from external inputs and compare the restored outputs with the recorded checksums. |
| AMLFS-STD-002 | Not applicable | A separate copy process handles staging. No integrated Blob export is configured. |
| AMLFS-STD-003 | Inherited | [Operator check 003](../../runbooks/managed-lustre-operations.md) applies. Check address headroom, permitted clients and required service traffic. |
| AMLFS-STD-004 | Inherited | [`AMLFS_STD_004_squash_every_root`](../../../infra/terraform/modules/data/managed-lustre/tests/baseline.tftest.hcl). Confirm the live result in check 004. |
| AMLFS-STD-005 | Not applicable | A separate copy process handles staging. No integrated Blob export is configured. |
| AMLFS-STD-006 | Inherited | [Operator check 006](../../runbooks/managed-lustre-operations.md) applies. Confirm each client size supports encryption. |
| AMLFS-STD-007 | Inherited | [Operator check 007](../../runbooks/managed-lustre-operations.md) applies. Check the creation plan. |
| AMLFS-STD-008 | Inherited | [Operator check 008](../../runbooks/managed-lustre-operations.md) applies under the condition in the standard. Interrupt a representative job and measure time to finish from the latest checkpoint against the agreed deadline. |
| AMLFS-STD-009 | Inherited | [Operator check 009](../../runbooks/managed-lustre-operations.md) applies. Compare byte and file count thresholds with peak job growth and confirm the response team receives both alerts. |
| AMLFS-STD-010 | Inherited | [Operator check 010](../../runbooks/managed-lustre-operations.md) applies. Verify an authorised test change produces an event with the actor, affected file system and time. |
| AMLFS-STD-011 | Inherited | [Operator check 011](../../runbooks/managed-lustre-operations.md) applies. Check the chosen container and access tests or a tested alternative for preserving required results. |
| AMLFS-STD-012 | Inherited | [Operator check 012](../../runbooks/managed-lustre-operations.md) applies. Match the image to the support matrix and attach a successful mount, read and write test. |
| AMLFS-STD-013 | Inherited | [Operator check 013](../../runbooks/managed-lustre-operations.md) applies. Compare current bottlenecks, measured throughput and the revised cost with [adopter input, job targets]. |
| AMLFS-STD-014 | Inherited | [Operator check 014](../../runbooks/managed-lustre-operations.md) applies. Record the next scheduled use or a retirement decision with a verified external copy. |
| AMLFS-STD-015 | Inherited | [`AMLFS_STD_015_require_cost_tags`](../../../infra/terraform/modules/data/managed-lustre/tests/baseline.tftest.hcl). Confirm the live result in check 015. |

## Run it

On a stalled job check mounts, capacity, metadata load and the last durable checkpoint. Pause cleanup while any result remains unverified.
Use the [recovery procedure](../../runbooks/managed-lustre-operations.md). Recreate scratch space, restage immutable inputs and restart from the last exported checkpoint. Reconcile hashes and ownership before releasing compute.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/lustre-managed.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
