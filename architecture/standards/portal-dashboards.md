---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Portal dashboards standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Portal dashboards.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

Not applicable: Dashboard access is through the Azure portal and the underlying services. No independent dashboard network boundary is specified here.

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PD-STD-001 | Must | Grant shared dashboard read and edit access to separate approved groups. | Unrestricted editors can alter operational views. | Inspect resource and inherited roles and test editor and reader access. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboards) |
| PD-STD-002 | Must | Check underlying telemetry access independently of dashboard permissions. | Dashboard sharing does not establish entitlement to every data source. | Test allowed and denied access to each protected data source. | Approved exception only | Our choice |

## Encryption

Not applicable: Protection of queried data belongs to its source service. The dashboard definition must not contain secrets.

## Resilience

Not applicable: Dashboard definitions are recoverable configuration. Availability and redundancy of underlying telemetry services belong to their standards.

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PD-STD-003 | Must | Retain shared dashboard definitions in version control. | Accidental changes or deletion can remove operational views. | Inspect source definition and successful redeployment to a test scope. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PD-STD-004 | Must | Configure independent alerts for critical conditions shown on dashboards. | A dashboard is not a reliable substitute for alert delivery. | Inspect linked alert rules and tested notification delivery. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PD-STD-005 | Must | Keep secrets and sensitive operational details out of dashboard tiles. | Dashboard content may be visible to a wider audience than underlying data. | Inspect tile content, embedded links and approved data classification. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PD-STD-006 | Must | Assign each shared dashboard an accountable owner with a review schedule. | Stale dashboards can mislead operators. | Inspect ownership records and periodic review of queries and links. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PD-STD-007 | Must | Test dashboard definition changes against the intended data sources. | Incorrect queries can conceal failures or distort operational decisions. | Inspect reviewed definition and representative query results. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PD-STD-008 | Should | Review dashboard query demand and dependent telemetry charges. | Frequent or expensive queries can increase underlying service costs. | Inspect query usage where available and dependent cost records. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| PD-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| PD-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| PD-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| PD-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| PD-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| PD-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| PD-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| PD-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 3 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 1 |
