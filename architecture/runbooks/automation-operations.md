---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Keep private operational jobs on a hybrid worker

The management service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/management/automation-standard.md) and [standard](../standards/automation.md) before changing the service.

## Irreversible actions

**Retrying a partially completed job can repeat a business action. Save the job identifier and last durable checkpoint.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Management service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Job owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Review worker reachability, managed identity scope, signed dependencies and the schedule owner. Exclude cloud jobs from the private path.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When jobs queue, compare the last worker heartbeat, dispatch target, identity token errors and worker reachability. Hold overlapping schedules.
3. Run a read-only probe on the intended worker. Check worker identity, denied access to an unrelated target and central job output.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the previous published job and worker assignment. Reconcile partial work before restarting from the saved checkpoint.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm worker uptime, execution minutes and output retention with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| AA-STD-001 | A runbook needs private endpoint access. | Run a representative job from the selected worker and verify DNS and target connectivity. |
| AA-STD-002 | All required execution and trigger paths support private-only access. | Read actual public access and test the private job, trigger and DNS paths. |
| AA-STD-003 | No required feature depends on local authentication. | Read disableLocalAuth as true and test every required trigger and job path. |
| AA-STD-004 | Always | Inspect identity and actual target roles and test denial of out-of-scope actions. |
| AA-STD-005 | Always | Review account access, execution roles and identity assignments. |
| AA-STD-006 | Before enabling a webhook | Inspect approved storage, expiry and secret-free deployment outputs and logs. The supplied profile cannot establish a compatible webhook path. Require a separate design under AA-STD-003 before use. Treat the webhook URL as a secret. Check expiry, rotation and absence from logs. |
| AA-STD-007 | Always | Inspect a representative job and state handling for secrets. |
| AA-STD-008 | Always | Measure queue, execution time and worker failure under representative demand. |
| AA-STD-009 | Always | Rebuild in isolation, restore triggers disabled and test a representative job. |
| AA-STD-010 | Always | Run an approved failing test and verify job status, diagnostics and alerts. |
| AA-STD-011 | Always | Compare expected schedules with observed runs and exercise a missing-job alarm. |
| AA-STD-012 | Hybrid workers are deployed. | Inspect patching, access, protection and effective runbook privileges. |
| AA-STD-013 | Always | Inspect the installed worker platform and host support. |
| AA-STD-014 | Always | Record runtime support and test imports, execution and trigger payloads. |
| AA-STD-015 | Always | Match deployed version to a reviewed change and tested release record. |
| AA-STD-016 | Always | Exercise interruption, retry and repeated runs against isolated test resources. |
| AA-STD-017 | Always | Compare job minutes, worker utilisation and monitoring charges with the estimate. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Private Link does not support cloud jobs](https://learn.microsoft.com/en-us/azure/automation/how-to/private-link-security).
