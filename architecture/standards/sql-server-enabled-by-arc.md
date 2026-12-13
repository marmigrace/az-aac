---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# SQL Server enabled by Arc standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision SQL Server enabled by Arc.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-001 | Must | Restrict Arc SQL outbound connectivity to documented required endpoints. | Uncontrolled egress increases exposure while overblocking breaks management. | Inspect host agent dependencies and test registration and telemetry flows. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/prerequisites) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-002 | Must | Grant the SQL extension only privileges required by approved features. | Overprivileged extensions increase host and database compromise impact. | Inspect extension identity, SQL privileges and supported least-privilege mode. | Approved exception only | Our choice |
| ARCSQL-STD-003 | Must | Restrict Arc SQL management roles to approved operators. | Broad Azure roles may enable disruptive SQL management actions. | Inspect Azure role assignments and denied operator tests. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-004 | Must | Protect SQL connections using the approved encryption baseline. | Database traffic can expose credentials and records. | Inspect SQL configuration and verify encrypted client sessions. | Approved exception only | Our choice |
| ARCSQL-STD-005 | Must | Protect database backup encryption keys outside the SQL host. | Host loss may also destroy keys needed to restore backups. | Inspect key escrow and demonstrate recovery of an encrypted test backup. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-006 | Must | Define database availability independently of Arc management connectivity. | Loss of the management plane must not invalidate database continuity assumptions. | Inspect database failover design and disconnected operation tests. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-007 | Must | Assign a single coordinated authority for transaction log backups. | Competing backup schedules can break recovery sequences. | Review SQL backup jobs and perform a point-in-time recovery test where required. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-008 | Must | Alert on disconnected agents and failed SQL extension operations. | Unseen disconnection can invalidate inventory and management evidence. | Inspect health signals and simulated disconnection alert delivery. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-009 | Must | Enable approved SQL threat protection where the deployment is eligible. | Unmonitored SQL activity can hide compromise. | Verify feature eligibility, security coverage and alert delivery. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-010 | Must | Check SQL version, operating system and Arc feature support before onboarding. | Feature availability differs by host and version. | Inspect support matrix, lifecycle and full agent mode evidence. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/prerequisites) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-011 | Must | Require approval for SQL extension onboarding and offboarding on production hosts. | Automatic or manual extension changes may affect privileges and billing. | Inspect authorised scope, change record, credential revocation and rollback plan. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-012 | Must | Check each instance licence and extended support entitlement. | Incorrect licensing may generate unexpected charges or compliance exposure. | Inspect declared licence type, entitlement and billing reconciliation. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ARCSQL-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| ARCSQL-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ARCSQL-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ARCSQL-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ARCSQL-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ARCSQL-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| ARCSQL-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ARCSQL-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| ARCSQL-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ARCSQL-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| ARCSQL-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ARCSQL-STD-012 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:05](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/get-best-rates), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | 1 |
