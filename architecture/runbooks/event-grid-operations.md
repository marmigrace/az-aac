---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Trace a private event through a namespace topic

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/event-grid-event-distribution.md) and [standard](../standards/event-grid.md) before changing the service.

## Irreversible actions

**An unacknowledged event can expire before a consumer recovers. Never purge a failed event until its business outcome is known.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Application producer representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm the event source is an application. Prepare the subscription, dead-letter storage permissions and the consumer deduplication key separately.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When events stop arriving, compare publisher acceptance, subscription filters, delivery attempts, expiry and storage writes. Record the last confirmed event ID.
3. Publish a unique event and consume it privately. Reject one test event and locate its dead letter. Replay it twice and verify one downstream change.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Recover consumer access first. Replay a bounded set from protected storage after deduplication checks, then reconcile accepted, acknowledged and retained events.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm throughput units, operation count and dead-letter retention with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| EG-STD-001 | The subscription uses Basic push delivery. | Force a permanent delivery failure in a test environment and find the matching event in storage. |
| EG-STD-002 | The subscription belongs to a namespace topic. | Confirm the destination accepts a test dead letter using the configured writer identity. |
| EG-STD-003 | The topic or namespace supports private endpoints. | Resolve the endpoint from the intended network and confirm that the client uses its private address. |
| EG-STD-004 | The resource offers the public access control. | Check that public access is off and an authorised client outside the private network cannot connect. |
| EG-STD-005 | Event Grid pushes events to the destination. | Check the destination, caller controls, approver and review date against the deployed route. |
| EG-STD-006 | The destination supports managed identity for this operation. | Confirm that each destination accepts its assigned identity with only the required send or write permission. |
| EG-STD-007 | A webhook receives events. | Confirm a valid event succeeds and an unauthorised request fails before processing. |
| EG-STD-008 | Always | Check negotiated protocols on each leg against the approved baseline and reject older versions. |
| EG-STD-009 | Always | Deliver the same event twice and check for a single committed outcome. |
| EG-STD-010 | A consumer pulls events from a namespace. | Interrupt processing before commit and confirm the event can be received again after lock expiry. |
| EG-STD-011 | The route must survive a zone outage. | Verify regional support and show how the destination and storage survive the loss of one zone. |
| EG-STD-012 | Always | Check that the replay owner can recover a failed event once within [adopter input, recovery target]. |
| EG-STD-013 | Always | Test each failure and confirm notification reaches the named responder before the relevant retry window closes. |
| EG-STD-014 | Client applications publish directly to the topic. | Send an unauthorised test request and trace the denial to the security alert. |
| EG-STD-015 | Always | Compare the storage policy and retained event ages with [adopter input, dead-letter retention period]. |
| EG-STD-016 | Always | Show that matching events arrive and excluded events stay out of the subscription. |
| EG-STD-017 | Always | Replay [adopter input, peak event load] across all subscriptions and check delivery lag against [adopter input, latency target]. |
| EG-STD-018 | The resource supports tags. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. |
| EG-STD-019 | Always | Check the estimate includes traffic, retry operations, private connectivity and dead-letter storage. |
| EG-STD-020 | An application publishes or receives events directly. | Check each client succeeds on the approved route and fails for a different topic or unassigned action. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Namespace subscriptions use Blob Storage for dead letters](https://learn.microsoft.com/en-us/azure/event-grid/dead-letter-event-subscriptions-namespace-topics).
