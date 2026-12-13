---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare a private Batch account for disposable pools

Guidance version 0.1, 13 December 2026. Proposed owner is the compute service owner. Azure tests have not run for this profile.

**Removing a pool can lose node-local results. Write completed output to independent storage before removing a task node.**

## Use this pattern?

Create an account in Batch service allocation mode with Microsoft Entra authentication and public access disabled. Leave pools and job data outside the account change.
[Entra ID is recommended for Batch account authentication](https://learn.microsoft.com/en-us/azure/batch/security-best-practices).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md) and the [reference architecture](../../reference-architectures/compute/azure-batch-platform.md) to check fit.
Batch or high-performance computing work passes architecture review, and job, data, image, licence and network needs fit the service.

| Outside this profile | Decision |
| --- | --- |
| No architecture review has assessed it as an exception, or job, data, image, licence or network needs do not fit. | Revisit the service choice with the workload owner before committing capacity. |

Estimate worker hours, idle nodes and duplicate task attempts against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/compute/batch/README.md) through its [example](../../../infra/terraform/examples/batch/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/batch/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Require the Batch exception review. Confirm private access for the account and node management paths. Agree quotas, image provenance, task timeout and durable output location. | Compute service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Removing a pool can lose node-local results. Write completed output to independent storage before removing a task node.
[Node removal loses local changes](https://learn.microsoft.com/en-us/azure/batch/nodes-and-pools).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Prepare a private Batch account for disposable pools. The service owner checks the scope and operations checks the outcome.](../../diagrams/compute-batch-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/compute-batch-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Require the Batch exception review. Confirm private access for the account and node management paths. Agree quotas, image provenance, task timeout and durable output location.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/batch` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/compute/batch` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Review account quota and the budget for a separately managed test pool. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Supply private access and DNS for both endpoints, grants, an isolated pool and sample job.
6. Submit a bounded test job after both endpoints are ready. Compare its output hash and verify a disallowed submitter is refused.

## Requirement inheritance

Apply the [resource standard](../../standards/batch.md) at the stated level. The [operating procedure](../../runbooks/batch-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| BT-STD-001 | Inherited | [`BT_STD_001_no_public_access`](../../../infra/terraform/modules/compute/batch/tests/requirements.tftest.hcl). Confirm the live result in check 001. |
| BT-STD-002 | Inherited | [Operator check 002](../../runbooks/batch-operations.md) applies. Inspect pool communication mode and successful node registration. |
| BT-STD-003 | Inherited | [Operator check 003](../../runbooks/batch-operations.md) applies. Inspect pool network configuration and test required private connectivity. |
| BT-STD-004 | Inherited | [`BT_STD_004_entra_only`](../../../infra/terraform/modules/compute/batch/tests/requirements.tftest.hcl). Confirm the live result in check 004. |
| BT-STD-005 | Inherited | [Operator check 005](../../runbooks/batch-operations.md) applies. Inspect pool identity, scoped roles and evidence of credential-free access. |
| BT-STD-006 | Inherited | [Operator check 006](../../runbooks/batch-operations.md) applies. Inspect encryption capabilities for the selected pool and storage configuration. |
| BT-STD-007 | Inherited | [Operator check 007](../../runbooks/batch-operations.md) applies. Review quota headroom, node availability and retry or checkpoint tests. |
| BT-STD-008 | Inherited | [Operator check 008](../../runbooks/batch-operations.md) applies. Run a task, remove a test node and verify durable results remain available. |
| BT-STD-009 | Inherited | [Operator check 009](../../runbooks/batch-operations.md) applies. Inspect recent task failures, pool health and alert delivery. |
| BT-STD-010 | Inherited | [Operator check 010](../../runbooks/batch-operations.md) applies. Confirm eligibility by allocation mode and inspect security coverage or approved alternative. |
| BT-STD-011 | Inherited | [Operator check 011](../../runbooks/batch-operations.md) applies. Compare pool inventory against current Batch and OS lifecycle guidance. |
| BT-STD-012 | Inherited | [Operator check 012](../../runbooks/batch-operations.md) applies. Inspect a representative task run, validated results and rollback procedure. |
| BT-STD-013 | Inherited | [Operator check 013](../../runbooks/batch-operations.md) applies. Inspect pool scaling, job cost allocation, utilisation and completion metrics. |

## Run it

If tasks stay queued, compare pool allocation, job priority, node registration and quota. Check the task journal before resubmitting failed work.
Use the [recovery procedure](../../runbooks/batch-operations.md). Retain successful outputs, recreate the pool from the reviewed image and rerun only incomplete task identifiers. Reconcile the result manifest.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/batch-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
