---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Fence a resilience exercise to one disposable group

The management service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/management/chaos-standard.md) and [standard](../standards/chaos-studio.md) before changing the service.

## Irreversible actions

**A fault may outlive a cancelled exercise. Agree a recovery route outside the affected service before any separately approved run.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Management service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Exercise owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

List every dependency, the abort owner and the recovery target. Reject a group with shared or production resources.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If the expected boundary or health signal is missing, stop preparation. In a separately approved exercise invoke the agreed stop procedure and alert the service owner.
3. Validate the scope against the target inventory. Rehearse the stop and recovery procedure as a tabletop exercise without starting a fault.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Reconcile every affected target with baseline health. Run a client transaction and confirm recovery before removing the exercise boundary.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm target resources, recovery capacity and telemetry with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| CHAOS-STD-001 | Always | Inspect target inventory, allowed endpoints and tested connectivity. |
| CHAOS-STD-002 | Always | Inspect target-level role assignments and deny tests outside scope. |
| CHAOS-STD-003 | Always | Inspect role assignments and approval evidence for a production run. |
| CHAOS-STD-004 | Always | Inspect data classification, storage protection and authorised report access. |
| CHAOS-STD-005 | Always | Inspect tested stop criteria, blast radius and stop procedure. |
| CHAOS-STD-006 | Always | Inspect independent recovery runbook and measured recovery results. |
| CHAOS-STD-007 | Always | Inspect timestamps, target fault status and application measurements. |
| CHAOS-STD-008 | Always | Inspect audit records, alert routing and review evidence. |
| CHAOS-STD-009 | Always | Inspect resource model and documented capability gap for any classic use. |
| CHAOS-STD-010 | Always | Inspect fault parameters, scope, stop criteria and signed approval. |
| CHAOS-STD-011 | Always | Inspect predicted impact and actual post-run cost review. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The Workspaces model is replacing the legacy Experiments model](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview).
