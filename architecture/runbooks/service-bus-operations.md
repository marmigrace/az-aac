---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Recover a stalled queue without losing messages

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/servicebus-standard.md) and [standard](../standards/service-bus.md) before changing the service.

## Irreversible actions

**Purging a queue or completing a failed message can destroy the only copy. Preserve message identifiers and isolate the failing consumer.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Sender representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm private resolution, listener health, expiry policy and the consumer's transaction journal before replaying any message.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When backlog grows, compare incoming and completed messages, dead-letter reasons, lock loss, throttling and downstream timeouts.
3. Send a synthetic message, confirm a receiver can settle it once and verify a sender cannot receive it. Test the alert route for a dead letter.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Fix the consumer or destination first. Replay a bounded sample with the original business key. Complete the dead letter only after confirming the downstream effect.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm messaging units, peak backlog and diagnostic retention with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| SB-STD-001 | Always | Confirm Premium capacity before requesting a private endpoint. |
| SB-STD-002 | Always | Read back public access and trusted service bypass. Require both off. |
| SB-STD-003 | Always | Resolve the service name privately and correlate the endpoint with the namespace. |
| SB-STD-004 | Always | Reject a local credential and authenticate with an approved identity. |
| SB-STD-005 | Always | Prove sender and receiver separation at the smallest scope. Reject Data Owner for applications. |
| SB-STD-006 | Always | Check the minimum version and reject a client below TLS 1.2. |
| SB-STD-007 | Always | Verify zone support in the selected region and document the failure exercise. |
| SB-STD-008 | Always | Locate OperationalLogs and RuntimeAuditLogs at the approved destination. |
| SB-STD-009 | Always | Verify the action group receives test notifications for each metric in the standard. |
| SB-STD-010 | Always | Compare the CanNotDelete lock scope with the production namespace ID. Stop if either is unknown or they differ. A null lock or an exception reference cannot prove protection. |
| SB-STD-011 | Always | Read the four mandatory tag values on the namespace and its endpoint. |
| SB-STD-012 | Always | Inspect each queue, topic and subscription for idle deletion. Reject an active idle expiry. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Private endpoints need the Premium tier](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus).
