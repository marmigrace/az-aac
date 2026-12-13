---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Publish a read-only service health dashboard

The management service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/management/dashboards-standard.md) and [standard](../standards/portal-dashboards.md) before changing the service.

## Irreversible actions

**A shared tile can reveal sensitive labels or queries. Retain a sanitised version of the previous layout.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Management service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Operations editor representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Inventory every tile query, data scope, refresh interval and audience. Separate permission to edit layout from access to telemetry.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a blank tile compare source access, resource references and time filters. Check that an editor did not publish a personal query dependency.
3. Open the published view as a reader and as a user without source access. Verify time range and freshness against the underlying query.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Republish the last sanitised layout and retest as a reader. Remove sensitive content through the incident process if it was exposed.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm query frequency and underlying log retention with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| PD-STD-001 | Always | Inspect resource and inherited roles and test editor and reader access. |
| PD-STD-002 | Always | Test allowed and denied access to each protected data source. |
| PD-STD-003 | Always | Inspect source definition and successful redeployment to a test scope. |
| PD-STD-004 | Always | Inspect linked alert rules and tested notification delivery. |
| PD-STD-005 | Always | Inspect tile content, embedded links and approved data classification. |
| PD-STD-006 | Always | Inspect ownership records and periodic review of queries and links. |
| PD-STD-007 | Always | Inspect reviewed definition and representative query results. |
| PD-STD-008 | Always | Inspect query usage where available and dependent cost records. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[New dashboards are private by default](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboards).
