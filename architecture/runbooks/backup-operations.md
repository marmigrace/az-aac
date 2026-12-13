---
type: runbook
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Azure VM backup operations and isolated restore

## Scope

The [daily protection profile](../patterns/management/management-backup-standard.md) manages one policy and one protected virtual machine (VM).
All Azure steps are untested. Restoration needs separate authority and an isolated destination.
Stop if the VM also has zone-to-zone replication, unsupported diagnostic settings or an unverified disk configuration.

## Data loss and one-way choices

Shortening retention or disposing of recovery points can permanently remove the only usable copy. Record the data at risk and affected points. Obtain explicit data owner approval before reducing retention or disposing of points (BAK-STD-017).
Never disable soft delete, bypass Resource Guard or remove a lock to finish a test.
Do not lock immutability without separate written authority covering retention and exit costs (BAK-STD-016).
Never restore over the original VM during a drill.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Backup operator | Monitors policy, jobs and point age | Resubmission within the agreed schedule |
| Independent security owner | Controls Resource Guard and privileged access | Critical action and expiry |
| Restore operator | Restores disks to the isolated group | No authority to shorten retention |
| Data and workload owners | Validate records and application | Restore point, acceptance and test disposal |

## Prerequisites

1. Match the full standalone VM ID, vault region, subscription, agent, disk and security profile to the inventory and support matrix (BAK-STD-001, BAK-STD-015).
2. Verify approved regional storage redundancy. Confirm soft delete is enabled for the approved period and check the required immutability settings before protection.
   Where immutability is required, review evidence that it blocked an unauthorised retention reduction. If evidence is missing, require a separately approved exercise on disposable assets. Stop on geographic replication (BAK-STD-007, BAK-STD-013, BAK-STD-014).
3. Check management, backup and restore routes, staging restrictions, platform-managed keys and encrypted transport. Exclude customer-managed keys (BAK-STD-002, BAK-STD-005, BAK-STD-006).
4. Review [restore permissions](https://learn.microsoft.com/en-us/azure/backup/backup-rbac-rs-vault). For managed disks, scope Backup Operator to the vault. Prefer a custom source role with only `Microsoft.Compute/virtualMachines/read` and `Microsoft.Compute/virtualMachines/write`.
   Avoid Virtual Machine Contributor on the source because it also permits deletion. Restrict staging access to an isolated storage account, including any key listing permissions.
   Check scoped storage writes, destination group creation rights, VM creation and private subnet join. Use time-limited custom actions where possible.
   Review evidence that the restore operator cannot delete the source or backup data or reduce retention. Never attempt deletion on the protected source (BAK-STD-003).
5. Confirm a different owner controls Resource Guard. Test denial without independent approval for a covered operation in a safe exercise (BAK-STD-004).
6. Check for inherited [locks that prevent point cleanup](https://learn.microsoft.com/en-us/azure/backup/backup-azure-troubleshoot-vm-backup-fails-snapshot-timeout). Keep the service-created `AzureBackupRG_*` restore point group free from such locks. Escalate any conflict.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Missing or old copy | Azure Backup jobs and item recovery points | Investigate missing points |
| Failed recovery | Restore job details, boot logs and test transaction | Restore in isolation |
| Unexpected policy change | Activity log and point inventory | Rollback |

## Investigate missing points

1. Compare the vault's protected item and effective policy with the source asset, schedule, snapshot period and approved retention. Check actual point timestamps (BAK-STD-008, BAK-STD-009).
2. Confirm the first job completed and the expected vaulted point exists. A snapshot alone does not prove transfer to vault.
3. Inspect failed job details, agent, extension, service health, permission changes and cleanup locks. Preserve the last usable point.
4. Retry only after correcting the cause within the approved change. Escalate if the newest usable point exceeds the data-loss objective.
5. Test failed-job and stale-point alerts separately. Verify both reach the duty operator and clear after a fresh successful point (BAK-STD-012).

## Restore in isolation

1. Record start time, expected synthetic checksum, approved point timestamp, tier and consistency. Verify the test network cannot reach production.
2. Select [Restore disks](https://learn.microsoft.com/en-us/azure/backup/backup-azure-arm-restore-vms) for the original VM's vaulted point. Confirm the isolated target group, region, storage and disk list before submission.
3. Check job completion and compare recovered disks with the source inventory. Verify export restrictions, access and encryption before attachment.
4. Boot a separate compatible VM from the recovered operating system disk with a fresh private interface, approved test identity and compatible Trusted Launch settings.
   Verify host encryption, Secure Boot and virtual trusted platform module before exposing the guest. Do not reuse the fresh-image Terraform root.
5. Check boot, mounts, restored test marker and checksum. Use isolated copies of external dependencies to run a known application transaction (BAK-STD-011).
6. Record elapsed time through application acceptance and measured data age against agreed targets (BAK-STD-010). Stop on any integrity, permission or timing failure.

## Rollback

Leave source traffic untouched on test failure. Isolate recovered assets and preserve logs before requesting a different point.
If retention fell unexpectedly, freeze changes and inventory surviving points. Reverting the policy cannot recreate expired data.

## Clean up

1. Obtain data owner release of test results. Inventory the test VM, disks, network interface, temporary storage objects and grants against the exercise record.
2. Remove approved test copies and grants only. Verify original protection, retained points, shared services and the next job remain healthy.
3. Compare protected size, retention and storage tier with the estimate. Check storage, snapshot, staging and compute charges against budget (BAK-STD-018). Assign an owner and expiry for any retained assets.

## Not covered

The recovery owner must separately plan replacement of a production VM, external data recovery, vault migration and retirement of protected items.

## Evidence to keep

Keep sanitised policy settings, alert delivery, access denials, job times, point age, checksum, boot and transaction results, acceptance and post-cleanup charges.
