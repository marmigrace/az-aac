---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Run a private event handler on Flex Consumption

The compute service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/compute/functions-standard.md) and [standard](../standards/functions.md) before changing the service.

## Irreversible actions

**Moving triggers without checkpoints can skip or duplicate work. Preserve the last processed sequence and disable overlapping consumers.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Compute service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Event source representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

This profile uses Flex Consumption with a separately supplied private endpoint. If the design changes, reassess FUNC-STD-003, FUNC-STD-013 before proceeding.

Confirm private endpoint and storage resolution from the runtime and deployment path. Set concurrency from downstream capacity and verify idempotency keys.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For rising event age compare trigger failures, storage access, retry counts and downstream throttling. Pause delivery before replaying events.
3. Submit a synthetic event twice. Verify one business change, a durable checkpoint and refusal of a write outside the permitted store.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the previous deployment package and trigger configuration. Resume from the verified checkpoint and reconcile duplicate keys before increasing concurrency.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm execution memory, active instances, retries and storage calls with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| FUNC-STD-001 | A stateful trigger moves to another host. | Reconcile published and committed events across a test cutover, including any backlog. |
| FUNC-STD-002 | The hosting plan supports private endpoints. | Verify private name resolution and confirm public access is disabled on the app. |
| FUNC-STD-004 | Always | Show a cold start reads host storage and processes a test input over approved paths. |
| FUNC-STD-005 | The extension and target support identity-based connections. | Confirm the app accesses only the assigned source or destination without a stored key. |
| FUNC-STD-006 | An endpoint accepts requests for protected operations. | Reject missing, expired and wrong-audience credentials while accepting the authorised caller. |
| FUNC-STD-007 | Always | Check encrypted web access and confirm connections below the approved minimum fail on each dependency. |
| FUNC-STD-008 | The trigger or upstream publisher retries failed events. | Induce an outage and confirm the retry count or duration stays within [adopter input, retry budget]. |
| FUNC-STD-009 | A trigger can deliver the same event again. | Verify the second execution recognises the completed operation and creates no duplicate outcome. |
| FUNC-STD-010 | Always | At [adopter input, peak event rate], compare concurrency and backlog age with the destination limits. |
| FUNC-STD-011 | The source delivers asynchronous work. | Recover a failed test input from its error channel and reconcile the final business outcome. |
| FUNC-STD-012 | Always | Stop a test listener and verify an alert reaches the owner within [adopter input, processing delay limit]. |
| FUNC-STD-014 | Always | Trace a test destination change to the responsible identity and a security notification. |
| FUNC-STD-015 | Always | Compare the deployed host, worker and extensions with their current support matrices. |
| FUNC-STD-016 | The app is new and needs serverless hosting. | Check region, trigger, operating system and networking support against the app requirements. |
| FUNC-STD-017 | The app uses Flex Consumption. | Restore the last known package and configuration in a rehearsal and verify trigger processing resumes. |
| FUNC-STD-018 | The resource supports tags. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. |
| FUNC-STD-019 | Always | Compare billed usage with completions, failures and retries for the same period. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Flex Consumption does not provide deployment slots](https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan).
