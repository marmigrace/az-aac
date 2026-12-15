---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-008 Backup and recoverability

Stopping protection or reducing retention can remove the last usable recovery point.
The recovery owner must identify the affected data and obtain approval before a destructive change.

## Requirement

Every service owner must identify critical data, configuration and dependencies.
Protect persistent state and demonstrate recovery within the approved maximum data loss and recovery time.
Block production release without a tested recovery path for critical state.

1. Record the asset inventory, recovery objectives, backup schedule, retention, storage boundary, key dependencies and restoration owner.
2. Protect copies from unauthorised deletion and corruption. Monitor backup failures and missing recovery points. Restrict destructive operations separately from routine restore rights.
3. Rebuild disposable resources from verified inputs. Where the service offers a different recovery mechanism, document its scope, test, accountable approval and review date. A missing or expired approval cannot substitute for a recovery test.

## Pilot and limits

The [Backup standard](../backup.yaml) covers frequency and retention in BAK-STD-008 and BAK-STD-009.
The [VM backup module](../../../infra/terraform/modules/management/backup/main.tf) selects an enhanced daily policy.
Checkov and Open Policy Agent (OPA) require a V2 daily schedule and 7 to 365 whole days of daily retention for this profile.
These limits belong to this example. Confirm the actual values against the approved objectives.
Use a separate profile when [another schedule](https://learn.microsoft.com/azure/backup/backup-azure-vms-enhanced-policy) is required.

Use the [Azure audit candidate](../../../infra/policy-as-code/azure-policy/backup/GR-008-vm-schedule.json) only for the daily virtual machine (VM) profile.
Validate the [policy object](https://learn.microsoft.com/azure/templates/microsoft.recoveryservices/vaults/backuppolicies), aliases and missing properties before assignment.
Check both OPA decisions in the backup folder. Use `data.backup.guardrails.deny` for the profile and `data.backup.candidate.deny` for [destructive changes and source binding](../../../infra/policy-as-code/opa/backup/BAK_STD_017.rego).
The profile cannot detect an omitted protected VM, establish approval or prove a job succeeded.

## Evidence and operations

1. After separate authorisation, match every required VM to its vault, policy, recent successful job and latest usable recovery point.
2. Restore into an isolated destination. Check data consistency, dependencies and service health. Measure actual data loss and time to recover against both objectives.
3. Preserve the original points. Record the revision, redacted job references, results, cleanup and costs. Follow the [runbook](../../runbooks/backup-operations.md) on failure and repeat after repairs.

## Control contribution

The outcome supports [NIST CSF 2.0 PR.DS-11](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) and the Microsoft cloud security benchmark v1 [BR-1 to BR-4](https://learn.microsoft.com/security/benchmark/azure/mcsb-backup-recovery).
The schedule contributes to [NIST SP 800-53 Rev. 5 CP-9](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf).
CP-10 also needs evidence that the system can return to a known, working state.
