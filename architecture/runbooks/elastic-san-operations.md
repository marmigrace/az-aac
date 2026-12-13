---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Isolate a block storage group for trusted hosts

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/elasticsan-standard.md) and [standard](../standards/elastic-san.md) before changing the service.

## Irreversible actions

**Multiple uncoordinated writers can corrupt a volume. Fence stale sessions and validate the cluster manager before sharing any target.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Approved initiator representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Require the transport protection decision and an approved GR-002 exception wherever encryption cannot be demonstrated. Check initiator identities and private name resolution.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If a target disappears, compare discovery, private DNS, session state and initiator allowlists. Stop writes on a path ownership conflict.
3. Connect one authorised test initiator and check an unrelated host cannot connect. Verify multipath status and a restored test file separately.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Recover connectivity to the original target after fencing. For damaged data, present a restored copy to an isolated host before admitting a writer.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm base capacity, additional capacity and measured throughput with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ESAN-STD-001 | This standard covers standard iSCSI volumes. Assess Elastic SAN Next Generation separately. | Check each group contains only volumes intended for the same set of authorised hosts. |
| ESAN-STD-002 | Always | Check name resolution and a successful connection from an approved host. Verify denial from an unrelated host. |
| ESAN-STD-003 | Always | Inspect the SAN access setting. Test a connection outside the approved private endpoints. |
| ESAN-STD-004 | Always | Check role scope. Confirm a routine host identity cannot delete a volume group. |
| ESAN-STD-005 | Always | Compare allowed network sources to the host inventory. Test a denied mount from another host. |
| ESAN-STD-006 | Always | Check the exception lists affected data, compensating controls, accountable approver and expiry before any mount. |
| ESAN-STD-007 | Always | Check the effective key source and an owner for key recovery. |
| ESAN-STD-008 | Always | Check the deployment plan and regional support before creating volumes. |
| ESAN-STD-009 | Multiple hosts share a volume. | Check failover tests show exclusive write ownership or safe cluster coordination. |
| ESAN-STD-010 | Always | Review an interruption test for the selected host and initiator against the recovery target. |
| ESAN-STD-011 | Always | Restore an independent copy to a separate volume. Verify application consistency and elapsed recovery time. |
| ESAN-STD-012 | Always | Confirm the alert identifies aggregate demand and the busiest volumes under concurrent load. |
| ESAN-STD-013 | Always | Trace a controlled rule change to a security notification with the affected group and actor. |
| ESAN-STD-014 | Always | Check zero sessions, owner release and a valid independent recovery copy before deletion. |
| ESAN-STD-015 | Always | Match every affected volume and recovery record to an approved disposition. |
| ESAN-STD-016 | Always | Compare aggregate peak tests with both capacity options and their costs. |
| ESAN-STD-017 | Always | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Volume group networking applies to its member volumes](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning).
