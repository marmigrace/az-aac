---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Database Migration Service standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Database Migration Service.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-001 | Must | Restrict the migration path to the required source, target, staging and service endpoints. | Broad connectivity lets a temporary worker reach unrelated data. | Compare traffic tests with the approved path list for the chosen migration mode. | Document unsupported private paths under GR-001 with compensating controls, approver and expiry. | Our choice |
| DMS-STD-002 | Must | Test backup share access from the self-hosted integration runtime.<br>Applies when: The SQL migration reads backups from an on-premises network share. | A blocked share can stall the migration during the outage window. | Read a test backup under the runtime identity. Confirm unrelated shares deny access. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/data-migration/sql-server/self-hosted-integration-runtime) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-003 | Must | Limit temporary migration grants to the selected scenario. | Migration privileges could allow changes to unrelated databases. | Compare source, staging and target grants with the documented prerequisites and expiry. | Approved exception only | Our choice |
| DMS-STD-004 | Must | Store migration credentials in an approved secret store.<br>Applies when: The migration cannot use managed identity. | Connection strings copied into evidence can expose production accounts. | Inspect protected references and redacted logs. Check who can retrieve the secret. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-005 | Must | Require encrypted transfer on every migration leg. | Backup files can expose a complete production dataset. | Review negotiated protocols from source through staging to target against GR-002. | An unsupported leg needs a GR-002 decision with safeguards, approver and expiry before migration. | [Our choice](https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/azure-database-migration-service-security-baseline) |
| DMS-STD-006 | Must | Protect staged backups with approved encryption at rest.<br>Applies when: The migration uses staged files. | A temporary copy can outlive the protected source database. | Check the storage encryption record and the restore operator’s access to required keys. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-007 | Must | Rehearse recovery from an interrupted transfer. | A restart can duplicate data or exceed the outage window. | Check an interruption drill establishes a safe resume or restart point for the chosen mode. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-008 | Must | Define the last reversible step before target writes begin. | Reopening the source after target writes can lose committed transactions. | Check the rollback decision names the owner, stop criteria and treatment of writes after cutover. | Approved exception only | Our choice |
| DMS-STD-009 | Must | Check target values against the source before acceptance. | Row counts alone can miss changed null values or missing calculated fields. | Check schema, keys, totals and representative values. Include computed columns and nulls with defaults for offline moves to Azure SQL Database. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/data-migration/sql-server/database/database-migration-service) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-010 | Must | Alert on a stalled migration. | An unattended backlog can consume the cutover window. | Check the transfer progress record and a tested escalation at the agreed no-progress threshold. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-011 | Must | Monitor unexpected reads of staged backups.<br>Applies when: The migration uses staged files. | An authorised transfer identity could be misused to copy data. | Verify a test read outside the transfer window reaches the security responder. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-012 | Must | Check support for each engine, version, target and migration mode before booking downtime. | A retired or unsupported path can leave the workload stranded. | Record the current scenario entry, tool and support status against the exact deployment. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/dms/resource-scenario-status) |
| DMS-STD-013 | Must | Remove temporary migration permissions at handover. | Dormant transfer accounts can retain privileged production access. | Check removal records and a failed access test after handover. | Approved exception only | Our choice |
| DMS-STD-014 | Must | Remove temporary data copies when approved retention ends. | Abandoned backups can leak regulated data. | Match staging inventory with deletion records and any authorised retention holds. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-015 | Must | Stop source writes at the point required by the migration mode. | Uncaptured writes can leave two inconsistent copies. | Check the recorded write freeze before an offline copy or before final online synchronisation. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/dms/resource-scenario-status) |
| DMS-STD-016 | Must | Check the final transaction log backup has reached the target before completing cutover.<br>Applies when: Online SQL Server migration to SQL Server on an Azure virtual machine uses log backups. | The last committed transactions can be missed. | Match the final backup identifier with the migration restore record. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/data-migration/sql-server/virtual-machines/database-migration-service-online) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DMS-STD-017 | Must | Record the expected migration cost from a timed rehearsal. | A slow copy can extend duplicate compute and staging charges. | Compare measured throughput, outage duration and overlapping resource charges with the approved plan. | Approved exception only | Our choice |
| DMS-STD-018 | Must | Tag each taggable migration resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| DMS-STD-001 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing) |
| DMS-STD-002 | You set it | Not checked | None | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DMS-STD-003 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| DMS-STD-004 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No effective access test for this role. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| DMS-STD-005 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| DMS-STD-006 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| DMS-STD-007 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No workload failure drill recorded. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| DMS-STD-008 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DMS-STD-009 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing) |
| DMS-STD-010 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No test of the alert route for this signal. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| DMS-STD-011 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DMS-STD-012 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No automated lifecycle check for this resource. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| DMS-STD-013 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No automated lifecycle check for this resource. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| DMS-STD-014 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No automated lifecycle check for this resource. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs) |
| DMS-STD-015 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| DMS-STD-016 | You set it | Not checked | None | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DMS-STD-017 | You set it | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md) | No measured cost record for this deployment. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| DMS-STD-018 | [database-migration-service](../../infra/terraform/modules/data/database-migration-service) | Not checked | [database-migration-service-operations.md](../../architecture/runbooks/database-migration-service-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/database-migration-service/tests/baseline.tftest.hcl) | No check confirms approved values against the adopter’s catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 10 |
| Cost Optimization | 3 |
| Operational Excellence | 7 |
| Performance Efficiency | 1 |
