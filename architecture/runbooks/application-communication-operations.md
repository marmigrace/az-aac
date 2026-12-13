---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Reconnect SignalR clients without losing durable state

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/appcommunication-standard.md) and [standard](../standards/application-communication.md) before changing the service.

## Irreversible actions

**A disconnected client can miss updates. Keep a sequence number and an authoritative snapshot outside the connection.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Web client representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The selected path uses SignalR, without Notification Hubs or Web PubSub. If the design changes, reassess ACOM-STD-001, ACOM-STD-002, ACOM-STD-008, ACOM-STD-010, ACOM-STD-011, ACOM-STD-014, ACOM-STD-021, ACOM-STD-022, ACOM-STD-023 before proceeding.

Confirm trusted origins, connection limits, token lifetime and the state refresh endpoint. Exclude background push notifications from this live path.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For an update gap correlate negotiation failures, server connections, disconnects and the client's last sequence number.
3. Disconnect a synthetic client, change its data and reconnect. Verify it refreshes missing state and cannot join another user's group.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the previous negotiation endpoint, reconnect clients with jitter and reload authorised snapshots. Reconcile the last sequence before accepting live updates.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm concurrent connections, service units and message volume with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ACOM-STD-003 | A new SignalR Service instance is created. | Check the mode matches the application design and exercise a real client negotiation. |
| ACOM-STD-004 | The selected service and tier support the required private path. | Verify private name resolution and client connectivity from the approved network. |
| ACOM-STD-005 | The selected service offers this setting. | Verify public access is off and a connection from outside the private boundary fails. |
| ACOM-STD-006 | An internet client requires access or the required private path is unavailable. | Inspect the route, compensating controls, accountable approver and review date for each unavoidable public path. |
| ACOM-STD-007 | The channel targets an identifiable user or restricted group. | Try a different user's group or tag and verify the backend denies access before creating membership. |
| ACOM-STD-009 | SignalR clients and servers support the chosen identity path. | Test Entra access first and confirm the old key fails after cutover. |
| ACOM-STD-012 | Always | Confirm secure web or socket connections reject invalid certificates and plaintext traffic. |
| ACOM-STD-013 | The workload uses SignalR Service. | Drop each connection in turn and verify authorised updates resume without manual action. |
| ACOM-STD-015 | Always | Restore endpoint configuration, access and dependencies in isolation and confirm a test delivery meets [adopter input, recovery target]. |
| ACOM-STD-016 | Always | Trace a synthetic message to the intended client and verify an alert fires if delivery stalls. |
| ACOM-STD-017 | Always | Test denied connections and confirm the responder receives the service and failure reason without exposing tokens. |
| ACOM-STD-018 | Always | Send each supported client version a candidate message and compare its result with the expected behaviour. |
| ACOM-STD-019 | Always | Compare observed throttling and latency at [adopter input, peak demand] with the approved limits. |
| ACOM-STD-020 | The resource supports tags. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. |
| ACOM-STD-024 | Always | Compare connection peaks, recipients per message and push volume as applicable with the chosen service tier and actual charges. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[New SignalR workloads should choose Default or Serverless](https://learn.microsoft.com/en-us/azure/azure-signalr/concept-service-mode).
