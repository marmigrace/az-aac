---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Inventory an existing SQL Server through Azure Arc

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Duplicate management paths can schedule conflicting maintenance. Keep the original host and database recovery controls active during onboarding.**

## Use this pattern?

Onboard one existing SQL Server through an approved Arc-enabled host. Keep patch, licence and backup authority explicit for each instance.
[Arc connected machine network requirements apply](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/prerequisites).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-databases.md) and the [reference architecture](../../reference-architectures/data/sql-server-enabled-by-azure-arc-platform.md) to check fit.
SQL Server 2014 or later stays outside Azure and needs Azure-based inventory, licensing or management.

| Outside this profile | Decision |
| --- | --- |
| SQL Server runs in containers or Azure VMs, is the Business Intelligence edition, or you need migration or high availability design. | Revisit the service choice with the workload owner before committing capacity. |

Estimate SQL licensing, optional management features and telemetry against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Reconcile host identity, connected machine mode, SQL extension, outbound destinations and the existing patch schedule. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Duplicate management paths can schedule conflicting maintenance. Keep the original host and database recovery controls active during onboarding.
[Full agent mode is required](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/prerequisites).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Inventory an existing SQL Server through Azure Arc. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-sqlserver-arc-logical.drawio.svg)

[Editable logical view](../../diagrams/data-sqlserver-arc-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Reconcile host identity, connected machine mode, SQL extension, outbound destinations and the existing patch schedule.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Reconcile host identity, connected machine mode, SQL extension, outbound destinations and the existing patch schedule.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Onboard one existing SQL Server through an approved Arc-enabled host. Keep patch, licence and backup authority explicit for each instance.
4. Match the instance name, edition and inventory timestamp to the guest. Check the approved reader can view inventory without changing server settings.

## Requirement inheritance

Apply the [resource standard](../../standards/sql-server-enabled-by-arc.md) at the stated level. The [operating procedure](../../runbooks/sql-server-enabled-by-arc-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ARCSQL-STD-001 | Inherited | [Operator check 001](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect host agent dependencies and test registration and telemetry flows. |
| ARCSQL-STD-002 | Inherited | [Operator check 002](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect extension identity, SQL privileges and supported least-privilege mode. |
| ARCSQL-STD-003 | Inherited | [Operator check 003](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect Azure role assignments and denied operator tests. |
| ARCSQL-STD-004 | Inherited | [Operator check 004](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect SQL configuration and verify encrypted client sessions. |
| ARCSQL-STD-005 | Inherited | [Operator check 005](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect key escrow and demonstrate recovery of an encrypted test backup. |
| ARCSQL-STD-006 | Inherited | [Operator check 006](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect database failover design and disconnected operation tests. |
| ARCSQL-STD-007 | Inherited | [Operator check 007](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Review SQL backup jobs and perform a point-in-time recovery test where required. |
| ARCSQL-STD-008 | Inherited | [Operator check 008](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect health signals and simulated disconnection alert delivery. |
| ARCSQL-STD-009 | Inherited | [Operator check 009](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Verify feature eligibility, security coverage and alert delivery. |
| ARCSQL-STD-010 | Inherited | [Operator check 010](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect support matrix, lifecycle and full agent mode evidence. |
| ARCSQL-STD-011 | Inherited | [Operator check 011](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect authorised scope, change record, credential revocation and rollback plan. |
| ARCSQL-STD-012 | Inherited | [Operator check 012](../../runbooks/sql-server-enabled-by-arc-operations.md) applies. Inspect declared licence type, entitlement and billing reconciliation. |

## Run it

When inventory stops, compare connected machine heartbeat, extension status and proxy connectivity. Test database availability independently.
Use the [recovery procedure](../../runbooks/sql-server-enabled-by-arc-operations.md). Restore the last working extension and network settings through the host owner. Reconcile instance and licence records without deleting the guest.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/sqlserver-arc.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
