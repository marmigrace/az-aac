---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Backup standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Backup.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-001 | Must | Choose the vault type and region from the protected data source's supported configuration. | An incompatible vault cannot protect or restore an asset. | Record asset, vault type, region, tier and support-matrix result. | None | Approved exception only | Our choice |
| BAK-STD-002 | Must | Restrict backup and recovery paths to the approved service-specific network design. | Blocked paths may prevent backup while exposure may reveal data. | Test selected private or approved public paths for backup, restore and management. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-003 | Must | Separate privileged backup administration from routine restore access. | A compromised vault administrator may delete or expose protected data. | Review roles and test denied destructive actions for restore operators. | None | Approved exception only | Our choice |
| BAK-STD-004 | Must | Use independently owned Resource Guard for supported critical backup operations.<br>Applies when: The vault and workload support multiuser authorisation. | One privileged identity may bypass deletion safeguards. | Inspect association, independent owner, protected operations and denied actions without approval. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/multi-user-authorization-concept) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-005 | Must | Require approved encryption of backup data and transfer paths. | Unprotected copies can expose workload data. | Inspect supported key mode and transport for the vault and backup type. | None | Approved exception only | Our choice |
| BAK-STD-006 | Must | Test continued access to customer-managed encryption keys during recovery.<br>Applies when: Customer-managed keys are selected. | Unavailable keys may render backups unusable. | Record key version, permissions, recovery path and actual restore using the key. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-007 | Must | Choose vault redundancy before starting backup protection. | Storage replication selection may become irreversible after protection starts. | Record redundancy support, residency, regional failure requirements and selected setting. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices) |
| BAK-STD-008 | Must | Configure backup frequency against [your: recovery point objective]. | An infrequent backup may exceed acceptable data loss. | Compare effective policy and actual recovery-point timestamps against the objective. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-009 | Must | Set backup retention according to [your: approved retention schedule]. | Insufficient retention can remove the last usable recovery point. | Review effective retention and protected recovery points per asset class. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices) |
| BAK-STD-010 | Must | Rehearse restoration against [your: recovery time objective]. | Successful backup does not prove recoverability. | Record restore to an approved isolated destination, integrity checks and measured recovery. | None | Approved exception only | Our choice |
| BAK-STD-011 | Must | Keep independent backups where replication alone cannot meet recovery requirements. | Replication can copy corruption or destructive changes. | Demonstrate a usable independent recovery point for required failure scenarios. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-012 | Must | Monitor backup job failures and missing expected recovery points. | Nominally protected assets may have stale recovery data. | Compare inventory with successful recent recovery points and test alerts. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-013 | Must | Keep soft delete enabled for protected vaults where the feature applies. | Deleted backups may otherwise be irrecoverable. | Inspect actual soft-delete state and approved retention. | `Enabled`<br>Input `backup_soft_delete`<br>Our choice: Maintain deletion recovery where supported. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/secure-by-default) |
| BAK-STD-014 | Must | Enable immutable backup protection where the workload protection class requires it.<br>Applies when: The protection class requires immutability. | A privileged actor may remove usable recovery points. | Verify vault and workload support, immutability state and denied destructive operations on approved test resources. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/backup-azure-immutable-vault-concept) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-015 | Must | Review backup support for workload versions and vault features before onboarding. | Unsupported combinations may produce incomplete protection or restore coverage. | Record current support matrix, asset, key and network support and restore constraints. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-016 | Must | Require explicit approval before locking backup immutability. | The locked state cannot be reversed. | Review retention duties, supported immutability option, duration and exit implications before locking. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/backup-azure-immutable-vault-concept) |
| BAK-STD-017 | Must | Require explicit approval before reducing retention or deleting retained recovery points. | The change can permanently remove usable data. | Inventory affected points, document data loss and obtain approval before change. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAK-STD-018 | Should | Review protected size and retention charges against [your: backup budget]. | Overlapping protection or excess retention increases charges. | Compare protected instances, data, tier and restore costs with the cost model. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| BAK-STD-001 | [backup](../../infra/terraform/modules/management/backup) | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md), [backup.tftest.hcl](../../infra/terraform/modules/management/backup/tests/backup.tftest.hcl) | The mock targets one VM and an existing Recovery Services vault in the same region. Confirm source eligibility, disk support, vault settings and actual protection. Other vault types and workloads remain outside this example. Full source review and independent acceptance remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| BAK-STD-002 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| BAK-STD-003 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| BAK-STD-004 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| BAK-STD-005 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| BAK-STD-006 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | The supplied pattern excludes customer-managed keys. Its runbook cannot prove keyed recovery. For a keyed deployment, test a restore using the intended key version, permissions and recovery procedure in a separate profile. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BAK-STD-007 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| BAK-STD-008 | [backup](../../infra/terraform/modules/management/backup) | GR-008 | [GR_008_backup_schedule.py](../../infra/policy-as-code/checkov/backup/checks/GR_008_backup_schedule.py), [GR_008.rego](../../infra/policy-as-code/opa/backup/GR_008.rego), [GR_008_test.rego](../../infra/policy-as-code/opa/backup/GR_008_test.rego), [GR-008-vm-schedule.json](../../infra/policy-as-code/azure-policy/backup/GR-008-vm-schedule.json), [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md), [backup.tftest.hcl](../../infra/terraform/modules/management/backup/tests/backup.tftest.hcl) | The mock checks an Enhanced daily UTC schedule. Compare effective times and the newest usable point with the agreed recovery point objective. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| BAK-STD-009 | [backup](../../infra/terraform/modules/management/backup) | GR-008 | [GR_008_backup_schedule.py](../../infra/policy-as-code/checkov/backup/checks/GR_008_backup_schedule.py), [GR_008.rego](../../infra/policy-as-code/opa/backup/GR_008.rego), [GR_008_test.rego](../../infra/policy-as-code/opa/backup/GR_008_test.rego), [GR-008-vm-schedule.json](../../infra/policy-as-code/azure-policy/backup/GR-008-vm-schedule.json), [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md), [backup.tftest.hcl](../../infra/terraform/modules/management/backup/tests/backup.tftest.hcl) | The mock checks daily retention bounds and two days of snapshots. Check the deployed values and retained points against the approved schedule. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| BAK-STD-010 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BAK-STD-011 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BAK-STD-012 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| BAK-STD-013 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BAK-STD-014 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| BAK-STD-015 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| BAK-STD-016 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| BAK-STD-017 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md), [BAK_STD_017.rego](../../infra/policy-as-code/opa/backup/BAK_STD_017.rego), [BAK_STD_017_test.rego](../../infra/policy-as-code/opa/backup/BAK_STD_017_test.rego) | The scoped OPA check rejects destructive changes and reduced retention in this example. It cannot verify approval or prevent out-of-band deletion. Inventory affected points and obtain owner approval before changing protection. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BAK-STD-018 | You set it | Not checked | [management-backup-standard.md](../../architecture/patterns/management/management-backup-standard.md), [backup-operations.md](../../architecture/runbooks/backup-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 12 |
| Security | 9 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 4 |
