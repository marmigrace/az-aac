---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Administer a VM through a private Bastion host

The networking service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/networking/bastion-standard.md) and [standard](../standards/bastion.md) before changing the service.

## Irreversible actions

**Removing the old management route before testing guest sign-in can lock out operators.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Networking service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Admin workstation representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The proposed host is new and private-only. If the design changes, reassess BAS-STD-006, BAS-STD-015 before proceeding.

Confirm private reachability from the workstation, subnet size, permitted management traffic and a separately tested recovery route.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If a tunnel opens but guest sign-in fails, check guest logs and the target rule. If it never opens, examine host state and workstation routing.
3. Open a native client session to a test VM. Repeat with a user who lacks guest access and confirm the guest refuses the connection.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Retain the independent administration route, restore the previous host or routing configuration and repeat both user tests. Never publish the guest to recover access.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm host hours, scale units and transfer with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| BAS-STD-001 | Always | Inspect subnet name, network, resource group and dedicated use. |
| BAS-STD-002 | Always | Inspect the prefix before deployment. |
| BAS-STD-003 | Always | Compare effective rules with current service requirements and exercise a fresh session. |
| BAS-STD-004 | Always | Test Bastion access and confirm unauthorised direct SSH or RDP connections fail. |
| BAS-STD-005 | Private-only supports the required workflow. | Record private client routing, Premium SKU, supported client method and session test. |
| BAS-STD-007 | Always | Review direct and inherited host, VM and guest roles and test denied access. |
| BAS-STD-008 | Always | Inspect activation, expiry and inherited assignments. |
| BAS-STD-009 | Always | Test selected client and target transport, certificate trust and permitted protocol. |
| BAS-STD-010 | Always | Record feature support, regional zone options and session load tests. |
| BAS-STD-011 | Always | Record a host outage exercise and evidence of restricted alternative or restored access. |
| BAS-STD-012 | Always | Verify a session and host configuration change produce usable records. |
| BAS-STD-013 | Recording is required. | Retrieve a recording using the exact client, authentication and storage configuration or record an approved alternative. |
| BAS-STD-014 | Always | Record feature compatibility, regional support and migration conditions. |
| BAS-STD-016 | Always | Compare SKU, host hours, recording storage and shared failure domains. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[A new dedicated Bastion subnet requires /26 or larger](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings).
