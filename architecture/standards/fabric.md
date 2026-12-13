---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Fabric standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Fabric.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-001 | Must | Use supported private connectivity for sensitive Fabric workloads. | Public paths may conflict with data handling obligations. | Inspect tenant and workspace settings, supported item types and client tests. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |
| FAB-STD-002 | Must | Restrict outbound data paths to approved destinations. | Inbound private access does not prevent data exfiltration. | Review supported outbound controls and attempt denied transfers. | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-003 | Must | Separate production workspaces from non-production workspaces. | Shared privileges can expose production data to developers. | Inspect workspace ownership, role assignments and cross-environment access tests. | Approved exception only | Our choice |
| FAB-STD-004 | Must | Restrict sharing and export settings to approved use cases. | Overbroad tenant sharing can expose sensitive datasets. | Inspect tenant settings and denied sharing tests. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-005 | Must | Check encryption and identity protection for Fabric data paths. | Provider-managed encryption does not validate external connections. | Inspect service assurance, source connection configuration and key requirements. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/fabric/security/security-overview) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-006 | Must | Define capacity isolation and continuity requirements for critical workspaces. | Shared capacity throttling can affect unrelated workloads. | Inspect capacity allocation, load tests and agreed continuity targets. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-007 | Must | Test recovery for each critical Fabric item type. | Recovery support and retention differ between items. | Inspect item inventory, recovery methods and representative restore tests. | Approved exception only | Our choice |
| FAB-STD-008 | Must | Retain recoverable copies of essential data outside unsupported item recovery paths. | Unsupported items may not be recoverable through service deletion protection. | Verify protected data copies, access and restoration evidence. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-009 | Must | Collect tenant audit and capacity health signals centrally. | Unusual sharing and throttling can remain undetected. | Inspect audit access, capacity metrics and tested alerts. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-010 | Must | Review abnormal sharing and privileged administration events. | Attackers may misuse legitimate collaboration features. | Inspect detection rules and response ownership. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-011 | Must | Review item compatibility and lifecycle status before adopting new Fabric capabilities. | Preview or retiring features can restrict recovery or access. | Inspect capability support record and owner-approved adoption decisions. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-012 | Must | Test workspace deployment and tenant policy changes before production rollout. | Broad policy changes can disable existing items and connections. | Inspect representative test results and approved rollback or recovery plan. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| FAB-STD-013 | Must | Assign capacity and licence costs to accountable owners. | Shared capacity can obscure the real cost of workloads. | Inspect consumption reports, allocation rules and capacity reviews. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| FAB-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| FAB-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| FAB-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| FAB-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| FAB-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| FAB-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| FAB-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| FAB-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| FAB-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| FAB-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| FAB-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:04](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/tools-processes) |
| FAB-STD-012 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| FAB-STD-013 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs), [PE:05](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/scale-partition) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 3 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
