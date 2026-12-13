---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Balance private TCP connections inside one region

The networking service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/networking/loadbalancing-regional.md) and [standard](../standards/regional-traffic-management.md) before changing the service.

## Irreversible actions

**Changing the frontend address can strand clients using cached records. Retain the previous listener while clients move.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Networking service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Private clients representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

This private TCP profile has no public frontend or application gateway. If the design changes, reassess RT-STD-007, RT-STD-012, RT-STD-013 before proceeding.

Refer inspection to the network owner. Use an application gateway for web routing or filtering. Confirm the frontend subnet has space and each backend permits the probe.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When the client handshake fails, compare the probe result with a direct application check. Inspect backend membership and subnet rules before changing the probe.
3. Connect with a trusted client, verify the application certificate and drain one backend. New requests must reach another healthy instance.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Return traffic to the previous frontend, restore pool membership and compare new connections with successful application responses.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm rules, bytes processed and spare backend capacity with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| RT-STD-001 | Always | Record listener protocol, routing and web inspection requirements. |
| RT-STD-002 | Always | Review frontend addressing and permitted client paths. |
| RT-STD-003 | Always | Test denied direct access for proxy ingress and permitted source paths for transport load balancers. |
| RT-STD-004 | Always | Review required probe sources, listener ports and separate platform management rules. Test healthy probe and permitted client connectivity. |
| RT-STD-005 | Always | Review assignments and separation of security policy ownership. |
| RT-STD-006 | Always | Test client and backend legs for proxies or endpoint encryption for pass-through traffic. |
| RT-STD-008 | Standard Load Balancer is deployed. | Observe new and existing TCP and UDP behaviour as applicable. |
| RT-STD-009 | Always | Record zone support, backend placement, failure scenarios and load tests. |
| RT-STD-010 | Always | Record failure injection, drain or reconnection behaviour and measured recovery. |
| RT-STD-011 | Always | Verify backend health, logs, metrics and tested alerts reach the approved destination. |
| RT-STD-014 | Always | Record current support, provider compatibility and migration path. |
| RT-STD-015 | Always | Record reviewed diff, rollback steps, probes and allowed and denied tests. |
| RT-STD-016 | Always | Reconcile actual charges and load tests with the tier and scaling configuration. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Established TCP connections can continue when a single backend probe fails](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-custom-probe-overview).
