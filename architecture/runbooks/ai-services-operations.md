---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Extract fields from a document over private access

The ai service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/ai/services-standard.md) and [standard](../standards/ai-services.md) before changing the service.

## Irreversible actions

**A model change can alter extracted values. Retain a labelled synthetic evaluation set and prevent unreviewed writes to business records.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| AI service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Intake service representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm the approved document class, model version, outbound access, input retention and the review threshold for each critical field.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a quality drop compare the model identifier, input format and per-field accuracy. Separate throttling from incorrect extraction.
3. Submit a synthetic form and compare required fields with labelled values. Confirm an unassigned identity is denied and uncertain fields reach review.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Hold automated writes and route affected forms to review. Restore the prior tested configuration where supported and reconcile documents by intake ID.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm analysed pages, retries and model selection with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| AIS-STD-001 | Always | Inspect account network settings and verify private DNS and denied public access. |
| AIS-STD-002 | Always | Inspect service-specific outbound capabilities and tested dependency paths. |
| AIS-STD-003 | Always | Inspect API authentication capability and approved identity request tests. |
| AIS-STD-004 | Always | Inspect account authentication settings and verify rejected key requests. |
| AIS-STD-005 | Always | Inspect processing, retention, transport and key custody evidence. |
| AIS-STD-006 | Always | Inspect quota and load tests and approved failover design. |
| AIS-STD-007 | Where custom models or persistent configuration are used. | Inspect supported export or retraining method and measured recovery. |
| AIS-STD-008 | Always | Inspect metrics, logs and alert delivery without exposing sensitive payloads. |
| AIS-STD-009 | Always | Inspect detection rules and tested alert ownership. |
| AIS-STD-010 | Always | Inspect inventory, support dates and migration plan. |
| AIS-STD-011 | Always | Inspect evaluation results and rollback or retraining evidence. |
| AIS-STD-012 | Always | Inspect account or API-level usage, allocation and budget reviews. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[A Document Intelligence resource and its operations stay in one region](https://learn.microsoft.com/azure/ai-services/document-intelligence/how-to-guides/disaster-recovery).
