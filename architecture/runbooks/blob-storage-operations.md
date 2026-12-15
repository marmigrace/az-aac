---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Recover one object without rolling back other writers

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/blob-standard.md) and [standard](../standards/blob-storage.md) before changing the service.

## Irreversible actions

**Replacing a current object can overwrite a later valid write. Preserve the current version and pause conflicting writers before any repair.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Private client representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm the object key, version identifier, legal holds, retention window and last correct checksum. Test access to the independent recovery copy.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a missing object distinguish the wrong account, a deleted container and a prior version. Compare storage audit records with the writer journal.
3. Recover a test version to a separate name. Compare content hash, metadata and reader access before changing the serving reference.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the chosen version under a new name, validate the hash and repoint the consumer with owner approval. Preserve newer writes for reconciliation.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm version growth, transactions, protection and access tier with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| BLOB-STD-001 | Always | Require disabled public access and an approved endpoint. Resolve the service name to the private address from the client. |
| BLOB-STD-002 | Always | Reject anonymous and key-based requests. Verify identity-based reads. |
| BLOB-STD-003 | Always | Check HTTPS enforcement and minimum TLS 1.2. Reject a lower test version. |
| BLOB-STD-004 | Always | Require ZRS or GZRS under the standard. This example selects ZRS. |
| BLOB-STD-005 | Always | Read both deletion windows and recover a test object and container. Require at least seven days each. |
| BLOB-STD-006 | Always | Verify a CanNotDelete lock on the account without attempting deletion. |
| BLOB-STD-007 | Always | Verify the Blob diagnostic destination and locate a recent test read in the receiving log. |
| BLOB-STD-008 | Always | Require non-blank `cost_centre`, `owner`, `environment` and `data_classification` on the account. |
| BLOB-STD-009 | Always | Confirm cross-tenant replication is disallowed. |
| BLOB-STD-010 | Always | Confirm versioning is enabled and a lifecycle rule deletes old versions after the recovery window. |
| BLOB-STD-011 | Always | Check the effective Defender for Storage plan and verify the alert route. |
| BLOB-STD-016 | Always | Verify alert rules on the Transactions (throttling), Availability and Egress metrics, each routed to a monitored action group. You choose the thresholds. |
| BLOB-STD-018 | The account issues shared access signatures | Verify a SAS expiration period is set and the expiration action is block, not log. |
| BLOB-STD-019 | The data cannot be rebuilt from another source | Verify a backup instance in a Backup vault protects the account and a restore to another account has been tested. |
| BLOB-STD-020 | A legal or regulatory rule requires unaltered data | Verify a time-based retention policy or legal hold covers the data. A regulated policy must be locked, and a locked policy cannot be removed. |
| BLOB-STD-021 | The organisation requires its own encryption key | Verify the account uses a Key Vault key and the vault has soft delete and purge protection on. |
| BLOB-STD-022 | No hierarchical namespace, and object-level overwrite or corruption is a risk | Verify point-in-time restore is on with your restore window. The module does not enable it. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Microsoft lists separate container and blob deletion protection in its recovery guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage).
