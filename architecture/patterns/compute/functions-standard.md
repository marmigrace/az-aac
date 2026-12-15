---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Run a private event handler on Flex Consumption

Guidance version 0.1, 13 December 2026. Proposed owner is the compute service owner. Azure tests have not run for this profile.

**Moving triggers without checkpoints can skip or duplicate work. Preserve the last processed sequence and disable overlapping consumers.**

## Use this pattern?

Use a Python Flex Consumption app with delegated outbound integration and a user-assigned identity for storage. Supply code and trigger binding separately.
[Flex Consumption does not provide deployment slots](https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md) and the [reference architecture](../../reference-architectures/compute/azure-functions-platform.md) to check fit.
The work is event-driven or a short-lived process, and trigger behaviour, duration and dependencies suit the chosen plan.

| Outside this profile | Decision |
| --- | --- |
| Trigger behaviour, execution duration, dependencies or operating constraints do not suit any available hosting plan. | Revisit the service choice with the workload owner before committing capacity. |

Estimate execution memory, active instances, retries and storage calls against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/compute/functions/README.md) through its [example](../../../infra/terraform/examples/functions/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/functions/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `plan_name`, `subnet_id`, `identity_id`, `storage_account_name`, `container_name`, `maximum_instances`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm private endpoint and storage resolution from the runtime and deployment path. Set concurrency from downstream capacity and verify idempotency keys. | Compute service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Moving triggers without checkpoints can skip or duplicate work. Preserve the last processed sequence and disable overlapping consumers.
[The hosting guide recommends Flex Consumption for new serverless apps](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Run a private event handler on Flex Consumption. The service owner checks the scope and operations checks the outcome.](../../diagrams/compute-functions-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/compute-functions-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm private endpoint and storage resolution from the runtime and deployment path. Set concurrency from downstream capacity and verify idempotency keys.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/functions` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/compute/functions` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Verify the dedicated storage account and container, host and package permissions, plus subnet delegation to `Microsoft.App/environments`. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Supply the app and storage private paths, DNS, reviewed package and bindings separately.
6. Submit a synthetic event twice. Verify one business change, a durable checkpoint and refusal of a write outside the permitted store.

## Requirement inheritance

Apply the [resource standard](../../standards/functions.md) at the stated level. The [operating procedure](../../runbooks/functions-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| FUNC-STD-001 | Inherited | [Operator check 001](../../runbooks/functions-operations.md) applies under the condition in the standard. Reconcile published and committed events across a test cutover, including any backlog. |
| FUNC-STD-002 | Inherited | [Operator check 002](../../runbooks/functions-operations.md) applies under the condition in the standard. Verify private name resolution and confirm public access is disabled on the app. |
| FUNC-STD-003 | Not applicable | This profile uses Flex Consumption with a separately supplied private endpoint. |
| FUNC-STD-004 | Inherited | [Operator check 004](../../runbooks/functions-operations.md) applies. Show a cold start reads host storage and processes a test input over approved paths. |
| FUNC-STD-005 | Inherited | [Operator check 005](../../runbooks/functions-operations.md) applies under the condition in the standard. Confirm the app accesses only the assigned source or destination without a stored key. |
| FUNC-STD-006 | Inherited | [Operator check 006](../../runbooks/functions-operations.md) applies under the condition in the standard. Reject missing, expired and wrong-audience credentials while accepting the authorised caller. |
| FUNC-STD-007 | Inherited | [`FUNC_STD_007_tls`](../../../infra/terraform/modules/compute/functions/tests/requirements.tftest.hcl). Confirm the live result in check 007. |
| FUNC-STD-008 | Inherited | [Operator check 008](../../runbooks/functions-operations.md) applies under the condition in the standard. Induce an outage and confirm the retry count or duration stays within [adopter input, retry budget]. |
| FUNC-STD-009 | Inherited | [Operator check 009](../../runbooks/functions-operations.md) applies under the condition in the standard. Verify the second execution recognises the completed operation and creates no duplicate outcome. |
| FUNC-STD-010 | Inherited | [Operator check 010](../../runbooks/functions-operations.md) applies. At [adopter input, peak event rate], compare concurrency and backlog age with the destination limits. |
| FUNC-STD-011 | Inherited | [Operator check 011](../../runbooks/functions-operations.md) applies under the condition in the standard. Recover a failed test input from its error channel and reconcile the final business outcome. |
| FUNC-STD-012 | Inherited | [Operator check 012](../../runbooks/functions-operations.md) applies. Stop a test listener and verify an alert reaches the owner within [adopter input, processing delay limit]. |
| FUNC-STD-013 | Not applicable | Flex Consumption is outside the dedicated hosting plan condition. |
| FUNC-STD-014 | Inherited | [Operator check 014](../../runbooks/functions-operations.md) applies. Trace a test destination change to the responsible identity and a security notification. |
| FUNC-STD-015 | Inherited | [Operator check 015](../../runbooks/functions-operations.md) applies. Compare the deployed host, worker and extensions with their current support matrices. |
| FUNC-STD-016 | Inherited | [`FUNC_STD_016_flex_plan`](../../../infra/terraform/modules/compute/functions/tests/requirements.tftest.hcl). Confirm the live result in check 016. |
| FUNC-STD-017 | Inherited | [Operator check 017](../../runbooks/functions-operations.md) applies under the condition in the standard. Restore the last known package and configuration in a rehearsal and verify trigger processing resumes. |
| FUNC-STD-018 | Inherited | [`FUNC_STD_018_cost_tags`](../../../infra/terraform/modules/compute/functions/tests/requirements.tftest.hcl). Confirm the live result in check 018. |
| FUNC-STD-019 | Inherited | [Operator check 019](../../runbooks/functions-operations.md) applies. Compare billed usage with completions, failures and retries for the same period. |

## Run it

For rising event age compare trigger failures, storage access, retry counts and downstream throttling. Pause delivery before replaying events.
Use the [recovery procedure](../../runbooks/functions-operations.md). Restore the previous deployment package and trigger configuration. Resume from the verified checkpoint and reconcile duplicate keys before increasing concurrency.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/functions-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
