---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Database watcher (retiring) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Database watcher (retiring).

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-001 | Must | Restrict remaining watcher and data store paths until offboarding completes. | Unneeded access may expose retained database telemetry. | Inspect existing paths, store network controls and removal records without changing frozen watchers. | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-002 | Must | Restrict access to retained database monitoring history. | Telemetry can reveal database activity and sensitive operational information. | Inspect reader roles and deny tests for the retained data store. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-003 | Must | Protect retained watcher data and exports using approved encryption. | Exported monitoring history may contain sensitive information. | Inspect store encryption, transport and archive access controls. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-004 | Must | Test replacement monitoring before the watcher stops collecting data. | A monitoring gap could conceal database incidents. | Compare representative health signals and alert coverage across both solutions. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-005 | Must | Retain required monitoring history outside stores scheduled for deletion. | Store deletion may permanently remove required evidence. | Inspect retention agreement, exported history and representative retrieval tests. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-006 | Must | Test replacement alert delivery before removing existing watcher alerts. | Old rules may remain active after retirement or stop providing useful signals. | Inspect alert mappings and test replacement notifications before removal. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-007 | Must | Review watcher identity and retained store access during offboarding. | Unused identities and permissions may retain access to monitored databases. | Inspect revocation and residual access tests after cutover. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-008 | Must | Block new adoption of Database watcher. | The service is retiring and new resources or edits are unavailable. | Inspect the resource inventory and verify that no new dependency is approved. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview) |
| DW-STD-009 | Must | Set a migration completion date before the published retirement date. | Monitoring collection will cease at retirement. | Inspect dated migration plan, owner and replacement acceptance evidence. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-010 | Must | Remove obsolete watcher dependencies only after confirming they are not shared. | Premature removal may disrupt other workloads or destroy evidence. | Inspect dependency inventory, approved cutover and deletion record. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| DW-STD-011 | Must | Check residual charges for data stores, archives, and alerts after migration. | Residual resources may continue generating costs. | Inspect post-cutover inventory and billing review. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| DW-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DW-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| DW-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| DW-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| DW-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DW-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| DW-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| DW-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| DW-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| DW-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| DW-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 4 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 1 |
