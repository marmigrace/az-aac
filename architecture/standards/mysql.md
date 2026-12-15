---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# MySQL standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision MySQL.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-001 | Must | Choose the private connection method before creating the MySQL flexible server. | Changing the network mode later can require migration. | Check private endpoint or delegated subnet design, name resolution and application connectivity. | None | Record a GR-001 exception for unsupported private paths with safeguards, approver and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-networking) |
| MYSQL-STD-002 | Must | Disable public access on servers using private endpoints.<br>Applies when: The server uses the public access connectivity mode with Private Link. | The endpoint alone cannot establish that the public route is closed. | Confirm public access is disabled. Test the server name from permitted and denied networks. | `false`<br>Input `public_network_access`<br>Our choice: Keep connections on approved private paths. | Any required public path needs a GR-001 exception with safeguards, approver and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/mysql/security/security-overview) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-003 | Must | Use managed identities for application sign-in to MySQL Flexible Server through Entra ID. | Embedded passwords can leak through application configuration. | Check the mapped database principal and successful token-based login from the application. | None | Incompatible clients require a GR-002 decision and a rotated credential from a protected secret store. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/mysql/security/security-overview) |
| MYSQL-STD-004 | Must | Separate database administrators from application accounts. | An application compromise could otherwise expose administrative privileges. | Inspect database grants. Confirm that a routine application account cannot administer users. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-database-for-mysql) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-005 | Must | Require encrypted MySQL connections. | Clear text exposes queries and credentials. | Check `require_secure_transport` is `ON`. Test certificate validation and rejection of plaintext sessions. | `true`<br>Input `require_secure_transport`<br>Our choice: Reject connections without transport protection. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/mysql/security/security-overview) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-006 | Must | Use zone-redundant high availability for production servers.<br>Applies when: The region and tier support zone redundancy. | Loss of a zone can take out both the primary and a local standby. | Verify the standby occupies another zone. Test application reconnection after failover. | `true`<br>Input `zone_redundancy`<br>Our choice: Isolate the standby from primary zone loss. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-database-mysql) |
| MYSQL-STD-007 | Must | Test the alternative to zone redundancy before release.<br>Applies when: The chosen tier or region lacks zone redundancy. | A single-zone outage can leave the service unavailable longer than allowed. | Check the simulated outage record against the agreed restoration time. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-008 | Must | Retain an independent, restorable copy outside the server deletion boundary. | Deleting the server can remove the only recovery path. | Check separate access controls and a successful import into an isolated server. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/how-to-restore-dropped-server) |
| MYSQL-STD-009 | Must | Set automated backup retention to cover the agreed recovery window. | A late discovery can fall outside the retained history. | Compare the earliest available restore time with the agreed window. | `7` days<br>Input `backup_retention_days`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-backup-restore). Extend this starting value or add independent copies to meet the agreed window. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-backup-restore) |
| MYSQL-STD-010 | Must | Rehearse a point-in-time restore to a new server. | Clients might continue writing to the damaged server after recovery. | Check recovered transactions, connection settings and application cutover against the recovery targets. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-backup-restore) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-011 | Must | Enable MySQL audit logging for privileged activity. | An operator could change grants without leaving an investigation trail. | Check `audit_log_enabled` is `ON`. Find a test grant in the audit destination. | `ON`<br>Input `audit_log_enabled`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/mysql/security/security-overview) | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/mysql/security/security-overview) |
| MYSQL-STD-012 | Must | Alert on low storage headroom. | Unplanned growth can interrupt writes. | Check a test alert reaches the database operator at the agreed threshold. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-013 | Must | Enable Defender for Open-Source Relational Databases.<br>Applies when: The server is eligible for the plan. | Suspicious activity can go unnoticed without active protection. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. | `true`<br>Input `defender_enabled`<br>Our choice: Detect suspicious activity on supported deployments. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-databases-introduction) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-014 | Must | Run a supported MySQL engine version. | Unsupported versions can miss security fixes. | Check the version against the current support schedule and the planned upgrade date. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-015 | Must | Protect the server from accidental resource deletion. | A mistaken deployment can remove the live database. | Check the effective deletion lock. Confirm the backup design also covers destructive database statements. | `CanNotDelete`<br>Input `delete_lock`<br>Our choice: Prevent accidental resource removal. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL-STD-016 | Should | Review the compute tier against measured transaction demand. | Excess capacity raises costs and a smaller tier may miss peak demand. | Compare a representative load test with utilisation, latency and the quoted tier cost. | None | Record why | Our choice |
| MYSQL-STD-017 | Must | Tag each taggable MySQL resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| MYSQL-STD-001 | [mysql](../../infra/terraform/modules/data/mysql) | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| MYSQL-STD-002 | You set it | Not checked | None | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| MYSQL-STD-003 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | For a permitted fallback, record the GR-004 owner and expiry, GR-006 secret storage and rotation, and GR-002 transport controls. Test the application principal and reject an unauthorised login. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| MYSQL-STD-004 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| MYSQL-STD-005 | [mysql](../../infra/terraform/modules/data/mysql) | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| MYSQL-STD-006 | [mysql](../../infra/terraform/modules/data/mysql) | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl) | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| MYSQL-STD-007 | You set it | Not checked | None | No workload failure drill recorded. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| MYSQL-STD-008 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| MYSQL-STD-009 | [mysql](../../infra/terraform/modules/data/mysql) | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl) | Compare the supplied retention period with the agreed window and demonstrate a restore from the earliest required point. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| MYSQL-STD-010 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No recovery evidence for this workload. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| MYSQL-STD-011 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No test confirms delivery of privileged events. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| MYSQL-STD-012 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No test of the alert route for this signal. | [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| MYSQL-STD-013 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:08](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response) |
| MYSQL-STD-014 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No automated lifecycle check for this resource. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| MYSQL-STD-015 | [mysql](../../infra/terraform/modules/data/mysql) | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl) | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| MYSQL-STD-016 | You set it | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md) | No measured cost record for this deployment. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| MYSQL-STD-017 | [mysql](../../infra/terraform/modules/data/mysql) | Not checked | [mysql-operations.md](../../architecture/runbooks/mysql-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl) | No check confirms approved values against the adopter’s catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 8 |
| Cost Optimization | 2 |
| Operational Excellence | 4 |
| Performance Efficiency | 2 |
