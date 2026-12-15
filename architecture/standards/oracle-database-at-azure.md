---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Oracle Database@Azure standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Oracle Database@Azure.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-001 | Must | Restrict database client connectivity to approved private paths. | Public database access increases exposure. | Inspect delegated network design, DNS, effective rules and denied access tests. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | [Our choice](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-002 | Must | Assign least privilege across Azure and OCI management planes. | Privileges in either plane can affect database assets. | Review both identity inventories and test approved administrator access. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview) |
| ODA-STD-003 | Must | Separate database administration from application identities. | Application compromise must not grant administrative access. | Inspect database grants and negative privilege tests. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-004 | Must | Encrypt database connections to the approved transport baseline. | Unencrypted connections expose credentials and data. | Inspect database listener configuration and verify encrypted connections. | Approved exception only | Our choice |
| ODA-STD-005 | Must | Document database encryption key custody for the selected offering. | Loss of keys may prevent access or restoration. | Inspect key owners, rotation, access and recovery evidence. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-006 | Must | Choose an offering and topology that meets agreed failure scenarios. | Infrastructure availability alone does not cover every database failure. | Review database configuration, zone or site design and failover results. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-007 | Must | Test restoration from independent database backups. | Cluster redundancy does not replace backups. | Restore to an isolated destination and verify data integrity against recovery targets. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-008 | Must | Collect database and infrastructure health signals across both provider planes. | Single-plane monitoring can miss failures or support dependencies. | Inspect telemetry coverage, escalation routes and tested alerts. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-009 | Must | Review database audit events and suspicious privileged access. | Unauthorised SQL or administration may bypass platform controls. | Inspect audit configuration, threat monitoring and investigation ownership. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-010 | Must | Check offering, region, database version and licensing support before provisioning. | Unsupported combinations can block deployment or support. | Inspect vendor support and commercial entitlement records. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-011 | Must | Require provider approval for maintenance and migration changes. | Uncoordinated changes can interrupt database availability. | Inspect change ownership, rollback method and tested recovery plan. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| ODA-STD-012 | Must | Assign database, infrastructure and licence charges to accountable owners. | Cross-provider billing can hide ongoing costs. | Reconcile approved pricing, billing data and consumption allocations. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ODA-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ODA-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ODA-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ODA-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ODA-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ODA-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| ODA-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ODA-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| ODA-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ODA-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| ODA-STD-011 | You set it | Not checked | None | Identify the provider responsible for each maintenance or migration operation. Match the dated provider approval to the service, change window and rollback record before work starts. Internal approval alone is insufficient. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ODA-STD-012 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | 2 |
