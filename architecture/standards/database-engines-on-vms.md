---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# SQL Server and Oracle on VMs standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision SQL Server and Oracle on VMs.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-001 | Must | Restrict database listeners to approved private client networks. | An exposed listener permits direct attempts to authenticate to the database. | Check host and subnet rules. Test from an allowed client and a denied network. | None | Require a GR-001 exception with safeguards, owner and expiry for any public listener. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/security-considerations-best-practices) |
| DBVM-STD-002 | Must | Separate administrative traffic from replication and client paths. | A compromised application could reach privileged management services. | Check that client networks cannot use administrative ports or connect to replica management endpoints. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-003 | Must | Assign separate, least-privilege database accounts to each workload. | A shared administrator account lets one service change another service’s data. | Check effective engine privileges and a denied administrative operation from the application. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-004 | Must | Require approved encrypted transport for database connections. | Unprotected client or replication traffic can disclose records. | Inspect the negotiated protocol on each client and replication path. Test rejection of unprotected connections. | None | Approved exception only | Our choice |
| DBVM-STD-005 | Must | Protect database backups with encryption recoverable outside the failed host. | A lost certificate or wallet can make every backup unusable. | Check an isolated restore using the protected key material held outside the source machine. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-006 | Must | Test SQL Server availability group failover across the agreed failure boundaries.<br>Applies when: The SQL Server deployment uses availability groups. | A failed listener or replica can interrupt all database clients. | Check replica placement, listener reconnection and committed data after the simulated outage. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/business-continuity-high-availability-disaster-recovery-hadr-overview) |
| DBVM-STD-007 | Must | Rehearse the Oracle Data Guard role transition.<br>Applies when: The Oracle deployment uses Data Guard. | A promoted standby may open without a working client service. | Check the promoted role, redo position and client reconnection against recovery targets. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture) |
| DBVM-STD-008 | Must | Test the chosen database recovery path after complete host loss. | A replacement machine may lack engine configuration or service accounts. | Inspect a timed host loss exercise and a successful application transaction. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-009 | Must | Back up SQL Server databases independently of virtual machine recovery.<br>Applies when: The host runs SQL Server on Windows. | A disk copy can preserve an unwanted data change. | Check the backup chain for the selected recovery model and a successful restore to the agreed recovery point. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/backup-restore) |
| DBVM-STD-010 | Must | Test native database recovery for SQL Server on Linux.<br>Applies when: The host runs SQL Server on Linux. | Host recovery alone can leave missing databases or log records. | Check the recovery model and an isolated database restore against the agreed data loss limit. | None | Approved exception only | Our choice |
| DBVM-STD-011 | Must | Use an Oracle-aware backup method that can recover the required transactions.<br>Applies when: The host runs Oracle Database. | An inconsistent disk copy can fail during database recovery. | Inspect an isolated restore including required control files, archived redo and a validated database open. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-database-backup-strategies) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-012 | Must | Alert before the latest usable recovery point exceeds the agreed age. | A failed backup chain can go unnoticed until the next outage. | Confirm a missed backup or log gap reaches the database operator before the recovery window expires. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-013 | Must | Audit administrative changes inside the database engine. | Host monitoring can miss changes made through a privileged database session. | Find a controlled permission change in the protected audit destination with actor, object and time. | None | Approved exception only | Our choice |
| DBVM-STD-014 | Must | Enable Defender for Servers.<br>Applies when: The host is eligible for Defender for Servers. | Suspicious activity can go unnoticed without active protection. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. | `true`<br>Input `defender_enabled`<br>Our choice: Detect suspicious activity on supported deployments. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/plan-defender-for-servers) |
| DBVM-STD-015 | Must | Enable Defender for SQL Servers on Machines.<br>Applies when: The machine runs an eligible SQL Server instance. | Suspicious activity can go unnoticed without active protection. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. | `true`<br>Input `defender_sql_enabled`<br>Our choice: Detect suspicious activity on supported deployments. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-sql-on-machines-overview) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-016 | Must | Run an engine and operating system combination supported by both vendors. | Unsupported builds can leave a critical fault without a patch. | Match the installed versions and edition to the current support records for the application and database. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-017 | Must | Rehearse database patching in dependency order before production changes. | A host patch can break drivers or invalidate a standby. | Check a representative upgrade record with rollback criteria and application tests. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBVM-STD-018 | Must | Check licence entitlements before adding or resizing any database host. | A standby or larger host can change licensing costs. | Check the licence owner’s calculation for each active and standby host against the proposed size. | None | Approved exception only | Our choice |
| DBVM-STD-019 | Should | Choose database storage capacity from a representative workload test. | A larger machine cannot always resolve excessive transaction log latency. | Compare measured data and log latency with both machine and disk limits and the proposed cost. | None | Record why | Our choice |
| DBVM-STD-020 | Must | Tag each taggable database host resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| DBVM-STD-001 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DBVM-STD-002 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No end-to-end network test for this path. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| DBVM-STD-003 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| DBVM-STD-004 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| DBVM-STD-005 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DBVM-STD-006 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| DBVM-STD-007 | You set it | Not checked | None | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| DBVM-STD-008 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No workload failure drill recorded. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| DBVM-STD-009 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DBVM-STD-010 | You set it | Not checked | None | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DBVM-STD-011 | You set it | Not checked | None | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DBVM-STD-012 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No test of the alert route for this signal. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| DBVM-STD-013 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No database audit delivery test. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DBVM-STD-014 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:08](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response) |
| DBVM-STD-015 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:08](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response) |
| DBVM-STD-016 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No automated lifecycle check for this resource. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| DBVM-STD-017 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| DBVM-STD-018 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No measured cost record for this deployment. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |
| DBVM-STD-019 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md) | No measured cost record for this deployment. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |
| DBVM-STD-020 | You set it | Not checked | [database-engines-on-vms-operations.md](../../architecture/runbooks/database-engines-on-vms-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/database-engines-on-vms/tests/baseline.tftest.hcl) | The test covers tags on the SQL registration. Verify the existing VM, related resources and approved tag values separately. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 8 |
| Security | 9 |
| Cost Optimization | 3 |
| Operational Excellence | 5 |
| Performance Efficiency | 1 |
