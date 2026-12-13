---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# AI services standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision AI services.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-001 | Must | Disable public access to AI services accounts where private access is supported. | Public APIs increase exposure to unauthorised callers. | Inspect account network settings and verify private DNS and denied public access. | `false`<br>Input `public_network_access`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |
| AIS-STD-002 | Must | Restrict service outbound data paths to approved destinations. | API inputs or results may leave approved trust boundaries. | Inspect service-specific outbound capabilities and tested dependency paths. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-003 | Must | Use Entra authentication for each supported API. | Shared subscription keys weaken accountability and revocation. | Inspect API authentication capability and approved identity request tests. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/ai-services/authentication) |
| AIS-STD-004 | Must | Disable local authentication where supported by every approved client. | Retained keys can bypass identity-only access design. | Inspect account authentication settings and verify rejected key requests. | `false`<br>Input `local_auth`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-005 | Must | Check approved encryption and processing locations for each API. | Data handling and retention vary by AI service and feature. | Inspect processing, retention, transport and key custody evidence. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-006 | Must | Define API capacity and failure handling against workload objectives. | Service quotas or regional outages can interrupt dependent workloads. | Inspect quota and load tests and approved failover design. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-007 | Must | Test recovery of critical custom models and configuration.<br>Applies when: Where custom models or persistent configuration are used. | Not every model or account can be reconstructed from service backups. | Inspect supported export or retraining method and measured recovery. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-008 | Must | Alert on service errors, latency and quota pressure. | Unobserved API degradation affects consumers. | Inspect metrics, logs and alert delivery without exposing sensitive payloads. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-009 | Must | Review abnormal API consumption and privileged account changes. | Compromised credentials can disclose data or incur costs. | Inspect detection rules and tested alert ownership. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-010 | Must | Check each AI API version and feature lifecycle before production adoption. | Retirement or preview changes may break API contracts. | Inspect inventory, support dates and migration plan. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-011 | Must | Test API or custom model changes against approved acceptance criteria. | Output quality or data handling may change unexpectedly. | Inspect evaluation results and rollback or retraining evidence. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AIS-STD-012 | Must | Assign consumption and commitment costs to accountable API consumers. | Shared accounts may obscure cost and quota attribution. | Inspect account or API-level usage, allocation and budget reviews. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| AIS-STD-001 | [ai-services](../../infra/terraform/modules/ai/ai-services) | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/ai/ai-services/tests/requirements.tftest.hcl) | Test denied public access and private resolution for Document Intelligence. Policy enforcement remains unverified. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AIS-STD-002 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AIS-STD-003 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AIS-STD-004 | [ai-services](../../infra/terraform/modules/ai/ai-services) | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/ai/ai-services/tests/requirements.tftest.hcl) | Verify all Document Intelligence clients support identity authentication and refuse key requests. Policy enforcement remains unverified. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| AIS-STD-005 | You set it | Not checked | [GR_010_location.py](../../infra/policy-as-code/checkov/ai-services/checks/GR_010_location.py), [GR_010.rego](../../infra/policy-as-code/opa/ai-services/GR_010.rego), [GR_010_test.rego](../../infra/policy-as-code/opa/ai-services/GR_010_test.rego), [GR-010-location.json](../../infra/policy-as-code/azure-policy/ai-services/GR-010-location.json), [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | GR-010 checks the account location. Verify API processing, storage and retention separately. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| AIS-STD-006 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| AIS-STD-007 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AIS-STD-008 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| AIS-STD-009 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| AIS-STD-010 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| AIS-STD-011 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AIS-STD-012 | You set it | Not checked | [ai-services-operations.md](../../architecture/runbooks/ai-services-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:05](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/get-best-rates) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
