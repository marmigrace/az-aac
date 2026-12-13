---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Place a subscription under one reviewed parent

The governance service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/governance/managementgroups-standard.md) and [standard](../standards/management-groups-subscriptions.md) before changing the service.

## Irreversible actions

**Moving a subscription changes inherited controls. Returning it may require permissions the operator no longer has.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Governance service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Subscription owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Compare inherited assignments, restrictions and effective administrator access at source and destination before any move.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If access changes unexpectedly, pause further moves. Compare inherited roles and policy scope from the recorded source and destination parents.
3. Compare the pilot subscription with the expected assignment inventory. Confirm the support team retains access and an unrelated operator is refused.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Ask the hierarchy owner to review a return to the previous parent. Validate access, billing allocation and policy results after any correction.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm subscription services, shared allocations and governance operations with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| MGS-STD-001 | Always | Inspect tenant hierarchy settings, roles and denied unauthorised changes. |
| MGS-STD-002 | Always | Inspect direct and inherited roles, access reviews and elevation controls. |
| MGS-STD-003 | Always | Inspect effective policy and access and representative recovery-path tests. |
| MGS-STD-004 | Always | Inspect configuration history and tested reconciliation or restoration plan. |
| MGS-STD-005 | Always | Inspect export settings, health alerts and tested notification routing. |
| MGS-STD-006 | Always | Inspect change audit records, alert ownership and response procedures. |
| MGS-STD-007 | Always | Inspect subscription inventory, default placement, owner and baseline acceptance evidence. |
| MGS-STD-008 | Always | Inspect hierarchy design and rationale for each management group. |
| MGS-STD-009 | Always | Inspect current and target inheritance, impacted workloads and authorised rollback plan. |
| MGS-STD-010 | Always | Inspect impact assessment, exports and tested post-transfer access procedure. |
| MGS-STD-011 | Always | Inspect owner metadata, budget coverage and cost allocation reports. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Management group governance cascades to associated subscriptions](https://learn.microsoft.com/en-us/azure/governance/management-groups/overview).
