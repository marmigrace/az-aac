---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Register an existing SQL Server VM for managed oversight

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**A licence change affects billing. Registration is no substitute for a recoverable database or an independent copy of the transaction log.**

## Use this pattern?

Register one existing Windows SQL Server VM using a reviewed pay-as-you-go licence choice. Keep guest installation and database protection under database operations.
[Network security groups can control traffic for SQL Server virtual machines](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/security-considerations-best-practices).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-databases.md) and the [reference architecture](../../reference-architectures/data/database-engines-on-azure-vms-platform.md) to check fit.
A vendor certifies SQL Server but not Managed Instance, or needs Oracle only or existing PL/SQL without a funded rebuild.

| Outside this profile | Decision |
| --- | --- |
| A managed SQL option passes compatibility checks, or Oracle RAC is needed, which is not certified or supported on Azure VMs for Enterprise Edition. | Revisit the service choice with the workload owner before committing capacity. |

Estimate VM compute, database licensing, disks and backup storage against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/database-engines-on-vms/README.md) through its [example](../../../infra/terraform/examples/database-engines-on-vms/README.md). The steps below describe the original example.

For the optional `host` input, follow the example README and review the resulting plan separately. Register an existing Windows SQL Server VM or build a private Linux host for SQL Server or Oracle. Use an approved image and SSH public key. The database owner installs the engine, confirms licensing and tests backup and restore.
The [input contract](../../../infra/terraform/examples/database-engines-on-vms/variables.tf) defines types and constraints.
Supply `tags`, `virtual_machine_id`, `licence_review_ref`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm edition, entitlement, agent compatibility and the owner of database backups. Exclude Oracle hosts from this registration. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

A licence change affects billing. Registration is no substitute for a recoverable database or an independent copy of the transaction log.
[SQL Server on Windows needs database backups against application errors](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/backup-restore).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Register an existing SQL Server VM for managed oversight. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-databasevm-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-databasevm-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm edition, entitlement, agent compatibility and the owner of database backups. Exclude Oracle hosts from this registration.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/database-engines-on-vms` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/database-engines-on-vms` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Review the PAYG licence decision and check that the SQL VM has no existing registration. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Arrange independent backup and restore access with the database owner.
6. Compare the registered VM ID and licence with the approved host. Restore a synthetic database separately and check a committed transaction.

## Requirement inheritance

Apply the [resource standard](../../standards/database-engines-on-vms.md) at the stated level. The [operating procedure](../../runbooks/database-engines-on-vms-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| DBVM-STD-001 | Inherited | [Operator check 001](../../runbooks/database-engines-on-vms-operations.md) applies. Check host and subnet rules. |
| DBVM-STD-002 | Inherited | [Operator check 002](../../runbooks/database-engines-on-vms-operations.md) applies. Check that client networks cannot use administrative ports or connect to replica management endpoints. |
| DBVM-STD-003 | Inherited | [Operator check 003](../../runbooks/database-engines-on-vms-operations.md) applies. Check effective engine privileges and a denied administrative operation from the application. |
| DBVM-STD-004 | Inherited | [Operator check 004](../../runbooks/database-engines-on-vms-operations.md) applies. Inspect the negotiated protocol on each client and replication path. |
| DBVM-STD-005 | Inherited | [Operator check 005](../../runbooks/database-engines-on-vms-operations.md) applies. Check an isolated restore using the protected key material held outside the source machine. |
| DBVM-STD-006 | Inherited | [Operator check 006](../../runbooks/database-engines-on-vms-operations.md) applies under the condition in the standard. Check replica placement, listener reconnection and committed data after the simulated outage. |
| DBVM-STD-007 | Not applicable | The registration covers SQL Server on Windows only. |
| DBVM-STD-008 | Inherited | [Operator check 008](../../runbooks/database-engines-on-vms-operations.md) applies. Inspect a timed host loss exercise and a successful application transaction. |
| DBVM-STD-009 | Inherited | [Operator check 009](../../runbooks/database-engines-on-vms-operations.md) applies under the condition in the standard. Check the backup chain for the selected recovery model and a successful restore to the agreed recovery point. |
| DBVM-STD-010 | Not applicable | The registration covers SQL Server on Windows only. |
| DBVM-STD-011 | Not applicable | The registration covers SQL Server on Windows only. |
| DBVM-STD-012 | Inherited | [Operator check 012](../../runbooks/database-engines-on-vms-operations.md) applies. Confirm a missed backup or log gap reaches the database operator before the recovery window expires. |
| DBVM-STD-013 | Inherited | [Operator check 013](../../runbooks/database-engines-on-vms-operations.md) applies. Find a controlled permission change in the protected audit destination with actor, object and time. |
| DBVM-STD-014 | Inherited | [Operator check 014](../../runbooks/database-engines-on-vms-operations.md) applies under the condition in the standard. Check effective plan coverage on the resource. |
| DBVM-STD-015 | Inherited | [Operator check 015](../../runbooks/database-engines-on-vms-operations.md) applies under the condition in the standard. Check effective plan coverage on the resource. |
| DBVM-STD-016 | Inherited | [Operator check 016](../../runbooks/database-engines-on-vms-operations.md) applies. Match the installed versions and edition to the current support records for the application and database. |
| DBVM-STD-017 | Inherited | [Operator check 017](../../runbooks/database-engines-on-vms-operations.md) applies. Check a representative upgrade record with rollback criteria and application tests. |
| DBVM-STD-018 | Inherited | [Operator check 018](../../runbooks/database-engines-on-vms-operations.md) applies. Check the licence owner's calculation for each active and standby host against the proposed size. |
| DBVM-STD-019 | Inherited | [Operator check 019](../../runbooks/database-engines-on-vms-operations.md) applies. Compare measured data and log latency with both machine and disk limits and the proposed cost. |
| DBVM-STD-020 | Inherited | [`DBVM_STD_020_require_cost_tags`](../../../infra/terraform/modules/data/database-engines-on-vms/tests/baseline.tftest.hcl). Confirm the live result in check 020. |

## Run it

When registration is unhealthy, compare extension status and guest logs with an independent database query. Keep application incidents separate from agent incidents.
Use the [recovery procedure](../../runbooks/database-engines-on-vms-operations.md). Recover the agent configuration through the SQL platform owner. For database loss, restore an isolated copy and reconcile logs before switching clients.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit. SQL VM registration only.

## Sources

The [evidence record](../../../sources/claims/databasevm-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
