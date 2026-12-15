---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Track one durable workflow across a backend call

Guidance version 0.1, 13 December 2026. Proposed owner is the integration service owner. Azure tests have not run for this profile.

**Resubmitting a run can repeat completed actions. Read the backend outcome before retrying any non-idempotent step.**

## Use this pattern?

Use a stateful Logic Apps Standard workflow with a built-in connector and a durable business key. Keep bulk transfer in a separate data pipeline.
[Inbound Private Link does not control outbound traffic](https://learn.microsoft.com/en-us/azure/logic-apps/secure-single-tenant-workflow-virtual-network-private-endpoint).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-integration.md) and the [reference architecture](../../reference-architectures/integration/azure-workflow-data-movement-platform.md) to check fit.
Use Logic Apps Standard to orchestrate across systems, and Data Factory for scheduled or bulk data movement.

| Outside this profile | Decision |
| --- | --- |
| Compute-hosted integration code and data transformation design are excluded. | Revisit the service choice with the workload owner before committing capacity. |

Estimate hosting plan, connector calls and run history against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm the caller path, outbound integration, runtime storage and operation-specific retry policy. Redact sensitive action inputs and outputs. | Integration service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Resubmitting a run can repeat completed actions. Read the backend outcome before retrying any non-idempotent step.
[Built-in connectors run in the same process as workflows](https://learn.microsoft.com/en-us/azure/logic-apps/single-tenant-overview-compare).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Track one durable workflow across a backend call. The service owner checks the scope and operations checks the outcome.](../../diagrams/integration-workflow-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/integration-workflow-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm the caller path, outbound integration, runtime storage and operation-specific retry policy. Redact sensitive action inputs and outputs.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Confirm the caller path, outbound integration, runtime storage and operation-specific retry policy. Redact sensitive action inputs and outputs.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use a stateful Logic Apps Standard workflow with a built-in connector and a durable business key. Keep bulk transfer in a separate data pipeline.
4. Submit a synthetic request twice and correlate the business key with one backend update. Verify an unapproved caller cannot invoke the workflow.

## Requirement inheritance

Apply the [resource standard](../../standards/workflow-data-movement.md) at the stated level. The [operating procedure](../../runbooks/workflow-data-movement-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| WD-STD-001 | Inherited | [Operator check 001](../../runbooks/workflow-data-movement-operations.md) applies. Inspect network settings and test approved private callers and denied public paths. |
| WD-STD-002 | Inherited | [Operator check 002](../../runbooks/workflow-data-movement-operations.md) applies under the condition in the standard. Inspect virtual network integration and connector paths, then test required and denied destinations. |
| WD-STD-003 | Not applicable | The workflow uses a built-in Logic Apps connector, without Data Factory. |
| WD-STD-004 | Inherited | [Operator check 004](../../runbooks/workflow-data-movement-operations.md) applies. Inspect connection authentication and least-privilege role grants. |
| WD-STD-005 | Inherited | [Operator check 005](../../runbooks/workflow-data-movement-operations.md) applies. Inspect transport encryption, storage protection and sensitive log settings. |
| WD-STD-006 | Inherited | [Operator check 006](../../runbooks/workflow-data-movement-operations.md) applies. Inspect idempotency design, timeout settings and failed-run recovery tests. |
| WD-STD-007 | Inherited | [Operator check 007](../../runbooks/workflow-data-movement-operations.md) applies. Test the Logic Apps runtime against peak demand and recovery targets. Data Factory integration runtimes are outside this pattern. |
| WD-STD-008 | Inherited | [Operator check 008](../../runbooks/workflow-data-movement-operations.md) applies. Inspect durable state, checkpoints and tested reconciliation procedures. |
| WD-STD-009 | Inherited | [Operator check 009](../../runbooks/workflow-data-movement-operations.md) applies. Inspect run telemetry, freshness measures and alert delivery. |
| WD-STD-010 | Inherited | [Operator check 010](../../runbooks/workflow-data-movement-operations.md) applies. Inspect audit events and threat detection ownership. |
| WD-STD-011 | Inherited | [Operator check 011](../../runbooks/workflow-data-movement-operations.md) applies. Inspect inventory and current support status. |
| WD-STD-012 | Not applicable | The workflow uses a built-in Logic Apps connector, without Data Factory. |
| WD-STD-013 | Inherited | [Operator check 013](../../runbooks/workflow-data-movement-operations.md) applies. Inspect source version, trigger state and rollback or reconciliation evidence. |
| WD-STD-014 | Inherited | [Operator check 014](../../runbooks/workflow-data-movement-operations.md) applies. Inspect usage attribution, utilisation and cost review. |

## Run it

For a stalled action compare run history with backend logs and private DNS. Establish whether the operation committed before the timeout.
Use the [recovery procedure](../../runbooks/workflow-data-movement-operations.md). Restore the last workflow package and connection references. Resume only unresolved operations from the journal, then reconcile totals with the backend owner.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/workflow-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
