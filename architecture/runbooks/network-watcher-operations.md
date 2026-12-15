---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Record traffic decisions for one virtual network

The management service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/management/networkwatcher-standard.md) and [standard](../standards/network-watcher.md) before changing the service.

## Irreversible actions

**Deleting the shared watcher can remove diagnostic history. Retain earlier evidence before changing log targets.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Management service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Network owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The approved scope excludes packet capture. If the design changes, reassess NW-STD-005, NW-STD-011 before proceeding.

Review privacy scope, storage access, retention, regional alignment and overlapping log configurations before enabling collection.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For missing records compare workload support, target network, log state and storage writes before treating silence as absence of traffic.
3. Generate one permitted and one denied synthetic flow on a supported path. Locate records by time and endpoints in protected storage.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the previous collection target, verify fresh records and preserve the displaced interval as a documented evidence gap.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm record volume, storage retention and analytics ingestion with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| NW-STD-001 | Always | Inventory regions and inspect instances and automatic enablement. |
| NW-STD-002 | Always | Inspect scope and destination and verify representative allowed and denied traffic records. |
| NW-STD-003 | Always | Compare supported traffic, precedence and records with the approved flow matrix. |
| NW-STD-004 | Always | Review watcher, storage and analytics roles and test denied access. |
| NW-STD-006 | Always | Verify transport, storage encryption and access against the destination standard. |
| NW-STD-007 | Always | Test Connection Monitor or an approved equivalent from actual clients, including failure criteria. |
| NW-STD-008 | Always | Rebuild in isolation and verify replacement flow logs and monitoring. |
| NW-STD-009 | Always | Generate approved test traffic and inspect fresh destination records. |
| NW-STD-010 | Always | Test a missing-record alarm using an approved monitoring method. |
| NW-STD-012 | Legacy NSG flow logs remain. | Inventory legacy logs, approve migration and verify replacement collection before retirement. |
| NW-STD-013 | Always | Inventory affected logs, captures, monitors and alerts. Preserve required records and obtain owner approval. |
| NW-STD-014 | Always | Compare network scope, volumes, retention, monitoring frequency and storage costs. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Deleting an instance removes its operations, history and alerts](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-create).
