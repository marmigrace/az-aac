---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prove network protection and alert routing per public address

The networking service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/networking/ddos-standard.md) and [standard](../standards/ddos-protection.md) before changing the service.

## Irreversible actions

**Removing an association before another plan is effective can leave public addresses outside the agreed protection scope.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Networking service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Network owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Reconcile the public IP inventory, supported resource types, existing plan associations and the action group recipient.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If a notification is missing, compare address scope, metric availability, alert state and action group delivery with the recipient log.
3. Check the effective protection status for each address. Exercise the notification route with a test alert and confirm receipt. Do not generate attack traffic.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Reconcile the original association and alert rules. Ask the network owner to restore missing coverage before signing off the address list.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm plan charges, covered IP count and alert evaluations with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| DDOS-STD-001 | Always | Inventory names owner, address, resource type, eligible tier and effective protection or residual risk. |
| DDOS-STD-002 | Always | Compare addresses with the approved traffic matrix and private alternatives. |
| DDOS-STD-003 | Always | Verify the actual IP Protection setting or network plan association and support per address. |
| DDOS-STD-004 | The service cannot use the required tier. | Review eligibility and verify alternative ingress or accepted residual risk. |
| DDOS-STD-005 | Always | Review assignments and test denial for a reader. |
| DDOS-STD-006 | Mitigation records are exported. | Verify transport, encryption and reader access at the destination. |
| DDOS-STD-007 | Always | Record application bottlenecks, scaling criteria and tested capacity. |
| DDOS-STD-008 | Always | Record escalation, mitigation review, measured recovery and owner acceptance. |
| DDOS-STD-009 | Always | Check Under DDoS attack or not, Maximum aggregation, threshold at least 1 and tested action group. |
| DDOS-STD-010 | Always | Verify diagnostic categories, retention and receipt of representative data. |
| DDOS-STD-011 | Exposed HTTP services require inspection. | Test selected web controls using approved safe fixtures. |
| DDOS-STD-012 | Always | Record resource support, region, SKU and effective protection after replacement. |
| DDOS-STD-013 | Always | Compare live protected IP status with approved inventory and owning configuration. |
| DDOS-STD-014 | Always | Compare protected IP count, required features and approved estimate. |
| DDOS-STD-015 | Always | Inspect cost_centre, owner, environment and data_classification where supported. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Both paid tiers include layer 3/4 automatic mitigation](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison).
