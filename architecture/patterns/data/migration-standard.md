---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare a private migration window for MySQL

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**After new writes reach the target, switching back can lose transactions. Permit only one writer and record the cutover boundary.**

## Use this pattern?

Prepare a subnet-connected Premium migration service for a separately approved MySQL migration. Keep credentials, migration jobs and cutover outside the Terraform state.
[The supported pair depends on the migration mode](https://learn.microsoft.com/en-us/azure/dms/resource-scenario-status).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-databases.md) and the [reference architecture](../../reference-architectures/data/azure-database-migration-service-platform.md) to check fit.
A planned migration has a source, target and mode listed in the supported scenarios.

| Outside this profile | Decision |
| --- | --- |
| You need compatibility remediation, application changes, login and job migration, target platform design or ongoing replication. | Revisit the service choice with the workload owner before committing capacity. |

Estimate service hours, temporary storage and overlapping database capacity against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/database-migration-service/README.md) through its [example](../../../infra/terraform/examples/database-migration-service/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/database-migration-service/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `subnet_id`, `rehearsal_ref`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Verify exact source and target version support, network paths, transfer method, maintenance window and a tested return point. Stop if the service does not support the pair. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

After new writes reach the target, switching back can lose transactions. Permit only one writer and record the cutover boundary.
[An offline move needs downtime from the outset](https://learn.microsoft.com/en-us/azure/dms/resource-scenario-status).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Prepare a private migration window for MySQL. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-migration-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-migration-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Verify exact source and target version support, network paths, transfer method, maintenance window and a tested return point. Stop if the service does not support the pair.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/database-migration-service` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/database-migration-service` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check current support for the exact MySQL migration path and validate the rehearsal reference. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Arrange the migration task and credentials separately. Keep the original writer available.
6. Rehearse a small transfer and compare row counts, hashes and application totals. Record elapsed time and confirm the original source remains recoverable.

## Requirement inheritance

Apply the [resource standard](../../standards/database-migration-service.md) at the stated level. The [operating procedure](../../runbooks/database-migration-service-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| DMS-STD-001 | Inherited | [Operator check 001](../../runbooks/database-migration-service-operations.md) applies. Compare traffic tests with the approved path list for the chosen migration mode. |
| DMS-STD-002 | Not applicable | The proposed source and target use MySQL. |
| DMS-STD-003 | Inherited | [Operator check 003](../../runbooks/database-migration-service-operations.md) applies. Compare source, staging and target grants with the documented prerequisites and expiry. |
| DMS-STD-004 | Inherited | [Operator check 004](../../runbooks/database-migration-service-operations.md) applies under the condition in the standard. Inspect protected references and redacted logs. |
| DMS-STD-005 | Inherited | [Operator check 005](../../runbooks/database-migration-service-operations.md) applies. Review negotiated protocols from source through staging to target against GR-002. |
| DMS-STD-006 | Inherited | [Operator check 006](../../runbooks/database-migration-service-operations.md) applies under the condition in the standard. Check the storage encryption record and the restore operator’s access to required keys. |
| DMS-STD-007 | Inherited | [Operator check 007](../../runbooks/database-migration-service-operations.md) applies. Check an interruption drill establishes a safe resume or restart point for the chosen mode. |
| DMS-STD-008 | Inherited | [Operator check 008](../../runbooks/database-migration-service-operations.md) applies. Check the rollback decision names the owner, stop criteria and treatment of writes after cutover. |
| DMS-STD-009 | Inherited | [Operator check 009](../../runbooks/database-migration-service-operations.md) applies. Check schema, keys, totals and representative values. |
| DMS-STD-010 | Inherited | [Operator check 010](../../runbooks/database-migration-service-operations.md) applies. Check the transfer progress record and a tested escalation at the agreed no-progress threshold. |
| DMS-STD-011 | Inherited | [Operator check 011](../../runbooks/database-migration-service-operations.md) applies under the condition in the standard. Verify a test read outside the transfer window reaches the security responder. |
| DMS-STD-012 | Inherited | [Operator check 012](../../runbooks/database-migration-service-operations.md) applies. Record the current scenario entry, tool and support status against the exact deployment. |
| DMS-STD-013 | Inherited | [Operator check 013](../../runbooks/database-migration-service-operations.md) applies. Check removal records and a failed access test after handover. |
| DMS-STD-014 | Inherited | [Operator check 014](../../runbooks/database-migration-service-operations.md) applies. Match staging inventory with deletion records and any authorised retention holds. |
| DMS-STD-015 | Inherited | [Operator check 015](../../runbooks/database-migration-service-operations.md) applies. Check the recorded write freeze before an offline copy or before final online synchronisation. |
| DMS-STD-016 | Not applicable | The proposed source and target use MySQL. |
| DMS-STD-017 | Inherited | [Operator check 017](../../runbooks/database-migration-service-operations.md) applies. Compare measured throughput, outage duration and overlapping resource charges with the approved plan. |
| DMS-STD-018 | Inherited | [`DMS_STD_018_require_cost_tags`](../../../infra/terraform/modules/data/database-migration-service/tests/baseline.tftest.hcl). Confirm the live result in check 018. |

## Run it

On stalled progress inspect task state, source load, network path and target capacity. Freeze cutover until the last consistent checkpoint is known.
Use the [recovery procedure](../../runbooks/database-migration-service-operations.md). Keep the source authoritative before cutover. After target writes, reconcile the delta under database owner supervision before permitting a return.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/migration-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
