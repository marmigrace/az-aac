---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare capacity for an isolated file workload

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/netappfiles-standard.md) and [standard](../standards/netapp-files.md) before changing the service.

## Irreversible actions

**Reverting a volume can discard later writes. Preserve the current copy and obtain data owner approval before using any revert operation.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Storage owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm regional quota, volume size, throughput, delegated subnet and directory dependencies. Separate incompatible protocol and access requirements.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When file access slows, compare pool headroom, volume throughput and client latency. Distinguish an export or directory failure from a capacity issue.
3. After separate volume approval, mount with a permitted client, deny an unrelated client and recover a known file to a different volume.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore to an isolated volume, check permissions, owner and file hash, then switch a single test client before moving the remaining mounts.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm provisioned pool size, service level and backups with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ANF-STD-001 | Operators plan an in-place revert. | Match the signed recovery request to the volume, snapshot time, affected clients and accepted loss. |
| ANF-STD-002 | The volume uses vaulted backup. | Restore a backup, mount the new volume and compare file contents, permissions and elapsed time with the recovery criteria. |
| ANF-STD-003 | Always | Confirm the copy survives loss of the original volume and meets [adopter input, recovery point target]. |
| ANF-STD-004 | Always | Inspect effective rules and routes. Confirm mounts from authorised networks succeed and unapproved networks fail. |
| ANF-STD-005 | The export offers a Root Access setting. | Check client ranges and export rule order. Confirm an unapproved root user cannot write as root. |
| ANF-STD-006 | Clients share the volume over multiple protocols. | Compare permitted and denied file operations for mapped accounts on each protocol against the selected security style. |
| ANF-STD-007 | The volume serves NFS clients. | Check each mount negotiates NFS version 4.1 with krb5p and a weaker mount fails. |
| ANF-STD-008 | The volume serves SMB clients. | Inspect negotiated session encryption on each supported client type and confirm cleartext access fails. |
| ANF-STD-009 | The workload must survive a zone outage. | Check target capacity and demonstrate client access to a secondary copy during a simulated primary outage. |
| ANF-STD-010 | Always | Check both thresholds against growth and response time. Verify sample alerts identify the affected volume. |
| ANF-STD-011 | The selected protocol supports file access logging on a critical volume. | Make a test file change and confirm the retained event identifies the actor and target. |
| ANF-STD-012 | Always | Check the change plan for deletion or replacement and obtain a validated copy and cutover record before proceeding. |
| ANF-STD-013 | Always | Compare peak throughput and latency with the agreed workload profile on the target tier. |
| ANF-STD-014 | Always | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Reverting a volume discards newer data and snapshots](https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-revert-volume).
