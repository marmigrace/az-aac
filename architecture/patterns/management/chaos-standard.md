---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Fence a resilience exercise to one disposable group

Guidance version 0.1, 13 December 2026. Proposed owner is the management service owner. Azure tests have not run for this profile.

**A fault may outlive a cancelled exercise. Agree a recovery route outside the affected service before any separately approved run.**

## Use this pattern?

Define a workspace for one disposable resource group. Keep capabilities, scenario authoring and execution outside the provisioning change.
[The Workspaces model is replacing the legacy Experiments model](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/management/azure-chaos-studio-platform.md) to check fit.
You have health signals, a recovery owner and authority to test, for uses such as game days or disaster recovery testing.

| Outside this profile | Decision |
| --- | --- |
| You need resilience design or load test design. Use a manual exercise where there is no supported action, region or acceptable permission. | Revisit the service choice with the workload owner before committing capacity. |

Estimate target resources, recovery capacity and telemetry against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/management/chaos-studio/README.md) through its [example](../../../infra/terraform/examples/chaos-studio/README.md). Workspace definition only.
The [input contract](../../../infra/terraform/examples/chaos-studio/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags`, `isolated_group_confirmed` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | List every dependency, the abort owner and the recovery target. Reject a group with shared or production resources. | Management service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

A fault may outlive a cancelled exercise. Agree a recovery route outside the affected service before any separately approved run.
[Reports should be paired with application monitoring](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Fence a resilience exercise to one disposable group. The service owner checks the scope and operations checks the outcome.](../../diagrams/management-chaos-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/management-chaos-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

List every dependency, the abort owner and the recovery target. Reject a group with shared or production resources.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/chaos-studio` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/management/chaos-studio` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Keep the provider setting that retains nested resources. Use a dedicated empty group. No fault is authorised. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Read back the retained workspace separately from the deployment record, including after authorised cleanup.
6. Validate the scope against the target inventory. Rehearse the stop and recovery procedure as a tabletop exercise without starting a fault.

## Requirement inheritance

Apply the [resource standard](../../standards/chaos-studio.md) at the stated level. The [operating procedure](../../runbooks/chaos-studio-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| CHAOS-STD-001 | Inherited | [Operator check 001](../../runbooks/chaos-studio-operations.md) applies. Inspect target inventory, allowed endpoints and tested connectivity. |
| CHAOS-STD-002 | Inherited | [Operator check 002](../../runbooks/chaos-studio-operations.md) applies. Inspect target-level role assignments and deny tests outside scope. |
| CHAOS-STD-003 | Inherited | [Operator check 003](../../runbooks/chaos-studio-operations.md) applies. Inspect role assignments and approval evidence for a production run. |
| CHAOS-STD-004 | Inherited | [Operator check 004](../../runbooks/chaos-studio-operations.md) applies. Inspect data classification, storage protection and authorised report access. |
| CHAOS-STD-005 | Inherited | [Operator check 005](../../runbooks/chaos-studio-operations.md) applies. Inspect tested stop criteria, blast radius and stop procedure. |
| CHAOS-STD-006 | Inherited | [Operator check 006](../../runbooks/chaos-studio-operations.md) applies. Inspect independent recovery runbook and measured recovery results. |
| CHAOS-STD-007 | Inherited | [Operator check 007](../../runbooks/chaos-studio-operations.md) applies. Inspect timestamps, target fault status and application measurements. |
| CHAOS-STD-008 | Inherited | [Operator check 008](../../runbooks/chaos-studio-operations.md) applies. Inspect audit records, alert routing and review evidence. |
| CHAOS-STD-009 | Inherited | [`CHAOS_STD_009_workspace_only`](../../../infra/terraform/modules/management/chaos-studio/tests/baseline.tftest.hcl). Confirm the live result in check 009. |
| CHAOS-STD-010 | Inherited | [Operator check 010](../../runbooks/chaos-studio-operations.md) applies. Inspect fault parameters, scope, stop criteria and signed approval. |
| CHAOS-STD-011 | Inherited | [Operator check 011](../../runbooks/chaos-studio-operations.md) applies. Inspect predicted impact and actual post-run cost review. |

## Run it

If the expected boundary or health signal is missing, stop preparation. In a separately approved exercise invoke the agreed stop procedure and alert the service owner.
Use the [recovery procedure](../../runbooks/chaos-studio-operations.md). Reconcile every affected target with baseline health. Run a client transaction and confirm recovery before removing the exercise boundary.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit. Workspace definition only.

## Sources

The [evidence record](../../../sources/claims/chaos-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
