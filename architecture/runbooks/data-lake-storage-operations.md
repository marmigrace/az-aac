---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Separate directory access from storage account access

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/datalake-standard.md) and [standard](../standards/data-lake-storage.md) before changing the service.

## Irreversible actions

**Do not rely on soft delete for overwritten content. Preserve an independent immutable input and a partition manifest before any rewrite.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Ingestion identity representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The account starts with a hierarchical namespace. If the design changes, reassess ADLS-STD-018 before proceeding.

Check path traversal, role assignments and both DNS paths. Resolve the Blob versioning conflict in BLOB-STD-010 before admitting data.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When reads fail, compare DFS and Blob resolution, directory traversal permissions, role scope and the latest committed manifest.
3. Write a synthetic partition, test list and read separately, then deny access to a sibling directory. Verify an overwrite can be reconstructed.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Replay trusted input into an isolated directory. Reconcile row counts, checksums and permissions before changing the published path.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm retained datasets, small file operations and duplicate partitions with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ADLS-STD-001 | Always | Resolve both service names privately. Test a directory operation and a blob read from each permitted network. |
| ADLS-STD-002 | Always | Inspect the access setting. Confirm that an external connection fails while a private client succeeds. |
| ADLS-STD-003 | Always | Inspect inherited data roles and conditions. Test an authorised path and a denied sibling path under the same identity. |
| ADLS-STD-004 | Always | Test an Entra client and confirm a Shared Key request fails. |
| ADLS-STD-005 | Always | Check the account setting and confirm an anonymous read of a known object fails. |
| ADLS-STD-006 | Always | Check secure transfer is required. Confirm an unencrypted request fails. |
| ADLS-STD-007 | Always | Inspect the effective minimum. Test an older client is refused. |
| ADLS-STD-008 | Always | Check the deployed redundancy mode protects data across zones in the primary region. |
| ADLS-STD-009 | Always | Check the approved standards decision and a successful overwrite recovery exercise. Keep adoption blocked if either is absent. |
| ADLS-STD-010 | Always | Restore an earlier file into an isolated path. Compare data, ownership and effective permissions with the recovery record. |
| ADLS-STD-011 | Always | Check the configured retention and a successful test container restore. |
| ADLS-STD-012 | Always | Check retention and restore a test directory within the window. |
| ADLS-STD-013 | Always | Inspect the effective CanNotDelete lock. Check separate protection for data operations. |
| ADLS-STD-014 | Always | Trace a test delete to the destination and its alert recipient. |
| ADLS-STD-015 | Always | Check the account setting and verify the selected backup method still operates. |
| ADLS-STD-016 | The account hosts production lake data. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. |
| ADLS-STD-017 | Always | Check the pipeline inventory and a write test for every file type. |
| ADLS-STD-019 | Adoption has cleared the BLOB-STD-010 decision and recovery gate. | Check the account setting and a directory rename test. |
| ADLS-STD-020 | Always | Compare query time, request count and cost before and after compaction. |
| ADLS-STD-021 | Always | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Blob versioning excludes storage accounts with a hierarchical namespace](https://learn.microsoft.com/en-us/azure/storage/blobs/versioning-overview).
