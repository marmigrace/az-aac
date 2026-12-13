---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Isolate an analytical cluster and replay its inputs

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/explorer-standard.md) and [standard](../standards/data-explorer.md) before changing the service.

## Irreversible actions

**Purging a table can defeat recovery. Keep a source copy and an ingestion watermark outside the cluster.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Ingestion owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm zone availability, ingestion identity, private endpoints and replay storage. Plan any required lock change and its restoration under separate authority.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. On stale results compare the source watermark, ingestion failures, queued batches and query latency before changing cluster size.
3. Ingest a synthetic batch, query it by batch ID and reconcile the count. Verify an unrelated principal cannot query the database.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Resume from the last confirmed watermark into a staging table. Deduplicate by event ID and reconcile aggregates before redirecting readers.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm cluster hours, cache size, retained extents and ingestion load with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ADX-STD-001 | Always | Compare the target database, affected record count and deletion predicate with the signed data owner request before execution. |
| ADX-STD-002 | Always | Resolve both query and ingestion names from client networks and test both paths against approved private addresses. |
| ADX-STD-003 | Always | Inspect network settings and confirm a request from an unapproved public network fails. |
| ADX-STD-004 | Always | Check one restriction method is active. Test a permitted connection and an unapproved destination with non-sensitive data. |
| ADX-STD-005 | Always | Compare trustedExternalTenants with approved tenant records. Reject wildcard entries and test an unapproved tenant. |
| ADX-STD-006 | Always | Compare effective grants with duties and confirm a reader cannot ingest or alter a table. |
| ADX-STD-007 | Always | Check the selected machine size supports disk encryption and inspect the active cluster setting. |
| ADX-STD-008 | The target region supports zones and ingestion must survive a zone outage. | Check deployed zone placement and confirm clients can resume ingestion after a simulated zone loss. |
| ADX-STD-009 | Always | Restore definitions and replay from a protected source. Compare record counts, query results and elapsed time against the recovery targets. |
| ADX-STD-010 | Always | Delay a test event and verify the alert names the affected connection and destination. |
| ADX-STD-011 | Always | Find a known command and query in the retained logs. Verify access is limited to the approved review roles. |
| ADX-STD-012 | Always | Inspect inherited and direct locks. For Terraform management, check a read-only lock and a controlled unlock procedure for updates. |
| ADX-STD-013 | Always | Compare representative query latency and cost across candidate cache windows while keeping retention fixed. |
| ADX-STD-014 | Always | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Public access can be disabled separately](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-private-endpoint).
