---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Management groups and subscriptions standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Management groups and subscriptions.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

Not applicable: Management groups and subscriptions are governance scopes. Connectivity and segmentation are enforced on their workload resources.

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-001 | Must | Restrict management group creation and hierarchy changes to approved platform roles. | Uncontrolled hierarchy changes may weaken governance inheritance. | Inspect tenant hierarchy settings, roles and denied unauthorised changes. | Approved exception only | Our choice |
| MGS-STD-002 | Must | Restrict privileged management group access to approved administrative identities. | Inherited roles can grant access across many subscriptions. | Inspect direct and inherited roles, access reviews and elevation controls. | Approved exception only | Our choice |

## Encryption

Not applicable: The hierarchy has no workload data-encryption setting. Data, state and logs must follow the applicable resource controls.

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-003 | Must | Check inherited governance before placing critical subscriptions in a management group. | Unexpected inherited controls may block deployment or recovery. | Inspect effective policy and access and representative recovery-path tests. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/governance/management-groups/overview) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-004 | Must | Retain the approved hierarchy, placement and governance configuration in version control. | Incorrect moves may require reconstructing inherited controls. | Inspect configuration history and tested reconciliation or restoration plan. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-005 | Must | Collect subscription activity and service health signals at approved destinations. | Missed events may conceal incidents or unauthorised governance changes. | Inspect export settings, health alerts and tested notification routing. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-006 | Must | Review subscription transfers and privileged hierarchy changes for unauthorised activity. | A transfer may bypass enterprise access or governance boundaries. | Inspect change audit records, alert ownership and response procedures. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-007 | Must | Place new subscriptions through an approved vending and placement process. | Uncontrolled creation can leave subscriptions outside guardrails. | Inspect subscription inventory, default placement, owner and baseline acceptance evidence. | Approved exception only | Our choice |
| MGS-STD-008 | Should | Use management groups based on governance requirements rather than organisational reporting lines. | An overly complex tree makes policy and role inheritance difficult to reason about. | Inspect hierarchy design and rationale for each management group. | Record why | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-009 | Must | Review effective policy and access before moving a subscription. | Inherited conditions change with placement. | Inspect current and target inheritance, impacted workloads and authorised rollback plan. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/governance/management-groups/overview) |
| MGS-STD-010 | Must | Require approved handling of identities and historical cost data before directory transfers. | Transfer can disrupt access and reporting continuity. | Inspect impact assessment, exports and tested post-transfer access procedure. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| MGS-STD-011 | Must | Assign a cost owner and allocation method to each subscription. | Unowned subscriptions create unaccountable consumption. | Inspect owner metadata, budget coverage and cost allocation reports. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| MGS-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| MGS-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| MGS-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| MGS-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| MGS-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| MGS-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| MGS-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| MGS-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks), [RE:01](https://learn.microsoft.com/en-us/azure/well-architected/reliability/simplify) |
| MGS-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| MGS-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| MGS-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 3 |
| Cost Optimization | 1 |
| Operational Excellence | 6 |
| Performance Efficiency | 1 |
