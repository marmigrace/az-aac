---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Keep private operational jobs on a hybrid worker

Guidance version 0.1, 13 December 2026. Proposed owner is the management service owner. Azure tests have not run for this profile.

**Retrying a partially completed job can repeat a business action. Save the job identifier and last durable checkpoint.**

## Use this pattern?

Prepare an isolated Automation account for hybrid execution. The operator supplies the worker group, private endpoints and reviewed job content.
[Private Link does not support cloud jobs](https://learn.microsoft.com/en-us/azure/automation/how-to/private-link-security).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/management/azure-automation-platform.md) to check fit.
Operational processes suit runbooks, schedules or webhooks. Use a hybrid worker for private, local, long-running or elevated tasks.

| Outside this profile | Decision |
| --- | --- |
| The work is infrastructure provisioning, patching, machine configuration or business workflow orchestration, or does not fit runbook limits or supported runtimes. | Revisit the service choice with the workload owner before committing capacity. |

Estimate worker uptime, execution minutes and output retention against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/management/automation/README.md) through its [example](../../../infra/terraform/examples/automation/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/automation/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Review worker reachability, managed identity scope, signed dependencies and the schedule owner. Exclude cloud jobs from the private path. | Management service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Retrying a partially completed job can repeat a business action. Save the job identifier and last durable checkpoint.
[Disabling local auth affects webhooks, sync and State Configuration](https://learn.microsoft.com/en-us/azure/automation/disable-local-authentication).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Keep private operational jobs on a hybrid worker. The service owner checks the scope and operations checks the outcome.](../../diagrams/management-automation-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/management-automation-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Review worker reachability, managed identity scope, signed dependencies and the schedule owner. Exclude cloud jobs from the private path.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/automation` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/management/automation` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm the worker network and check the automation identity will have only the required job permissions. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Supply the private endpoint, DNS, worker registration, test job and limited grants.
6. Run a read-only probe on the intended worker. Check worker identity, denied access to an unrelated target and central job output.

## Requirement inheritance

Apply the [resource standard](../../standards/automation.md) at the stated level. The [operating procedure](../../runbooks/automation-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| AA-STD-001 | Inherited | [Operator check 001](../../runbooks/automation-operations.md) applies under the condition in the standard. Run a representative job from the selected worker and verify DNS and target connectivity. |
| AA-STD-002 | Inherited | [`AA_STD_002_private_hybrid`](../../../infra/terraform/modules/management/automation/tests/requirements.tftest.hcl). Confirm the live result in check 002. |
| AA-STD-003 | Inherited | [`AA_STD_003_entra_only`](../../../infra/terraform/modules/management/automation/tests/requirements.tftest.hcl). Confirm the live result in check 003. |
| AA-STD-004 | Inherited | [Operator check 004](../../runbooks/automation-operations.md) applies. Inspect identity and actual target roles and test denial of out-of-scope actions. |
| AA-STD-005 | Inherited | [Operator check 005](../../runbooks/automation-operations.md) applies. Review account access, execution roles and identity assignments. |
| AA-STD-006 | Inherited | [Operator check 006](../../runbooks/automation-operations.md) applies under the condition in the standard. Inspect approved storage, expiry and secret-free deployment outputs and logs. |
| AA-STD-007 | Inherited | [Operator check 007](../../runbooks/automation-operations.md) applies. Inspect a representative job and state handling for secrets. |
| AA-STD-008 | Inherited | [Operator check 008](../../runbooks/automation-operations.md) applies. Measure queue, execution time and worker failure under representative demand. |
| AA-STD-009 | Inherited | [Operator check 009](../../runbooks/automation-operations.md) applies. Rebuild in isolation, restore triggers disabled and test a representative job. |
| AA-STD-010 | Inherited | [Operator check 010](../../runbooks/automation-operations.md) applies. Run an approved failing test and verify job status, diagnostics and alerts. |
| AA-STD-011 | Inherited | [Operator check 011](../../runbooks/automation-operations.md) applies. Compare expected schedules with observed runs and exercise a missing-job alarm. |
| AA-STD-012 | Inherited | [Operator check 012](../../runbooks/automation-operations.md) applies under the condition in the standard. Inspect patching, access, protection and effective runbook privileges. |
| AA-STD-013 | Inherited | [Operator check 013](../../runbooks/automation-operations.md) applies. Inspect the installed worker platform and host support. |
| AA-STD-014 | Inherited | [Operator check 014](../../runbooks/automation-operations.md) applies. Record runtime support and test imports, execution and trigger payloads. |
| AA-STD-015 | Inherited | [Operator check 015](../../runbooks/automation-operations.md) applies. Match deployed version to a reviewed change and tested release record. |
| AA-STD-016 | Inherited | [Operator check 016](../../runbooks/automation-operations.md) applies. Exercise interruption, retry and repeated runs against isolated test resources. |
| AA-STD-017 | Inherited | [Operator check 017](../../runbooks/automation-operations.md) applies. Compare job minutes, worker utilisation and monitoring charges with the estimate. |

## Run it

When jobs queue, compare the last worker heartbeat, dispatch target, identity token errors and worker reachability. Hold overlapping schedules.
Use the [recovery procedure](../../runbooks/automation-operations.md). Restore the previous published job and worker assignment. Reconcile partial work before restarting from the saved checkpoint.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/automation-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
