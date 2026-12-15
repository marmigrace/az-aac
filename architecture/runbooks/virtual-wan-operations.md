---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Start a managed routing hub without branch transit

The networking service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/networking/vwan-standard.md) and [standard](../standards/virtual-wan.md) before changing the service.

## Irreversible actions

**Publishing a broad route can divert other tenants. Retain the previous connection and both route tables.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Networking service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Branch owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Compare the proposed hub range with spoke and branch allocations. Name the owners of inspection, gateways and each propagated prefix.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. On one-way loss, capture learned and advertised prefixes. Check return routing, table associations and the inspection path.
3. After separate connection approval, test a permitted prefix and a prohibited spoke pair in both directions. Compare effective routes at both ends.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Withdraw only the changed advertisement under network change control. Restore the previous associations and verify paths before resuming propagation.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm hub hours, connections, routing capacity and processed traffic with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| VWAN-STD-001 | Always | Compare VPN, ExpressRoute, VNet transit and firewall capabilities with tier support. |
| VWAN-STD-002 | Always | Review hub, spoke and branch address plans against limits. |
| VWAN-STD-003 | Always | Test permitted, denied and bypass paths between relevant connection types. |
| VWAN-STD-004 | Always | Record tables, static routes, propagations and next hops against current prerequisites. |
| VWAN-STD-005 | Central inspection is required. | Correlate effective routes and security logs in both directions, including bypass tests. |
| VWAN-STD-006 | Always | Review direct and inherited assignments against approved roles. |
| VWAN-STD-007 | Always | Record encryption coverage and test protocols for applicable connections. |
| VWAN-STD-008 | Always | Record failure domains, independent paths, regional support and measured demand. |
| VWAN-STD-009 | Always | Test agreed failures, route convergence, security and return paths. |
| VWAN-STD-010 | Always | Verify applicable metrics, logs and alert delivery. |
| VWAN-STD-011 | Always | Record current DDoS eligibility, approved controls and residual risk. |
| VWAN-STD-012 | Always | Document the transition, current restrictions and impact on dependent connections. |
| VWAN-STD-013 | Routing intent is being enabled or materially changed. | Inspect versioned gateways, connections and route tables and rehearse restoration. |
| VWAN-STD-014 | Always | Record routes, fresh allowed and denied paths and the rollback decision. |
| VWAN-STD-015 | Always | Compare capacity, processing, inspection and shared allocation with approved estimates. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Standard cannot be downgraded to Basic](https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about).
