---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Schedule shutdown for a disposable lab workload

Guidance version 0.1, 13 December 2026. Proposed owner is the compute service owner. Azure tests have not run for this profile.

**Shutdown can interrupt unsaved work. Deleting the VM or lab is a separate destructive action and cannot recover that work.**

## Use this pattern?

Apply a daily UTC shutdown schedule within an existing isolated lab. Keep machine provisioning and network configuration under the lab owner.
[The default subnet enables shared public IP](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-shared-ip).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md) and the [reference architecture](../../reference-architectures/compute/azure-devtest-labs-platform.md) to check fit.
Several teams need self-service development, test or training VMs within central limits, after comparing the alternatives.

| Outside this profile | Decision |
| --- | --- |
| You have production workloads or durable data, or need a managed desktop service. | Revisit the service choice with the workload owner before committing capacity. |

Estimate allocated VM hours, retained disks and schedule exceptions against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/compute/devtest-labs/README.md) through its [example](../../../infra/terraform/examples/devtest-labs/README.md). The steps below describe the original example.

For the optional `new_lab` input, follow the example README and review the resulting plan separately. Schedule shutdown in an existing lab or create a lab with its own network, size and count policies and a disposable Linux VM without a public IP. Check effective policies and private administration before admitting users.
The [input contract](../../../infra/terraform/examples/devtest-labs/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `shutdown_utc`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Check the target, effective schedule, local working hours, inherited exceptions and whether a running test needs advance notice. | Compute service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Shutdown can interrupt unsaved work. Deleting the VM or lab is a separate destructive action and cannot recover that work.
[Deleting labs or VMs is permanent](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-delete-lab-vm).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Schedule shutdown for a disposable lab workload. The service owner checks the scope and operations checks the outcome.](../../diagrams/compute-devtestlabs-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/compute-devtestlabs-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Check the target, effective schedule, local working hours, inherited exceptions and whether a running test needs advance notice.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/devtest-labs` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/compute/devtest-labs` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm the target lab contains only disposable workloads and agree the UTC shutdown time. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Verify the effective schedule before relying on it to control spend.
6. On a disposable target compare the scheduled UTC time with the observed power state and a successful restart. Check unrelated targets remain unchanged.

## Requirement inheritance

Apply the [resource standard](../../standards/devtest-labs.md) at the stated level. The [operating procedure](../../runbooks/devtest-labs-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| DTL-STD-001 | Inherited | [Operator check 001](../../runbooks/devtest-labs-operations.md) applies. Inspect lab subnet settings and attempt external access to a test VM. |
| DTL-STD-002 | Inherited | [Operator check 002](../../runbooks/devtest-labs-operations.md) applies. Inspect network segmentation and test that unapproved production paths fail. |
| DTL-STD-003 | Inherited | [Operator check 003](../../runbooks/devtest-labs-operations.md) applies. Review direct and inherited roles and test a restricted user. |
| DTL-STD-004 | Inherited | [Operator check 004](../../runbooks/devtest-labs-operations.md) applies. Inspect disk and storage encryption for sampled lab machines. |
| DTL-STD-005 | Inherited | [Operator check 005](../../runbooks/devtest-labs-operations.md) applies. Inspect backup or export records and a representative recovery test. |
| DTL-STD-006 | Inherited | [Operator check 006](../../runbooks/devtest-labs-operations.md) applies. Test activity log alert delivery to the responsible team. |
| DTL-STD-007 | Inherited | [Operator check 007](../../runbooks/devtest-labs-operations.md) applies. Inspect security agent or approved alternative coverage. |
| DTL-STD-008 | Inherited | [Operator check 008](../../runbooks/devtest-labs-operations.md) applies. Inspect allowed images, repositories and artefact approval records. |
| DTL-STD-009 | Inherited | [Operator check 009](../../runbooks/devtest-labs-operations.md) applies. Inspect approved sources, version history and representative deployment test. |
| DTL-STD-010 | Inherited | [Operator check 010](../../runbooks/devtest-labs-operations.md) applies. Inspect lab policies and an attempted out-of-policy deployment. |
| DTL-STD-011 | Inherited | [`DTL_STD_011_daily_shutdown`](../../../infra/terraform/modules/compute/devtest-labs/tests/requirements.tftest.hcl). Confirm the live result in check 011. |

## Run it

For a missed shutdown inspect schedule enablement, scope, time zone and conflicting automation. Check actual allocation state before reporting savings.
Use the [recovery procedure](../../runbooks/devtest-labs-operations.md). Restore the previous schedule and arrange an approved restart. Verify the test workspace and revise the exception expiry with its owner.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit: the default example configures the shutdown schedule only, while the optional `new_lab` input creates a lab, network, policies and disposable Linux VM. The `new_lab` path had a direct Azure apply on 2026-12-15.

## Sources

The [evidence record](../../../sources/claims/devtestlabs-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
