---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Stage restartable jobs on a scratch file system

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/lustre-managed.md) and [standard](../standards/managed-lustre.md) before changing the service.

## Irreversible actions

**Deleting the scratch system loses unexported output. Compare the full result manifest including metadata before decommissioning.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Compute nodes representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

A separate copy process handles staging. No integrated Blob export is configured. If the design changes, reassess AMLFS-STD-002, AMLFS-STD-005 before proceeding.

Confirm client compatibility, subnet capacity, transport protection and the external checkpoint location. Do not assume a Blob link exists.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. On a stalled job check mounts, capacity, metadata load and the last durable checkpoint. Pause cleanup while any result remains unverified.
3. Mount from one test node, verify the intended permissions and compare an exported result and its metadata with the local copy.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Recreate scratch space, restage immutable inputs and restart from the last exported checkpoint. Reconcile hashes and ownership before releasing compute.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm provisioned storage, performance tier and time spent idle with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| AMLFS-STD-001 | Always | Rebuild a test job from external inputs and compare the restored outputs with the recorded checksums. |
| AMLFS-STD-003 | Always | Check address headroom, permitted clients and required service traffic. Verify a client outside the approved networks cannot mount the file system. |
| AMLFS-STD-004 | Always | Inspect the trusted client list and verify a test write from an untrusted root account uses an unprivileged identity. |
| AMLFS-STD-006 | Always | Confirm each client size supports encryption. Capture negotiated protection during a mount and reject unprotected paths. |
| AMLFS-STD-007 | Always | Check the creation plan. For customer keys, require tested key recovery and a GR-001 exception for any required public vault access. |
| AMLFS-STD-008 | Restarting from original inputs would miss the processing deadline. | Interrupt a representative job and measure time to finish from the latest checkpoint against the agreed deadline. |
| AMLFS-STD-009 | Always | Compare byte and file count thresholds with peak job growth and confirm the response team receives both alerts. |
| AMLFS-STD-010 | Always | Verify an authorised test change produces an event with the actor, affected file system and time. |
| AMLFS-STD-011 | Always | Check the chosen container and access tests or a tested alternative for preserving required results. |
| AMLFS-STD-012 | Always | Match the image to the support matrix and attach a successful mount, read and write test. |
| AMLFS-STD-013 | Always | Compare current bottlenecks, measured throughput and the revised cost with [adopter input, job targets]. |
| AMLFS-STD-014 | Always | Record the next scheduled use or a retirement decision with a verified external copy. |
| AMLFS-STD-015 | Always | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[A content export can miss file permission changes](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/export-data).
