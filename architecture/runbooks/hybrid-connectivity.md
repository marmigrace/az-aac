---
type: runbook
maturity: guidance
sources_checked: null
review_by: '2027-03-13'
---

# Active-active VPN gateway operations and recovery

## Scope

The module creates one Azure gateway. A site owner controls peers, connections and route exchange. A successful gateway creation proves no tunnel.
Use the [pattern](../patterns/networking/hybrid-standard.md) and [standard](../standards/hybrid-connectivity.md).
All Azure procedures are untested. Use synthetic data in an isolated test boundary only.

## Data loss and one-way choices

Deleting a gateway interrupts every dependent connection. Recreating it can change attachment details. The network owner must confirm zero consumers before removal.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Network operator | Runs the change and watches service health | Recovery steps and return to service |
| Site network owner | Checks the dependency and tests service behaviour | Impact, test window and rollback conditions |
| Cost owner | Prices the full test window and checks actual charges | Spend limit and stop time |

## Prerequisites

Check the prefix register for overlaps and compare allowed source, destination, protocol and port pairs in both directions (HYC-STD-001, HYC-STD-002).
Limit deployment rights to the lab gateway and the read and join actions for its subnet and public IPs.
Have the network owner inspect routes read-only and retain configuration exports and change alerts. Any route or peer change requires separate authority (HYC-STD-004, HYC-STD-012, HYC-STD-014).
Record the GR-001 reason for exposing the VPN addresses, compensating controls, approver and review or expiry date.
Agree the maximum disruption, data loss, alert destination and named stop authority.
Stop on any unapproved network path, unexpected resource, confidential payload or unpriced dependency.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Gateway unhealthy | Resource Health and deployment history | Inspect the gateway |
| Lost or unexpected reachability | Peer tunnel status, route tables and test traffic | Isolate a path |
| Throughput drops | Gateway tunnel metrics and site counters | Isolate a path |

## Inspect the gateway

Use these checks after creation or a configuration alert.

1. Read back VpnGw2AZ, Generation2, RouteBased, two active configurations, and disabled gateway BGP. Match the supplied addresses to the expected interfaces (HYC-STD-008).
2. Confirm both public IPs are static Standard with the required zone coverage. Check gateway support, subnet capacity, propagation and retirement notices before upgrades (HYC-STD-013).
3. Compare change history with the approved deployment. Confirm diagnostic delivery and a test alert at the monitored destination (HYC-STD-011, HYC-STD-012).
4. Stop here without two approved test paths. Record the peer, encryption, throughput and failover checks as outstanding.

## Isolate a path

On unexpected reachability, have the network owner contain the affected path and escalate immediately. Preserve the route history.
For throughput loss, inspect capacity and peer status before any test. Rehearse only with two healthy tunnels on the authorised and funded lab connection.

1. Verify the redundancy target and size each surviving path for aggregate demand. Compare measured throughput with the approved minimum (HYC-STD-007, HYC-STD-009).
2. Confirm negotiated encryption on every segment. Inspect secret-store references and key rotation dates without collecting keys (HYC-STD-005, HYC-STD-006).
3. Compare effective forward and return paths for every approved prefix. Refuse any unapproved prefix or forbidden flow. Inspect backup preference only for a separate backup transport (HYC-STD-003).
4. Ask the site owner to isolate one lab tunnel. Time recovery from both ends. Restore it and check failback before testing the other (HYC-STD-010).
5. Stop if traffic escapes the test boundary or misses its target. Compare gateway hours, addresses, transfer and external charges with the approved budget (HYC-STD-015).

## Rollback

1. Restore the last peer and routing configuration through its owner. Compare route counts and rerun permitted and denied flows in both directions.
2. Remove only the test gateway after all dependencies are detached. Verify the supplied IPs and subnet remain. Never remove a provider circuit.

## Not covered

The carrier owns circuit availability. The site owner must test real throughput, encryption and loss of a second transport separately.

## Evidence to keep

Keep redacted gateway settings, route differences, tunnel timings and the traffic matrix in a restricted evidence store.
Record UTC start and finish, expected and observed outcomes, alert receipt, cleanup and final costs.
Remove identifiers, user data, credentials, plans and state from the review copy.
