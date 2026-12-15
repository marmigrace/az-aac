---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Register an internal API before publishing its contract

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/apicenter-standard.md) and [standard](../standards/api-center.md) before changing the service.

## Irreversible actions

**Removing a source can remove synchronised definitions. Export the authoritative contract and version history before disconnecting it.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| API publisher representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm the service tier and upgrade path, schema ownership and redaction rules. Retain the original definition before linking a synchronisation source.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a missing version compare the source definition, synchronisation status, catalogue scope and reader permissions with the last export.
3. Verify the selected tier and restrict inventory access. Register one sanitised definition, find it by version as a reader and verify an unauthorised user cannot publish a replacement.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the approved definition to a separate test inventory. Compare the contract hash and metadata before correcting the active catalogue.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm service tier, additional inventories and automation with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| APIC-STD-001 | A linked API Management source will be removed. | Compare the export or upstream copy with every required version, environment and deployment before unlinking. |
| APIC-STD-002 | Always | Test access from permitted and excluded networks and retain the GR-001 decision for any unsupported private path. |
| APIC-STD-003 | The portal contains non-public metadata. | Check anonymous access is off and verify an unauthorised user cannot see a protected entry. |
| APIC-STD-004 | Always | Use a reader account to view an authorised entry and verify a modification is denied. |
| APIC-STD-005 | The catalogue lists protected interfaces. | Confirm a reader without runtime credentials cannot invoke a protected operation. |
| APIC-STD-006 | Always | Verify the approved transport baseline for both portal traffic and automated exports. |
| APIC-STD-007 | Always | Confirm the deployed plan and supported service operations meet [adopter input, availability target]. |
| APIC-STD-008 | Always | Disable catalogue connectivity in a rehearsal and confirm existing clients can still call the gateway. |
| APIC-STD-009 | Always | Recreate service access, restore manual entries and compare synchronised entries with their original sources. |
| APIC-STD-010 | A linked source populates the catalogue. | Update an upstream test definition and check that a missed refresh triggers an alert within [adopter input, freshness limit]. |
| APIC-STD-011 | Always | Submit a synthetic secret through each intake path and verify it never reaches the portal. |
| APIC-STD-012 | Always | Sample both manual and synchronised entries for a current publisher, status and retirement decision. |
| APIC-STD-013 | Always | Trace the displayed version to its approved upstream revision or manual publication record. |
| APIC-STD-014 | Always | Check search latency and import capacity against [adopter input, catalogue targets] with representative metadata. |
| APIC-STD-015 | The resource supports tags. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. |
| APIC-STD-016 | Always | Compare the isolation requirement and usage with the cost of another instance. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Removing the integration deletes synchronised APIs](https://learn.microsoft.com/en-us/azure/api-center/synchronize-api-management-apis).
