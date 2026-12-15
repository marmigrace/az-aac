---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Schedule shutdown for a disposable lab workload

The compute service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/compute/devtestlabs-standard.md) and [standard](../standards/devtest-labs.md) before changing the service.

## Irreversible actions

**Shutdown can interrupt unsaved work. Deleting the VM or lab is a separate destructive action and cannot recover that work.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Compute service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Lab owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Check the target, effective schedule, local working hours, inherited exceptions and whether a running test needs advance notice.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a missed shutdown inspect schedule enablement, scope, time zone and conflicting automation. Check actual allocation state before reporting savings.
3. On a disposable target compare the scheduled UTC time with the observed power state and a successful restart. Check unrelated targets remain unchanged.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the previous schedule and arrange an approved restart. Verify the test workspace and revise the exception expiry with its owner.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm allocated VM hours, retained disks and schedule exceptions with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| DTL-STD-001 | Always | Inspect lab subnet settings and attempt external access to a test VM. |
| DTL-STD-002 | Always | Inspect network segmentation and test that unapproved production paths fail. |
| DTL-STD-003 | Always | Review direct and inherited roles and test a restricted user. |
| DTL-STD-004 | Always | Inspect disk and storage encryption for sampled lab machines. |
| DTL-STD-005 | Always | Inspect backup or export records and a representative recovery test. |
| DTL-STD-006 | Always | Test activity log alert delivery to the responsible team. |
| DTL-STD-007 | Always | Inspect security agent or approved alternative coverage. |
| DTL-STD-008 | Always | Inspect allowed images, repositories and artefact approval records. |
| DTL-STD-009 | Always | Inspect approved sources, version history and representative deployment test. |
| DTL-STD-010 | Always | Inspect lab policies and an attempted out-of-policy deployment. |
| DTL-STD-011 | Always | Inspect shutdown policies and recent VM stop results. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The default subnet enables shared public IP](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-shared-ip).
