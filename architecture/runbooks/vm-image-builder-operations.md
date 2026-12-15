---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Produce a candidate image without promoting it

The compute service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/compute/imagebuilder-standard.md) and [standard](../standards/vm-image-builder.md) before changing the service.

## Irreversible actions

**Publishing over a trusted image can affect future machines. Preserve the last accepted version and restrict access to staging artefacts.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Compute service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Image publisher representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Verify the exact source version, staging permissions, two subnet roles, output definition and candidate naming. Exclude secrets from build steps.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a failed build inspect the failed step, subnet reachability and gallery write permission. Retain sanitised logs before staging cleanup.
3. Under separate build authority, boot a disposable VM from the candidate and compare package inventory, startup health and image provenance with the approved manifest.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Quarantine the candidate and point new deployments to the last approved image. Rebuild from the pinned source before proposing another promotion.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm build VM time, staging disks and retained image versions with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| VMIB-STD-001 | Always | Review inherited and direct role assignments and verify an ordinary image consumer cannot change the staging group. |
| VMIB-STD-002 | Always | Check the build can write only to the test gallery and cannot publish to the release gallery. |
| VMIB-STD-003 | Always | Scan template inputs, artefact addresses, logs and the final image. Verify runtime retrieval uses a scoped identity. |
| VMIB-STD-004 | Always | Inspect both subnet assignments. Confirm required build traffic passes and unapproved outbound destinations fail. |
| VMIB-STD-005 | Always | Inspect download and publication endpoints and verify clients reject invalid certificates and unencrypted transfers. |
| VMIB-STD-006 | Always | Match the build record to an exact image version, template revision, script hashes and package manifest. |
| VMIB-STD-007 | Always | Match the scan report to the candidate version and test that a failed result prevents release. |
| VMIB-STD-008 | Always | Launch a disposable VM from the exact candidate. Verify boot, required agents and workload checks pass. |
| VMIB-STD-009 | Always | Check the release record links the tested source version to the exact gallery version consumers can read. |
| VMIB-STD-010 | Always | Test a deployment from a healthy approved replica in each required location while the build pipeline is unavailable. |
| VMIB-STD-011 | Always | Deploy the previous version in isolation and check compatibility with the supported consumer configuration. |
| VMIB-STD-012 | Always | Check an injected failure reaches the owner with the template revision, stage and target. |
| VMIB-STD-013 | Always | Compare release dates and patch evidence with the affected version inventory. Confirm consumers moved to the patched release. |
| VMIB-STD-014 | Always | Compare billed time, staging inventory and failed runs. Confirm cleanup excludes live builds and retained outputs. |
| VMIB-STD-015 | Always | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The staging resource group requires narrowly scoped access](https://learn.microsoft.com/en-us/azure/virtual-machines/image-builder-best-practices).
