---
type: runbook
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# Azure Files operations and recovery

## Scope

Use this for [one private classic Azure Files share](../patterns/data/files-standard.md) with Server Message Block (SMB) 3.1.1.
All Azure steps are **NOT RUN**.
The [module](../../infra/terraform/modules/data/azure-files/) manages the account, share, file endpoint, zone group, diagnostics and lock.
External owners supply the managed domain, clients, access grants, alerts and independent protected copies.

## Data loss and one-way choices

Share soft delete cannot restore an overwritten file. Deleting the account can remove its local recovery options.
The account lock blocks control plane share deletion. Users with file permissions can still delete data.
Only the data owner can approve an overwrite or disposal. The platform owner must authorise temporary lock removal and restoration.
Stop if a client, release or recovery process still needs the share.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Storage operator | Checks capacity, encryption, lock, endpoint and recovery | Platform changes with the platform owner |
| Identity and network teams | Resolve domain, routing and name lookup failures | Directory and network changes |
| Data and application owners | Test access, validate content and stop writes | File permissions, recovery point and cutover |
| Security and recovery teams | Monitor access changes, protect copies and rehearse restoration | Threat response and recovery procedures |

## Prerequisites

1. Confirm the subscription, account, share, endpoint, workspace and owner against the approved inventory. Stop on a mismatch.
2. Verify access to read configuration, metrics, activity and file logs. Use separate authorised roles for permission changes, restores and lock removal.
3. Confirm the data owner specified the recovery interval, acceptable lost changes, recovery time and retention. Check the latest independent copy meets those targets.
4. Prepare two synchronised users with different permissions, an approved domain-joined test client and a denied network. Use synthetic data only.
5. Check the [standard](../standards/azure-files.md), [domain requirements](../patterns/data/files-standard.md#assumptions-dependencies-and-constraints) and [source evidence](../patterns/data/files-standard.md#sources) before changes.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Unreachable path or refused login | DNS answer, port check, Kerberos ticket and session details | [Mount and access](#mount-and-access) |
| Stalled writes or quota risk | Azure Monitor file service `Transactions` and `FileCapacity`, client errors | [Capacity and incidents](#capacity-and-incidents) |
| Unexpected access | Activity log, file logs, permission comparison or Defender alert | [Security alerts](#security-alerts) |
| File content or permissions changed | Prior copy, hash, owner and access list | [Restore a file](#restore-a-file) |
| Whole share missing | Classic file shares list including deleted versions | [Recover a deleted share](#recover-a-deleted-share) |

## Mount and access

Use before handover and after an interruption. Run the following checks from a Windows test session with the intended user.

1. Read back `publicNetworkAccess` as `Disabled`, default deny and no trusted bypass. Confirm the endpoint connection is approved for `file` (AFS-STD-001, AFS-STD-002).
2. Set `$FileHost` to the account's ordinary `<account>.file.core.windows.net` name and `$SharePath` to the example's `unc_path`. Do not mount by address or private-link alias.
3. Run `Resolve-DnsName $FileHost`. Require the approved endpoint address. If wrong, check the private zone record, network links and forwarding rules with the network owner.
4. Run `Test-NetConnection $FileHost -Port 445`. Expect success on the approved network. Confirm a mount fails from the denied network, even for an authorised test user.
5. Confirm Domain Services is running, the group and user are synchronised and the account's domain object supports AES-256. Use `klist get "cifs/$FileHost"` to verify a service ticket.
6. For initial setup, grant a separate administrator temporary Storage File Data SMB Admin access at share scope. After propagation, mount with that identity and set approved Windows access control lists. Remove the role, close the session and verify its removal.
7. Confirm each test group has only its approved Storage File Data SMB Share Reader or Storage File Data SMB Share Contributor grant. Run `Get-ChildItem -LiteralPath $SharePath` as each user. Verify allowed reads and refused writes or directory access (AFS-STD-004).
8. Run `Get-SmbConnection -ServerName $FileHost | Select-Object ShareName,Dialect,Encrypted`. Require dialect 3.1.1 and encryption. Check Kerberos only, secure transfer and no disabled SMB encryption override (AFS-STD-006, AFS-STD-016).
9. Test an encryption-incompatible client in isolation. Require refusal. Verify NTLMv2 is absent and Shared Key access is disabled. Never retrieve production keys to test a mount.
10. Confirm zone-redundant storage in Azure. Rehearse a disconnect on a disposable client with no open writes. Reconnect and repeat the checks before any security change (AFS-STD-008, AFS-STD-017).

NFS host trust (AFS-STD-003), root squash (AFS-STD-005), transport (AFS-STD-007) and NFS copies (AFS-STD-012) fall outside this SMB-only profile.

## Capacity and incidents

1. Compare current share use with `quota_gib`, allowing for metric delay. Confirm one share per account. Account metrics cannot distinguish multiple pay-as-you-go shares.
2. Check `Transactions` by `ResponseType` for `ClientAccountRequestThrottlingError`, `ClientAccountBandwidthThrottlingError` and `SuccessWithThrottling`. Alert on sustained breaches. Set a temporary test threshold. Confirm the operator receives the affected account and share details, then restore the threshold (AFS-STD-013).
3. Slow competing jobs and retry a bounded test. If capacity is the constraint, review a quota increase. A larger quota alone cannot solve transaction throttling.
4. Compare capacity, peak throughput, transactions, data transfer, retained snapshots, protected storage and monitoring costs with provisioned v2. Verify account and endpoint tags against approved values. Attribute untaggable items explicitly (AFS-STD-018, AFS-STD-019).

## Security alerts

1. Check read, write and delete events reach the workspace from `fileServices/default`. Correlate synthetic events with timestamps. Escalate missing records to operations.
2. Alert security on account network changes, role writes, lock removals and key listing. Compare directory permissions against the approved baseline separately. Make an authorised, reversible access change on a disposable share. Confirm security receives the alert and restore the original permissions (AFS-STD-014).
3. Confirm Defender for Storage activity monitoring covers the account. Verify a sample alert reaches security. Keep malware scanning outside the claimed SMB coverage (AFS-STD-015).
4. Contain unauthorised access with the security owner. Preserve logs and clean copies. Revoke suspect grants, stop affected writes and repeat the denial tests before reopening access.

## Restore a file

Use for accidental overwrites, file deletion or a permissions error (AFS-STD-010).

1. Confirm account key access stays disabled. The [backup prerequisite](../patterns/data/files-standard.md) excludes this configuration from Azure Backup (AFS-STD-011). Do not enable keys during recovery.
2. Rehearse with a known test file. Record `Get-FileHash -LiteralPath $Original` and `Get-Acl -LiteralPath $Original`, including owner and access rules. Verify a protected copy exists before changing the test file.
3. Stop affected writes. Select a clean point before the loss. Restore the file and permissions from the independent copy to an isolated, access-restricted path. Leave the current file intact.
4. Compare the restored hash, ownership, inherited and explicit access rules with the original record. Repeat allowed and denied reads. Quarantine any mismatch and try an earlier clean point.
5. Record elapsed time and changes lost. Obtain data owner approval before replacing any live file. Retain the displaced version until the application owner confirms recovery.

## Recover a deleted share

Use only for an already deleted share or an authorised exercise in a separate disposable account (AFS-STD-009).

1. Stop Terraform and writes. Check the retention setting that applied at deletion. If the account is gone or retention expired, use the independently protected copy.
2. For a rehearsal only, confirm the synthetic share is restorable and no other workloads exist. Obtain approval to lift the test lock for the control plane deletion. Reinstate it immediately afterwards.
3. Open Classic file shares and show deleted shares. Match the name, deletion time and deleted version. Do not create a replacement with the same name.
4. Choose Undelete for the correct version. Require Active status. If unavailable, escalate to the recovery owner and recover from the separate copy.
5. Verify the lock, retention, identity, quota, permissions, private path and restored contents. Reconcile Terraform state. Repeat the mount checks before resuming writes.

## Rollback

1. Restore the prior approved client, route, permission or quota configuration. Never shrink below current use, weaken transport or enable public access to resolve a failed mount.
2. Keep writes stopped on an inconsistent restore. Use the preserved version or an earlier clean copy. Get owner sign-off after repeating access and content checks.
3. For approved retirement, disconnect clients, preserve required copies and confirm no dependencies. Review the deletion plan, including lock removal before child deletion. Verify only test resources and their records disappear.

## Not covered

The recovery owner must select and test the independent copy tool before data onboarding.
This procedure does not design regional failover, NFS recovery or an alternative directory service.

## Evidence to keep

Record approved scope, times, anonymised mount results, protocol and encryption, role and permission comparisons, alert receipts, restore checks, measured recovery and costs.
Keep raw paths, credentials, personal identifiers, state, plans and file content outside the evidence record.
