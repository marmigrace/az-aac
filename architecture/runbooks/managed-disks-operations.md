---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Attach a recoverable data disk to one private writer

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/disks-managed.md) and [standard](../standards/managed-disks.md) before changing the service.

## Irreversible actions

**Creating a replacement disk does not restore its contents. Capture an application-consistent copy before resizing or reattaching the volume.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Compute owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

This is a new data disk with platform keys, one writer and no export. If the design changes, reassess MDISK-STD-002, MDISK-STD-005, MDISK-STD-007, MDISK-STD-012, MDISK-STD-013, MDISK-STD-014 before proceeding.

Confirm host and regional compatibility, expected throughput, cache encryption and the intended detach behaviour on host removal.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For elevated latency compare host limits, disk queue and throughput with application timings. Check attachment identity before attempting a mount.
3. Mount a test disk, write a known file and verify it through a separate recovery copy. Check that an export request is refused.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Fence the original writer. Restore an isolated disk and validate the file system and application checkpoint before attaching a replacement.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm provisioned capacity, snapshots and throughput with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| MDISK-STD-001 | Always | Check `NetworkAccessPolicy` is `DenyAll` on both the disk and its snapshots. Verify an export request fails. |
| MDISK-STD-003 | Always | Review effective permissions and a failed transfer attempt by a routine machine operator. |
| MDISK-STD-004 | Always | Inspect disk encryption, host cache coverage and key ownership against GR-002. |
| MDISK-STD-006 | The disk type and region support zone redundancy. | Check disk type and regional support. Verify another host can recover the data within the target. |
| MDISK-STD-008 | Always | Inspect the attachment deletion setting and the planned deletion scope. |
| MDISK-STD-009 | Always | Check a restore from a consistent recovery point including keys, attachment order and application integrity. |
| MDISK-STD-010 | Always | Check a test alert distinguishes the virtual machine limit from a disk limit. |
| MDISK-STD-011 | Always | Verify a test grant reaches the security responder with the caller and resource. |
| MDISK-STD-015 | Always | Compare the host limits and peak demand with the proposed disk cost. |
| MDISK-STD-016 | Always | Check every detached disk has an owner, retention reason and review date. |
| MDISK-STD-017 | Always | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[DenyAll blocks export of the individual disk or snapshot](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-restrict-import-export-overview).
