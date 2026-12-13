---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Restrict a business connector to its intended backend

Guidance version 0.1, 13 December 2026. Proposed owner is the integration service owner. Azure tests have not run for this profile.

**Changing a connector rule can suspend dependent flows. Preserve the previous managed solution and an inventory of running processes.**

## Use this pattern?

Separate development and production environments. Use a reviewed connector group, connection references and a managed solution for promotion.
[A data policy violation can suspend or quarantine an app, flow or chatbot](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-integration.md) and the [reference architecture](../../reference-architectures/integration/power-platform-azure-integration-platform.md) to check fit.
Several teams' Power Platform solutions need Azure services or private resources.

| Outside this profile | Decision |
| --- | --- |
| You need app or flow design, Dataverse data models, licence selection, migration or a detailed inbound design. | Revisit the service choice with the workload owner before committing capacity. |

Estimate user licensing, connector entitlements and capacity use against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm environment ownership, network support, connector restrictions and the service identity behind each reference. Test controls in a disposable environment. | Integration service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Changing a connector rule can suspend dependent flows. Preserve the previous managed solution and an inventory of running processes.
[Each environment belongs to a Microsoft Entra tenant and only that tenant's users can reach its resources](https://learn.microsoft.com/power-platform/admin/environments-overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Restrict a business connector to its intended backend. The service owner checks the scope and operations checks the outcome.](../../diagrams/integration-powerplatform-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/integration-powerplatform-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm environment ownership, network support, connector restrictions and the service identity behind each reference. Test controls in a disposable environment.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Confirm environment ownership, network support, connector restrictions and the service identity behind each reference. Test controls in a disposable environment.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Separate development and production environments. Use a reviewed connector group, connection references and a managed solution for promotion.
4. Run a synthetic transaction through the permitted connector and attempt a prohibited connector combination. Verify only the approved transaction reaches the backend.

## Requirement inheritance

Apply the [resource standard](../../standards/power-platform.md) at the stated level. The [operating procedure](../../runbooks/power-platform-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| PP-STD-001 | Inherited | [Operator check 001](../../runbooks/power-platform-operations.md) applies. Inspect connector allowlists, private connectivity support and denied-path tests. |
| PP-STD-002 | Inherited | [Operator check 002](../../runbooks/power-platform-operations.md) applies. Inspect environment inventory, ownership and access assignments. |
| PP-STD-003 | Inherited | [Operator check 003](../../runbooks/power-platform-operations.md) applies. Inspect connector authentication, ownership, credential lifecycle and fallback approval. |
| PP-STD-004 | Inherited | [Operator check 004](../../runbooks/power-platform-operations.md) applies. Inspect transport, data storage and secure input and output settings where supported. |
| PP-STD-005 | Inherited | [Operator check 005](../../runbooks/power-platform-operations.md) applies. Inspect workload targets, dependency map and load or failure tests. |
| PP-STD-006 | Inherited | [Operator check 006](../../runbooks/power-platform-operations.md) applies. Inspect backup scope, solution exports and representative restore results. |
| PP-STD-007 | Inherited | [Operator check 007](../../runbooks/power-platform-operations.md) applies. Inspect audit access, failure telemetry and tested alerts. |
| PP-STD-008 | Inherited | [Operator check 008](../../runbooks/power-platform-operations.md) applies. Inspect effective data policies and negative transfer tests. |
| PP-STD-009 | Inherited | [Operator check 009](../../runbooks/power-platform-operations.md) applies. Inspect connector inventory, entitlement and lifecycle review. |
| PP-STD-010 | Inherited | [Operator check 010](../../runbooks/power-platform-operations.md) applies. Inspect impact assessment, test environment results and staged rollout approval. |
| PP-STD-011 | Inherited | [Operator check 011](../../runbooks/power-platform-operations.md) applies. Inspect capacity usage, licence allocation and budget review. |

## Run it

For a suspended flow compare environment policy changes, connection references, account state and the last completed transaction.
Use the [recovery procedure](../../runbooks/power-platform-operations.md). Restore the reviewed solution and bindings through the environment owner. Reconcile unfinished runs before resuming schedules. Keep prohibited paths closed.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/powerplatform-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
