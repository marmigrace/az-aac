---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Move SQL monitoring away from an existing watcher

Guidance version 0.1, 13 December 2026. Proposed owner is the management service owner. Azure tests have not run for this profile.

**Removing the old collector before validating its replacement creates a monitoring gap. Preserve historic data and access records.**

## Use this pattern?

Use a migration-only inventory for an existing watcher. Match every database, dashboard, alert and retained dataset to a replacement owner.
[Retirement date is April 30 2027](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/management/database-watcher-platform.md) to check fit.
A watcher already exists and you need to run it until cutover, migrate its users and offboard it.

| Outside this profile | Decision |
| --- | --- |
| No watcher exists, as one cannot be created. Choose another monitoring option. | Revisit the service choice with the workload owner before committing capacity. |

Estimate overlapping collection, retained stores and old alerts against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Export the inventory and compare the planned overlap with the retirement window. Do not create or extend a watcher. | Management service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Removing the old collector before validating its replacement creates a monitoring gap. Preserve historic data and access records.
[Existing alert rules are not removed automatically](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Move SQL monitoring away from an existing watcher. The service owner checks the scope and operations checks the outcome.](../../diagrams/management-databasewatcher-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/management-databasewatcher-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Export the inventory and compare the planned overlap with the retirement window. Do not create or extend a watcher.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Export the inventory and compare the planned overlap with the retirement window. Do not create or extend a watcher.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use a migration-only inventory for an existing watcher. Match every database, dashboard, alert and retained dataset to a replacement owner.
4. Compare the same database and time range in both systems. Deliver a synthetic alert to the on-call recipient and verify acknowledgement.

## Requirement inheritance

Apply the [resource standard](../../standards/database-watcher.md) at the stated level. The [operating procedure](../../runbooks/database-watcher-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| DW-STD-001 | Inherited | [Operator check 001](../../runbooks/database-watcher-operations.md) applies. Inspect existing paths, store network controls and removal records without changing frozen watchers. |
| DW-STD-002 | Inherited | [Operator check 002](../../runbooks/database-watcher-operations.md) applies. Inspect reader roles and deny tests for the retained data store. |
| DW-STD-003 | Inherited | [Operator check 003](../../runbooks/database-watcher-operations.md) applies. Inspect store encryption, transport and archive access controls. |
| DW-STD-004 | Inherited | [Operator check 004](../../runbooks/database-watcher-operations.md) applies. Compare representative health signals and alert coverage across both solutions. |
| DW-STD-005 | Inherited | [Operator check 005](../../runbooks/database-watcher-operations.md) applies. Inspect retention agreement, exported history and representative retrieval tests. |
| DW-STD-006 | Inherited | [Operator check 006](../../runbooks/database-watcher-operations.md) applies. Inspect alert mappings and test replacement notifications before removal. |
| DW-STD-007 | Inherited | [Operator check 007](../../runbooks/database-watcher-operations.md) applies. Inspect revocation and residual access tests after cutover. |
| DW-STD-008 | Inherited | [Operator check 008](../../runbooks/database-watcher-operations.md) applies. Inspect the resource inventory and verify that no new dependency is approved. |
| DW-STD-009 | Inherited | [Operator check 009](../../runbooks/database-watcher-operations.md) applies. Inspect dated migration plan, owner and replacement acceptance evidence. |
| DW-STD-010 | Inherited | [Operator check 010](../../runbooks/database-watcher-operations.md) applies. Inspect dependency inventory, approved cutover and deletion record. |
| DW-STD-011 | Inherited | [Operator check 011](../../runbooks/database-watcher-operations.md) applies. Inspect post-cutover inventory and billing review. |

## Run it

For a missing series compare target identifiers, collection interval, permissions and query filters. Hold decommissioning while any alert has no replacement.
Use the [recovery procedure](../../runbooks/database-watcher-operations.md). Keep the working collection path where available. Recover dashboards from the export and reconcile residual alert rules before retiring old access.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/databasewatcher-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
