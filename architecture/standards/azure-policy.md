---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Azure Policy standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Azure Policy.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

Not applicable: Policy definitions and assignments do not constitute workload network endpoints. Policies that govern networking must be tested against the affected resource standards.

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-001 | Must | Restrict policy assignment and exemption permissions to approved governance roles. | An unauthorised assignment or exemption can affect many workloads. | Inspect direct and inherited role assignments and denied operator tests. | Approved exception only | Our choice |
| POL-STD-002 | Must | Grant remediation identities only permissions needed by approved policy actions.<br>Applies when: Where managed identity remediation is used. | Broad remediation access can modify unrelated resources. | Inspect role assignments, action scope and negative tests. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-003 | Must | Check protection of policy parameters and exported compliance records. | Compliance evidence and parameters may contain sensitive data. | Inspect parameter content, provider encryption assurance and export storage protection. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/governance/policy/overview) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-004 | Must | Test policy impact against critical workload deployment and recovery paths. | An enforcing policy may block recovery operations. | Inspect representative deployment and recovery tests before enforcing at broader scopes. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-005 | Must | Retain versioned policy definitions, assignments and exemptions. | Incorrect governance changes may require configuration restoration. | Inspect source versions, scope inventory and tested restoration of a prior configuration. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-006 | Must | Monitor policy evaluation failures and overdue exemptions. | A compliance status may be stale or omit failed evaluations. | Inspect evaluation timestamps, noncompliance reports and expiry alert delivery. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-007 | Must | Require documented approval with review dates for policy exemptions. | Uncontrolled exceptions can bypass preventive controls. | Inspect exemption scope, justification, owner, expiry and review records. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-008 | Must | Review policy aliases, effects and definition versions against supported resource types. | Obsolete aliases or versions can silently invalidate expected enforcement. | Inspect definition inventory and current alias or provider support. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-009 | Must | Test new policy assignments in non-enforcing or isolated scopes before wider enforcement. | Policy rules evaluate resources within their assignment scope. | Inspect representative compliant and noncompliant tests, evaluation timing and scope review. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/governance/policy/overview) |
| POL-STD-010 | Must | Require explicit approval before remediation that modifies existing resources. | Automatic changes may alter critical configuration. | Inspect tested remediation plan, affected inventory and rollback procedure. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| POL-STD-011 | Must | Review costs of resources deployed or changed by policy effects. | Remediation and diagnostics can create unexpected consumption. | Inspect cost assessment, affected scopes and accountable budget owners. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| POL-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| POL-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| POL-STD-003 | You set it | Not checked | None | Inspect policy parameters and exported records for sensitive values. Require the destination owner to show the encryption configuration, key authority and access restrictions. Stop if the destination or provider evidence is missing. The Policy overview alone is insufficient. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| POL-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| POL-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| POL-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| POL-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline) |
| POL-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| POL-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| POL-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| POL-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 6 |
| Cost Optimization | 1 |
| Operational Excellence | 6 |
| Performance Efficiency | 1 |
