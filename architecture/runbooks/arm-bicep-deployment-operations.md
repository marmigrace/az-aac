---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Review an incremental template change for one group

The management service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/management/deployment-standard.md) and [standard](../standards/arm-bicep-deployment.md) before changing the service.

## Irreversible actions

**A template rollback can overwrite current settings. Resource removal and stack detachment need separate decisions.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Management service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Release owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The example uses an incremental deployment outside a deployment stack. If the design changes, reassess TD-STD-002, TD-STD-009 before proceeding.

Compile the exact source, verify dependency provenance and compare a separately authorised what-if result with the owned resource inventory.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If deployment fails, inspect deployment operations by correlation ID and compare each completed write with the baseline. Do not replay blindly.
3. Compare compiled parameters and outputs with the approved change. Reject unexpected replacements, deletes and resources managed by another tool.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Prepare a corrective change for only the affected resources. Review the new difference and verify dependent services before closing the deployment.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm resources created, build time and retained artefacts with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| TD-STD-001 | Always | Inspect deployment role grants and test denied out-of-scope operations. |
| TD-STD-003 | Always | Inspect secure parameter references and scan source, outputs and deployment records. |
| TD-STD-004 | Always | Inspect source version, recoverable parameters and tested redeployment procedure. |
| TD-STD-005 | Always | Inspect activity and deployment logs and verify alert delivery. |
| TD-STD-006 | Always | Inspect source integrity checks and reviewed security findings. |
| TD-STD-007 | Always | Inspect ownership inventory and deployment state boundaries. |
| TD-STD-008 | Always | Check subscription assignments and unassigned management group definitions. Verify exports before retirement and test the replacement permissions for each lock. |
| TD-STD-010 | Always | Inspect reviewed preview, known limitations and explicit deletion approvals. |
| TD-STD-011 | For ordinary ARM template deployments, excluding deployment stacks. | Inspect deployment mode in approved pipeline configuration. |
| TD-STD-012 | Always | Inspect deployed resource tags, approved estimates and billing allocation. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[DetachAll detaches managed resources and groups](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks).
