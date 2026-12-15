---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Isolate a workspace for classic analytics compute

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/databricks-standard.md) and [standard](../standards/databricks.md) before changing the service.

## Irreversible actions

**Recreating a workspace can break job references and access bindings. Preserve job definitions and external data locations independently.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Data engineering representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Validate delegated subnet capacity, private browser sign-in, client DNS, controlled egress and the separate catalogue owner.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When jobs stall, compare workspace access, cluster start events, network egress and catalogue grants. Isolate storage denial from compute failure.
3. Run a small governed query from approved classic compute. Verify an unassigned user cannot read the dataset and compute terminates as intended.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Recreate the last approved job on isolated compute and replay a bounded input. Reconcile output partitions before resuming the schedule.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm compute units, worker uptime, idle clusters and data movement with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| DBX-STD-001 | Always | Inspect inbound connectivity and DNS from approved client networks. |
| DBX-STD-002 | Always | Inspect compute network design, effective rules and denied egress tests. |
| DBX-STD-003 | Before using serverless compute | Inspect serverless connectivity, egress policy and negative tests. Apply the serverless check only when serverless compute is proposed. Verify prior approval, allowed destinations and a denied outbound request. The classic profile supplies no serverless evidence. |
| DBX-STD-004 | Always | Export catalog, schema and object permissions and test denied access. |
| DBX-STD-005 | Always | Inspect access connectors, storage grants and authentication logs. |
| DBX-STD-006 | Always | Inspect data locations, encryption settings and key recovery obligations. |
| DBX-STD-007 | Always | Review region and zone design, capacity and failure tests. |
| DBX-STD-008 | Always | Recreate a representative workload and verify data access and results. |
| DBX-STD-009 | Always | Verify audit events, job metrics and tested alert delivery. |
| DBX-STD-010 | Always | Inspect detection rules, tested alerts and investigation ownership. |
| DBX-STD-011 | Always | Inspect compute policies, runtime inventory and lifecycle review. |
| DBX-STD-012 | Always | Inspect code review, release evidence and rollback or restore test. |
| DBX-STD-013 | Always | Inspect cluster and warehouse policies, usage attribution and performance metrics. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Private workspace user access is documented](https://learn.microsoft.com/en-us/azure/databricks/security/).
