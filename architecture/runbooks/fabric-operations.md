---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Separate Fabric workspace publishing from consumption

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/fabric-standard.md) and [standard](../standards/fabric.md) before changing the service.

## Irreversible actions

**Removing a workspace can break reports and dependent shortcuts. Preserve definitions and reconcile recoverability for every critical item first.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Data publisher representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm tenant settings, storage location, capacity assignment and item-specific rollback support. Inventory shortcuts to externally owned data.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For stale reports trace the source refresh, pipeline status, semantic model refresh and capacity pressure before changing permissions.
3. Publish a sample report, verify refresh time and row totals, then confirm a restricted reader cannot see another audience's data.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the previous item definitions into a test workspace. Refresh from trusted inputs and reconcile report totals before promoting the repaired version.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm capacity utilisation, concurrency and retained data with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| FAB-STD-001 | Always | Inspect tenant and workspace settings, supported item types and client tests. |
| FAB-STD-002 | Always | Review supported outbound controls and attempt denied transfers. |
| FAB-STD-003 | Always | Inspect workspace ownership, role assignments and cross-environment access tests. |
| FAB-STD-004 | Always | Inspect tenant settings and denied sharing tests. |
| FAB-STD-005 | Always | Inspect service assurance, source connection configuration and key requirements. |
| FAB-STD-006 | Always | Inspect capacity allocation, load tests and agreed continuity targets. |
| FAB-STD-007 | Always | Inspect item inventory, recovery methods and representative restore tests. |
| FAB-STD-008 | Always | Verify protected data copies, access and restoration evidence. |
| FAB-STD-009 | Always | Inspect audit access, capacity metrics and tested alerts. |
| FAB-STD-010 | Always | Inspect detection rules and response ownership. |
| FAB-STD-011 | Always | Inspect capability support record and owner-approved adoption decisions. |
| FAB-STD-012 | Always | Inspect representative test results and approved rollback or recovery plan. |
| FAB-STD-013 | Always | Inspect consumption reports, allocation rules and capacity reviews. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Fabric interactions are encrypted and use Entra ID](https://learn.microsoft.com/en-us/fabric/security/security-overview).
