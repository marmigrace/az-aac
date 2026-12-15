---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Route security alerts for a scoped subscription

The security service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/security/defender-standard.md) and [standard](../standards/defender-for-cloud.md) before changing the service.

## Irreversible actions

**A plan change can alter costs and collection coverage. Retain the original selections and alert routing evidence.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Security service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Subscription owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Check inherited settings, eligible resources, agent prerequisites, collection region and forecast charges. Keep unrelated plans unchanged.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For missing alerts compare resource scope, plan state, connector filters and queue ingestion. Keep an analyst watching the source during repair.
3. Use an authorised sample alert and follow its identifier to the incident queue. Confirm the duty analyst can acknowledge it.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Reinstate the last approved routing configuration and replay a sample. Ask the security owner to reconcile uncovered resources before changing plan state.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm eligible resource count, chargeable plans and event ingestion with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| CSP-STD-001 | Always | Inspect collector and destination connectivity, exceptions and representative path tests. |
| CSP-STD-002 | Always | Review direct and inherited administration, security reader and remediation roles. |
| CSP-STD-003 | Always | Review actions and scope and test a denied out-of-scope operation. |
| CSP-STD-004 | Findings or alerts are exported. | Verify transport, storage encryption and scoped destination access. |
| CSP-STD-005 | Always | Record delivery failure detection, alternative routing and measured recovery. |
| CSP-STD-006 | Always | Recover reviewed configuration and verify coverage and sample alert delivery. |
| CSP-STD-007 | Always | Compare subscriptions, resource types, assessment freshness and exclusions. |
| CSP-STD-008 | Always | Record sample alert arrival at the accountable incident queue. |
| CSP-STD-009 | Always | Inspect effective assessment and approved exclusions. |
| CSP-STD-010 | Always | Review each workload and plan capability against effective coverage or approved exceptions. |
| CSP-STD-011 | Always | Inspect severity, target response, remediation and approved risk disposition. |
| CSP-STD-012 | Always | Record supported workload, region, feature and affected coverage. |
| CSP-STD-013 | Always | Inspect approval, expiry and post-change coverage checks. |
| CSP-STD-014 | Always | Review plan, usage limits, charge triggers including Storage malware scanning and budget owner. |
| CSP-STD-015 | Always | Compare billed usage, asset inventory and selected plans. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Defender for Cloud includes foundational CSPM capabilities](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription).
