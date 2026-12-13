---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Cost Management standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Cost Management.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-001 | Must | Restrict cost export destinations to approved storage access paths. | Cost data may reveal sensitive business operations. | Inspect export storage network configuration and supported service connectivity. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-002 | Must | Grant budget, export and billing access at the minimum supported scope. | Billing reports may disclose expenditure across business units. | Inspect Azure and billing role assignments and denied-access tests. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-003 | Must | Protect cost export data in transit and at rest. | Cost records may include resource names and business metadata. | Inspect export destination protection and access controls. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-004 | Must | Define export delivery and reporting freshness requirements. | Missing or stale exports can conceal financial issues. | Inspect export schedule, data freshness and rerun procedure. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-005 | Must | Retain required cost history before billing or subscription scope changes. | A scope change may affect access to historical data. | Inspect protected exports and successful historical report reconstruction. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-006 | Must | Test budget alert delivery to accountable recipients. | A configured budget does not stop consumption or guarantee notification response. | Inspect actual and forecast alert settings and tested notification delivery. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-007 | Must | Review privileged export and billing access changes. | Unauthorised exports can disclose sensitive cost data. | Inspect audit events, recipient changes and response ownership. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-008 | Must | Review budget expiry dates before the next reporting period. | Expired budgets are automatically removed. | Inspect active budget inventory and renewal schedule. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-009 | Must | Record versions of allocation rules before changing chargeback or showback reporting. | Unrecorded changes make periods difficult to compare. | Inspect approved allocation logic, effective dates and reconciliation results. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| COST-STD-010 | Must | Set spending alerts against approved actual and forecast budget targets. | Unmonitored consumption can exceed the approved budget. | Inspect scoped budgets, recipient ownership and action procedures. | Approved exception only | Our choice |
| COST-STD-011 | Must | Check allocated and unallocated charges against the approved billing basis. | Unassigned or double-counted charges undermine accountability. | Inspect allocation rules, actual or amortised basis and invoice reconciliation. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| COST-STD-001 | You set it | Not checked | None | Confirm that the selected export service can write without account keys. Reconcile BLOB-STD-001 and GR-001 before considering a trusted services exception. Verify a fresh object at the restricted destination and deny other writers. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| COST-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| COST-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| COST-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| COST-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| COST-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails) |
| COST-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| COST-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| COST-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| COST-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails) |
| COST-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 4 |
| Cost Optimization | 4 |
| Operational Excellence | 3 |
| Performance Efficiency | 1 |
