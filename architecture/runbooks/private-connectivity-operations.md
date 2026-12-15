---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Trace a private endpoint through both DNS paths

The networking service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/networking/privatelink-standard.md) and [standard](../standards/private-connectivity.md) before changing the service.

## Irreversible actions

**Removing a shared zone link or record can interrupt other consumers. Save the record owners and original resolution results.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Networking service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Client network representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Record the service name, expected private result, zone owner, approval state, on-premises forwarding path and any shared record sets.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a name failure trace the resolver chain, zone links and record ownership. For a connection failure inspect endpoint approval and target access logs.
3. Query the normal service name from the spoke and a connected network. Test a permitted operation and a denied public path separately.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the previous forwarding rule or zone link through its owner. Check other consumers before changing any records or retiring the endpoint.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm endpoint hours, processed data and resolver capacity with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| PSC-STD-001 | Always | Record target, region, subscription, subnet and required service names. |
| PSC-STD-002 | Always | Inspect connection status and the service owner's approval record. |
| PSC-STD-003 | The target has configurable public access. | Inspect service-specific public access settings and test access from an untrusted network. |
| PSC-STD-004 | Always | Record DNS answers from Azure, peered and on-premises clients as applicable. |
| PSC-STD-005 | The service supports zone groups and the DNS owner approves their lifecycle. | Inspect the zone group and record ownership against the DNS design. |
| PSC-STD-006 | The path relies on NSG or route-table enforcement. | Inspect policy mode and routes, then run positive and negative tests. |
| PSC-STD-007 | Always | Review endpoint, zone, link and resolver permissions at actual scopes. |
| PSC-STD-008 | Always | An authorised caller succeeds and an unauthorised identity is denied from the same network. |
| PSC-STD-009 | Always | Test the protocol against the target standard or documented GR-002 exception. |
| PSC-STD-010 | Always | Document redundancy, regional dependencies and failure scenarios. |
| PSC-STD-011 | Always | Restore reviewed configuration, resolve the name and test service access and public denial. |
| PSC-STD-012 | Always | Demonstrate alerting for connection-state change and failed resolution. |
| PSC-STD-013 | Always | Demonstrate detection and investigation of a test change. |
| PSC-STD-014 | Always | Record current target, region, DNS and provider compatibility. |
| PSC-STD-015 | Always | Review affected names, owners and restoration steps, then test resolution. |
| PSC-STD-016 | Always | Reconcile endpoint inventory, queries and allocation with the cost model. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Private endpoints do not necessarily restrict public access](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview).
