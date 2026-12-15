---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Trace one inspected flow between two spokes

The networking service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/networking/firewall-standard.md) and [standard](../standards/network-security-inspection.md) before changing the service.

## Irreversible actions

**A default route change can divert unrelated traffic. Record the original next hop and a separate management route.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Networking service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Source spoke representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Capture both effective routes and the approved source, destination, protocol, port and inspection decision.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If a client times out, compare the source rule, next hop, firewall decision and destination rule in order. Check asymmetric return traffic.
3. Start a fresh allowed connection and a fresh prohibited one. Match both decisions to the firewall log and verify the return path.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the last reviewed route and rule versions with both network owners. Recheck both paths without bypassing inspection.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm firewall hours, data processed and log ingestion with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| NSI-STD-001 | Always | The matrix records source, destination, protocol, port, direction and owner. |
| NSI-STD-002 | Always | Compare effective subnet and interface rules with the matrix, including required platform flows. |
| NSI-STD-003 | Always | Fresh connections from unapproved sources fail while required traffic succeeds. |
| NSI-STD-004 | Inspection is required. | Effective routes and firewall records match an approved test flow. |
| NSI-STD-005 | Stateful inspection is required. | Correlate a connection with forward and return routes and appliance records. |
| NSI-STD-006 | An endpoint path requires inspection. | Review endpoint-specific routes and policies, then correlate a denied flow with firewall logs. |
| NSI-STD-007 | Always | Review direct and inherited assignments against approved roles. |
| NSI-STD-008 | Always | Test negotiated encryption or document an approved GR-002 exception. |
| NSI-STD-009 | TLS inspection is required. | Review trust distribution, exclusions, certificate rotation and compatibility tests. |
| NSI-STD-010 | Traffic uses shared inspection. | Record SKU limits, zone support, peak flows and measured failover behaviour. |
| NSI-STD-011 | Always | Record restoration and fresh allowed and denied connection results. |
| NSI-STD-012 | Always | Verify applicable flow and firewall logs arrive with approved retention. |
| NSI-STD-013 | A firewall or appliance is deployed. | Test alert delivery for the agreed thresholds. |
| NSI-STD-014 | The inspection service offers applicable threat protection. | Record supported features and test detection or blocking. |
| NSI-STD-015 | Existing NSG flow logs are present. | Show replacement collection before removing legacy flow logs. |
| NSI-STD-016 | Always | Record fresh positive and negative tests and the disposition of existing sessions. |
| NSI-STD-017 | Always | Compare actual charges, capacity and allocation with the approved cost model. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Removing an allow rule does not terminate existing connections](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview).
