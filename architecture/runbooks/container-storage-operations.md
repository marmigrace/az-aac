---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Use node-local scratch space for restartable pods

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/containerstorage-standard.md) and [standard](../standards/container-storage.md) before changing the service.

## Irreversible actions

**A stopped or replaced node can lose local data. Reject workloads whose only durable copy is on that node.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Cluster owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The target is disposable local storage, without a SAN or retained claim. If the design changes, reassess ACST-STD-003, ACST-STD-004, ACST-STD-005, ACST-STD-007, ACST-STD-009, ACST-STD-010 before proceeding.

Confirm cluster support, approved update behaviour, node storage and a separately reviewed storage class. Installing the extension alone creates no workload volume.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a pending claim inspect storage class, driver readiness, scheduling constraints and available node devices. Keep failed job identifiers.
3. Run a disposable job with a checkpoint outside the node. Recreate a test pod on another node and verify it resumes from that checkpoint.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Reschedule on a healthy node, recreate the scratch volume and replay from the external checkpoint. Compare final output with the original job manifest.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm NVMe-capable nodes, warm spare capacity and checkpoint storage with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ACST-STD-001 | The application holds data it cannot rebuild. | Restore a separate copy to a clean cluster. Compare application records and elapsed time with the agreed recovery targets. |
| ACST-STD-002 | The workload requests local NVMe storage. | In a test pool, replace the node and demonstrate reconstruction or failover from an independent replica. |
| ACST-STD-006 | Always | Submit allowed and disallowed test claims in each tenant namespace. Confirm only the approved class binds. |
| ACST-STD-008 | Always | Match node disk or SAN encryption evidence to the data classification. Test key recovery where the workload supplies keys. |
| ACST-STD-011 | Always | Keep the tested version pair, mount results, data comparison and recovery procedure with the change. |
| ACST-STD-012 | Always | Use a test claim with no matching capacity and confirm the alert identifies its namespace and storage class. |
| ACST-STD-013 | Defender supports the hosting configuration. | Confirm plan coverage and healthy runtime protection for the relevant node pools under AKS-STD-011. |
| ACST-STD-014 | Always | Compare measured throughput, latency and cost at peak load with the agreed target. |
| ACST-STD-015 | Always | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Local NVMe data is lost on virtual machine stop or deallocation](https://learn.microsoft.com/en-us/azure/storage/container-storage/use-container-storage-with-local-disk).
