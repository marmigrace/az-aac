---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Power Platform standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Power Platform.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-001 | Must | Restrict Power Platform connections to approved Azure and external destinations. | Uncontrolled connector paths can bypass network boundaries. | Inspect connector allowlists, private connectivity support and denied-path tests. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-002 | Must | Separate production environments from the default and development environments. | Mixed environment permissions expose production data and configuration. | Inspect environment inventory, ownership and access assignments. | Approved exception only | Our choice |
| PP-STD-003 | Must | Use accountable non-personal identities for production connections where supported. | Personal connections may fail when a user leaves. | Inspect connector authentication, ownership, credential lifecycle and fallback approval. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-004 | Must | Protect sensitive data in connector traffic and flow run history. | Run records may expose credentials or business data. | Inspect transport, data storage and secure input and output settings where supported. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-005 | Must | Define service limits and dependency failure handling for critical apps and flows. | Capacity exhaustion or connector outage can interrupt business operations. | Inspect workload targets, dependency map and load or failure tests. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-006 | Must | Test recovery of critical environments, solution definitions and data. | Solution exports alone may not contain business data. | Inspect backup scope, solution exports and representative restore results. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-007 | Must | Collect tenant audit and critical flow health signals. | Unobserved configuration changes and run failures delay response. | Inspect audit access, failure telemetry and tested alerts. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-008 | Must | Restrict connector combinations through approved environment data policies. | Cross-group connector use can facilitate unintended data transfer. | Inspect effective data policies and negative transfer tests. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-009 | Must | Check connector support and licence requirements before adoption. | Premium or retiring capabilities may alter cost and availability. | Inspect connector inventory, entitlement and lifecycle review. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-010 | Must | Test data policy changes against affected apps and flows before broad enforcement. | A violation may suspend existing workloads. | Inspect impact assessment, test environment results and staged rollout approval. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| PP-STD-011 | Must | Assign environment capacity and licence costs to accountable owners. | Shared capacity and premium connectors can conceal costs. | Inspect capacity usage, licence allocation and budget review. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| PP-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| PP-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| PP-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| PP-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| PP-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| PP-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| PP-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| PP-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| PP-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| PP-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| PP-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:05](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/get-best-rates), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 5 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 3 |
