---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Evaluate one policy in audit mode before enforcement

The governance service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/governance/policy-standard.md) and [standard](../standards/azure-policy.md) before changing the service.

## Irreversible actions

**Changing an effect can affect every descendant. Keep the previous definition version and scope available for review.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Governance service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Governance owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The audit assignment performs no remediation. If the design changes, reassess POL-STD-002 before proceeding.

Record inherited assignments, exclusions, parameters and the owner of each time-limited exemption. Inspect both in-scope and excluded resources.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a surprising result inspect parameter overrides, overlapping assignments, exemption expiry and evaluation freshness.
3. Compare a known matching fixture with a non-matching fixture. Check the evaluated scope, reason and timestamp against the expected result.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Submit the previous assignment version for review. Verify the next evaluation and separately reconcile any resources changed by earlier remediation.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm evaluation support and the cost of any proposed remediation with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| POL-STD-001 | Always | Inspect direct and inherited role assignments and denied operator tests. |
| POL-STD-003 | Always | Inspect parameter content, provider encryption assurance and export storage protection. |
| POL-STD-004 | Always | Inspect representative deployment and recovery tests before enforcing at broader scopes. |
| POL-STD-005 | Always | Inspect source versions, scope inventory and tested restoration of a prior configuration. |
| POL-STD-006 | Always | Inspect evaluation timestamps, noncompliance reports and expiry alert delivery. |
| POL-STD-007 | Always | Inspect exemption scope, justification, owner, expiry and review records. |
| POL-STD-008 | Always | Inspect definition inventory and current alias or provider support. |
| POL-STD-009 | Always | Inspect representative compliant and noncompliant tests, evaluation timing and scope review. |
| POL-STD-010 | Always | Inspect tested remediation plan, affected inventory and rollback procedure. |
| POL-STD-011 | Always | Inspect cost assessment, affected scopes and accountable budget owners. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The policy rule determines resources evaluated within assignment scope](https://learn.microsoft.com/en-us/azure/governance/policy/overview).
