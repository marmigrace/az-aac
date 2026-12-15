---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Onboard one existing server to Azure Arc

The compute service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/compute/arcservers-standard.md) and [standard](../standards/arc-enabled-servers.md) before changing the service.

## Irreversible actions

**Reusing a registered image can confuse two machines in inventory. Preserve the host identity and recovery access before reconnecting.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Compute service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Host operator representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Verify proxy destinations, host ownership, existing registration and the required agent mode. Approve extension permissions separately.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When a heartbeat disappears, verify local service health, clock, outbound connectivity and duplicate machine identities. Check application health separately.
3. Compare the agent heartbeat and inventory with the actual machine. Confirm the onboarding principal cannot administer unrelated machines.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the supported agent configuration through the host operator. Reconcile the existing resource identity before authorising any new registration.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm optional extensions, security plans and ingested logs with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ARCS-STD-001 | The organisation creates reusable images. | Check two test deployments from the image receive distinct resource identities only after individual onboarding. |
| ARCS-STD-002 | Always | Compare host support, target subscription, location and data flows with approved residency and service requirements. |
| ARCS-STD-003 | Always | Check name resolution from each connected site. Test Arc traffic separately from Entra ID and Azure Resource Manager access. |
| ARCS-STD-004 | Always | Test registration, token renewal and approved extensions through the chosen routes. Verify unrelated destinations fail. |
| ARCS-STD-005 | Always | Compare effective rights with the Azure Connected Machine Onboarding role at the intended scope. Check expiry and revocation. |
| ARCS-STD-006 | Always | Review token access groups and role assignments. Verify an unapproved local account cannot retrieve a token. |
| ARCS-STD-007 | Always | Check certificate validation and negotiated transport protection from the host through its configured egress path. |
| ARCS-STD-008 | The server uses full agent mode. | Compare installed extensions with the local list and verify a disallowed test extension is refused. |
| ARCS-STD-009 | The server needs monitoring only and the managed extension list covers its requirements. | Inspect the managed extension list and confirm remote connectivity is disabled. |
| ARCS-STD-010 | The server configuration supports Defender for Servers. | Compare covered machines with the Arc inventory and confirm protection status reaches the security operator. |
| ARCS-STD-011 | Always | During a simulated disconnection, verify an authorised operator can still administer the machine through the approved local path. |
| ARCS-STD-012 | Always | Restore a test server from its host backup. Verify unique registration, intended grants, extension state and monitoring. |
| ARCS-STD-013 | Always | Confirm a controlled interruption produces an alert with the server, last contact and responsible operator. |
| ARCS-STD-014 | Always | Check support dates and pilot results for connectivity, extension operation and recovery before rollout. |
| ARCS-STD-015 | Always | Compare measured host overhead and projected charges with approved limits for the server group. |
| ARCS-STD-016 | Always | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Cloning a connected image duplicates the Azure machine identity](https://learn.microsoft.com/en-us/azure/azure-arc/servers/agent-overview).
