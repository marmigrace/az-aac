---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Track one durable workflow across a backend call

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/workflow-standard.md) and [standard](../standards/workflow-data-movement.md) before changing the service.

## Irreversible actions

**Resubmitting a run can repeat completed actions. Read the backend outcome before retrying any non-idempotent step.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Private caller representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The workflow uses a built-in Logic Apps connector, without Data Factory. If the design changes, reassess WD-STD-003, WD-STD-012 before proceeding.

Confirm the caller path, outbound integration, runtime storage and operation-specific retry policy. Redact sensitive action inputs and outputs.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a stalled action compare run history with backend logs and private DNS. Establish whether the operation committed before the timeout.
3. Submit a synthetic request twice and correlate the business key with one backend update. Verify an unapproved caller cannot invoke the workflow.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the last workflow package and connection references. Resume only unresolved operations from the journal, then reconcile totals with the backend owner.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm hosting plan, connector calls and run history with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| WD-STD-001 | Always | Inspect network settings and test approved private callers and denied public paths. |
| WD-STD-002 | For Logic Apps Standard. | Inspect virtual network integration and connector paths, then test required and denied destinations. |
| WD-STD-004 | Always | Inspect connection authentication and least-privilege role grants. |
| WD-STD-005 | Always | Inspect transport encryption, storage protection and sensitive log settings. |
| WD-STD-006 | Always | Inspect idempotency design, timeout settings and failed-run recovery tests. |
| WD-STD-007 | For the selected runtime | Inspect runtime topology, redundancy where supported and capacity tests. Identify the runtime serving this workflow and test its capacity and recovery. The Logic Apps profile excludes Data Factory. Do not claim evidence for a separate integration runtime from this profile. |
| WD-STD-008 | Always | Inspect durable state, checkpoints and tested reconciliation procedures. |
| WD-STD-009 | Always | Inspect run telemetry, freshness measures and alert delivery. |
| WD-STD-010 | Always | Inspect audit events and threat detection ownership. |
| WD-STD-011 | Always | Inspect inventory and current support status. |
| WD-STD-013 | Always | Inspect source version, trigger state and rollback or reconciliation evidence. |
| WD-STD-014 | Always | Inspect usage attribution, utilisation and cost review. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Inbound Private Link does not control outbound traffic](https://learn.microsoft.com/en-us/azure/logic-apps/secure-single-tenant-workflow-virtual-network-private-endpoint).
