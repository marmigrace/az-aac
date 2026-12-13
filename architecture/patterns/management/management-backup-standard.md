---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Protect one Ubuntu virtual machine with daily Azure Backup

Guidance, version 0.1, 13 December 2026. Proposed owner role is the backup service owner.
Azure plan, protection, restore and application tests are **NOT RUN**.

## Use this pattern?

Reducing retention can remove the last usable recovery point. Locking vault immutability cannot be undone.
Choose the vault, schedule and exit plan with the data owner before the first attempt.

Use [management-backup-standard](../../pattern-catalogue.yaml) to protect one [standalone virtual machine](../compute/compute-vm-standard.md) with an existing Recovery Services vault.
The [module](../../../infra/terraform/modules/management/backup/README.md) creates an Enhanced VM policy and a protected item.
A VM backup covers the guest disk. Protect external application records separately.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| A daily schedule cannot meet the maximum tolerable data loss | A late or missed job leaves an older point | Design a more frequent or workload-native policy |
| The source is one managed disk, a group or a database | This profile protects one whole VM | Check [vault selection](../../reference-architectures/management/azure-backup-platform.md#vault-types-and-region) |
| The VM uses same-region zone-to-zone Site Recovery | The documented interoperability table excludes VM-level backup and restore | Keep test assets separate and resolve the [recovery decision](management-siterecovery-standard.md) |

Price protected size, churn, snapshots, vault storage, soft deletion, staging and temporary restored compute before onboarding.

### What you supply

Use the [Backup example](../../../infra/terraform/examples/backup/README.md) with a dedicated state key.
No landing zone or cross-domain state access is needed.

| Input | What to give | From |
| --- | --- | --- |
| `source_vm_id`, `subscription_id` | Private handoff of VM output `id` and its subscription. Reject scale set members and already protected VMs | Compute owner |
| `vault_name`, `vault_resource_group_name` | Existing Recovery Services vault and its own group, in the same subscription and region as the VM | Vault owner |
| `policy_name`, `backup_time_utc`, `retention_days` | Unique policy name, daily UTC time at minute 00 or 30 and 7 to 365 whole days | Data owner |
| Deployer identity | Policy management on the vault, backup enablement on its group, VM read and write, inventory read and state access | Access owner |
| State backend | Protected Azure Storage key distinct from the VM and the vault | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| [Storage redundancy](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices) | The choice becomes fixed after protection starts | Require approved local or supported zone redundancy within the selected region. Reject geographic replication |
| [Enhanced policy](https://learn.microsoft.com/en-us/azure/backup/backup-azure-vms-enhanced-policy) | No return to Standard after enabling Enhanced | Confirm the selected Trusted Launch VM, snapshot costs and retention before enrolment |
| [Lock immutability](https://learn.microsoft.com/en-us/azure/backup/backup-azure-immutable-vault-concept) | Irreversible restrictions on future deletion and retention changes | Require explicit owner approval for the lock, duration and exit costs. The module never sets it |
| Shorten retention or change protected VM | Points can expire or the binding may need replacement | Inventory affected points, preserve a tested copy and require a separately approved change |

## Logical diagram

Follow the policy and the VM copy through to an isolated recovery exercise.

![One VM is bound to a daily policy in an existing Recovery Services vault. A separate restore target receives a selected copy.](../../diagrams/management-backup-standard-logical.drawio.svg)

The policy and protection binding are the only new Terraform resources.
The vault owner controls deletion safeguards. The application owner decides whether the recovered service works.
[Editable logical view](../../diagrams/management-backup-standard-logical.drawio)

## Assumptions, dependencies and constraints

This candidate uses platform-managed keys, one managed operating system disk and an existing protected vault.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Supported VM](https://learn.microsoft.com/en-us/azure/backup/backup-support-matrix-iaas) | Compute owner | Match the region, agent, OS, security profile and disk. Distinguish boot diagnostics from Azure Monitor diagnostic settings. Stop on an unsupported combination |
| Network and encryption | Network and security owners | Confirm private access design, name resolution, protected staging and encrypted transfers. Test allowed and denied paths for management and restore |
| Deletion protection | Vault owner | Verify effective soft delete period and required immutability. Check [independent Resource Guard](https://learn.microsoft.com/en-us/azure/backup/multi-user-authorization-concept) on supported critical operations |
| Recovery targets | Data owner | Record maximum data age, time to usable service, retention duties and expected test result |

## Build it

Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the repository. Never publish a plan.

These steps are untested and need separate approval. Review lock scope, residual storage charges and authorised cleanup before deployment.

1. Open `infra/terraform/examples/backup`. Run `terraform init -input=false -backend-config="${BACKEND_FILE:?}"` and `terraform validate`. Confirm the isolated state key.
2. Save `terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"`. Inspect `terraform show "${PLAN_FILE:?}"` privately. Match the exact VM and vault region.
3. Verify a daily V2 policy, two days of instant snapshots, agreed retention and one protected VM. Reject unrelated changes, replacement or unauthorised reductions.
4. Run the [saved plan check](#check-the-saved-plan-before-applying-it). Apply the approved file with `terraform apply "${PLAN_FILE:?}"`. Compare the returned policy ID, protected item and schedule with the requested source.
5. Confirm the first completed backup job and a fresh recovery point independently. Inspect time, disk inventory, tier and consistency.
6. Rehearse the [isolated restore](../../runbooks/backup-operations.md) under separate authority. Stop if access, integrity, application checks or timing fail.

### Check the saved plan before applying it

From the example directory, run the [Open Policy Agent check](../../../infra/policy-as-code/opa/backup/BAK_STD_017.rego) and review its [tests](../../../infra/policy-as-code/opa/backup/BAK_STD_017_test.rego).
It checks one daily Enhanced policy and one protected binding without retention reductions. It rejects deletion or replacement of the checked resources.
Stop on any error or denial. A passing check does not cover the other settings.

```sh
set -o pipefail
terraform show -json "${PLAN_FILE:?}" | opa eval --stdin-input --data ../../../policy-as-code/opa/backup --fail 'count(data.backup.candidate.deny) = 0'
```

## Requirement inheritance

The [Backup standard](../../standards/backup.md) applies. External vault controls remain prerequisites.

| ID | Disposition | Reason |
| --- | --- | --- |
| BAK-STD-001 | Inherited | Resolve the exact VM and compare region with the Recovery Services vault |
| BAK-STD-002 | Inherited | Check approved backup, restore and management paths separately |
| BAK-STD-003 | Inherited | Give restore operators scoped access without destructive policy rights |
| BAK-STD-004 | Inherited | Verify an independent Resource Guard owner and a refused critical operation |
| BAK-STD-005 | Inherited | Inspect key mode, snapshot protection and transfer security |
| BAK-STD-006 | Not applicable | This profile excludes customer-managed keys |
| BAK-STD-007 | Inherited | Inspect actual vault redundancy before first protection |
| BAK-STD-008 | Inherited | Set daily UTC schedule and compare observed point age with the target |
| BAK-STD-009 | Inherited | Apply the approved daily count and inspect the retained inventory |
| BAK-STD-010 | Inherited | Time the isolated restore through to consumer acceptance |
| BAK-STD-011 | Inherited | Test an independent point against a known good record |
| BAK-STD-012 | Inherited | Alert on failed jobs and expected points that never appear |
| BAK-STD-013 | Inherited | Require effective soft delete and verify the period |
| BAK-STD-014 | Inherited | Require the appropriate external vault immutability state for the protection class |
| BAK-STD-015 | Inherited | Verify support for this image, agent and recovery path |
| BAK-STD-016 | Inherited | Keep locking outside the module and obtain separate explicit approval |
| BAK-STD-017 | Inherited | Block planned destruction and separately review retention and deletion decisions |
| BAK-STD-018 | Inherited | Reconcile protected size, retention and restore charges |

## Run it

Backup operations owns protection health. The data owner accepts the recovery point and the application owner accepts service restoration.

| Alert | Signal | Note |
| --- | --- | --- |
| Failed or stale protection | Vault jobs and newest usable point | [Investigate missing points](../../runbooks/backup-operations.md) even when the binding reports Protected |
| Unexpected change | Activity log and policy comparison | Hold changes until the data owner confirms impact |

| Change | How to do it safely |
| --- | --- |
| Reduce retention | Inspect point expiry and obtain documented approval before the plan |
| Retire a VM | Preserve required recovery points and keep the vault. Review any continuing cost separately |

### Well-Architected trade-offs

| Pillar | Choice and consequence |
| --- | --- |
| Reliability | Daily points leave a data-loss window. Compare actual point ages with the target |
| Security | Independent deletion approval takes time. Rehearse escalation before an incident |
| Cost Optimization | Price snapshots and retained points separately |
| Operational Excellence | Reconcile the asset list with completed jobs and points |
| Performance Efficiency | Time disk recovery and application startup with representative data |

## Gaps and limits

[Guardrail coverage](../../standards/all-resources/coverage.yaml) (`management/backup`) records no service-specific Checkov, OPA or Azure Policy rules for GR-001, GR-002 or GR-003. The isolated `BAK_STD_006.rego` plan check above needs an explicit invocation.
Partial [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) controls (`BAK-STD-008`, `BAK-STD-009`: Checkov, OPA and an Audit Azure Policy definition) check the V2 daily VM backup schedule and 7-to-365-day retention window, without verifying vault immutability, restore exercises or live policy assignments.
Terraform `prevent_destroy` cannot block out-of-band actions, configuration removal or in-place retention reductions.
A protected item ID proves neither a completed job nor a usable recovery point.

## Sources

Check AzureRM 4.81.0 [VM policy](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/backup_policy_vm) and [protected VM](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/backup_protected_vm).
Follow [Backup design decisions](../../reference-architectures/management/azure-backup-platform.md), [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and [source evidence](../../../sources/claims/management-backup-standard.yaml).
Apply [VM](../../standards/virtual-machines.md), [disk](../../standards/managed-disks.md), [private connectivity](../../standards/private-connectivity.md) and [monitoring](../../standards/azure-monitor.md) standards.
