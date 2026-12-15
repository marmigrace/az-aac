---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Roll out an application setting under a versioned label

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/appconfiguration-standard.md) and [standard](../standards/app-configuration.md) before changing the service.

## Irreversible actions

**Disabling key authentication deletes access keys. Move consumers to identity access and test recovery before retiring the key path.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Release operator representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm the retention decision, endpoint resolution, identity grants and a last known good configuration. Keep secret values outside the store.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For inconsistent values compare selected label, revision, refresh interval and cached value on one affected and one healthy instance.
3. Publish a synthetic label to a canary. Confirm refresh, denial of runtime writes and safe client behaviour while the test store is unreachable.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Select the previous labelled set and refresh a canary first. Compare the effective configuration and error rate before expanding rollback.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm request rate, store tier and retained revisions with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| APPCFG-STD-001 | The selected tier supports soft delete. | Compare the deployed period with [adopter input, approved retention period] before onboarding applications. |
| APPCFG-STD-002 | The selected tier supports purge protection. | Check the agreed retention and verify purge protection is on. |
| APPCFG-STD-003 | The tier supports private endpoints. | Confirm the store resolves privately and test both a runtime refresh and a release from approved networks. |
| APPCFG-STD-004 | The store offers this control. | Check the setting is off and an authenticated request from outside the permitted network fails. |
| APPCFG-STD-005 | The workload only reads configuration. | Verify refresh succeeds and an attempted write fails under the application identity. |
| APPCFG-STD-006 | Always | Confirm no key usage over [adopter input, observation window], then verify identity access works with keys disabled. |
| APPCFG-STD-007 | A setting needs a secret. | Check settings contain references only and verify the application identity resolves each authorised secret. |
| APPCFG-STD-008 | Always | Verify both deployment and runtime clients reject invalid certificates and insecure transport. |
| APPCFG-STD-009 | The store uses a customer-managed key. | Verify the store identity can use the next key and read a protected value after rotation. |
| APPCFG-STD-010 | Always | Test startup and refresh during disconnection and verify the approved fallback or safe stop for each critical setting. |
| APPCFG-STD-011 | Always | Rebuild roles, identities, private connectivity and subscriptions as applicable, then test a real client refresh. |
| APPCFG-STD-012 | Always | Simulate a failed refresh and verify notification before [adopter input, maximum configuration age]. |
| APPCFG-STD-013 | Always | Trace an unplanned test change to the affected key, actor and security responder without logging its value. |
| APPCFG-STD-014 | Always | Compare each pinned interface with the published lifecycle and record a migration date for retiring versions. |
| APPCFG-STD-015 | The import uses strict mode. | Compare every existing key and label with the input file and obtain approval for each removal. |
| APPCFG-STD-016 | Always | Revert to a known snapshot or controlled export in a rehearsal and verify the expected client behaviour. |
| APPCFG-STD-017 | Always | Trigger a representative restart and confirm request volume and throttling stay within [adopter input, service limits]. |
| APPCFG-STD-018 | The resource supports tags. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. |
| APPCFG-STD-019 | Always | Compare observed requests, replica usage and storage with the chosen tier and [adopter input, freshness target]. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The soft-delete period cannot be changed after creation](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-soft-delete).
