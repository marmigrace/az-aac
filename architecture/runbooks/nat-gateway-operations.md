---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare a fixed outbound address for one subnet

The networking service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/networking/natgateway-standard.md) and [standard](../standards/nat-gateway.md) before changing the service.

## Irreversible actions

**Replacing the public address breaks external allowlists. Keep the previous address reserved through the rollback window.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Networking service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Approved subnet representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The profile starts with a new gateway. If the design changes, reassess NAT-STD-013 before proceeding.

Check the effective default route, target allowlist, region support and peak concurrent connections. A forced tunnel needs a different egress design.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. On outbound timeouts compare the effective route, connection volume and remote allowlist. Distinguish port pressure from a remote refusal.
3. From the associated test subnet, compare the source address at a permitted destination. Verify the separate filter blocks a disallowed destination.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the last approved subnet association and route, then reconnect clients. Verify the source at the destination before releasing any address.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm gateway hours, public address and traffic volume with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| NAT-STD-001 | Always | Inspect subnet associations against the approved egress topology. |
| NAT-STD-002 | Always | Inspect effective routes and observe source addresses from representative clients. |
| NAT-STD-003 | Always | Run permitted and denied destination tests through the actual filtering path. |
| NAT-STD-004 | Always | Compare public IP SKU and prefix support with the chosen region and gateway. |
| NAT-STD-005 | Always | Review role assignments on gateways, subnets, public IPs and routes. |
| NAT-STD-006 | Always | Confirm negotiated encryption or a documented GR-002 exception. |
| NAT-STD-007 | StandardV2 supports the required configuration. | Record region support, public IP compatibility and failure-domain design. |
| NAT-STD-008 | Always | Record concurrent connections, destination distribution, headroom and IP allocation. |
| NAT-STD-009 | Always | Confirm associations, allowlists, observed addresses and application reconnection. |
| NAT-STD-010 | Always | Verify supported metrics, connection demand, thresholds and tested alert delivery. |
| NAT-STD-011 | Always | Demonstrate detection and investigation of a configuration change. |
| NAT-STD-012 | Always | Record supported configuration and reviewed provider change plan. |
| NAT-STD-014 | Always | Compare measured connections, IP allocation and processed data with the estimate. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[A default UDR to an appliance or gateway overrides NAT internet connectivity](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview).
