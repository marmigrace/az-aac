---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# DDoS Protection standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision DDoS Protection.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-001 | Must | Record protection status for every public IP in the approved inventory. | Unknown entry points may escape paid mitigation. | Inventory names owner, address, resource type, eligible tier and effective protection or residual risk. | None | Approved exception only | Our choice |
| DDOS-STD-002 | Must | Remove public IP addresses without an approved exposure requirement. | Unnecessary exposure adds attack surface. | Compare addresses with the approved traffic matrix and private alternatives. | None | Approved exception only | Our choice |
| DDOS-STD-003 | Must | Choose a supported protection tier for each eligible public IP. | Infrastructure protection does not provide the same capabilities as paid tiers. | Verify the actual IP Protection setting or network plan association and support per address. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison) |
| DDOS-STD-004 | Must | Record compensating controls for unsupported public ingress paths.<br>Applies when: The service cannot use the required tier. | Unsupported services cannot inherit paid protection by assumption. | Review eligibility and verify alternative ingress or accepted residual risk. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-005 | Must | Restrict protection plan and association changes to authorised network roles. | A privileged change can remove mitigation. | Review assignments and test denial for a reader. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-006 | Must | Protect exported mitigation records under the destination data protection baseline.<br>Applies when: Mitigation records are exported. | Attack telemetry may expose network information. | Verify transport, encryption and reader access at the destination. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-007 | Must | Plan application capacity against [your: attack and availability targets]. | Network mitigation alone does not prove application availability. | Record application bottlenecks, scaling criteria and tested capacity. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-008 | Must | Rehearse the approved DDoS incident response procedure. | Mitigation status does not prove application recovery. | Record escalation, mitigation review, measured recovery and owner acceptance. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-009 | Must | Configure an attack-status metric alert for every protected public IP. | An undelivered alert delays response. | Check Under DDoS attack or not, Maximum aggregation, threshold at least 1 and tested action group. | `1`<br>Input `attack_indicator_threshold`<br>Our choice: The indicator reports an attack at 1. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/ddos-protection/alerts) |
| DDOS-STD-010 | Should | Collect supported mitigation reports and flow logs at an approved destination. | Missing records limit incident investigation. | Verify diagnostic categories, retention and receipt of representative data. | None | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-011 | Must | Use a web application firewall where application-layer threat mitigation is required.<br>Applies when: Exposed HTTP services require inspection. | Network DDoS protection does not replace HTTP request inspection. | Test selected web controls using approved safe fixtures. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-012 | Must | Review protection eligibility before replacing a public IP or changing its tier. | A replacement may lose the previous protection configuration. | Record resource support, region, SKU and effective protection after replacement. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-013 | Must | Test effective protection after a plan association change. | Configuration drift can silently remove coverage. | Compare live protected IP status with approved inventory and owning configuration. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DDOS-STD-014 | Must | Record the paid tier selection against [your: DDoS budget]. | The tiers have different charges and included features. | Compare protected IP count, required features and approved estimate. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison) |
| DDOS-STD-015 | Must | Tag supported protection resources using the required GR-003 keys. | Missing ownership and cost data prevent allocation. | Inspect cost_centre, owner, environment and data_classification where supported. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| DDOS-STD-001 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | Scope: Azure DDoS IP Protection and Network Protection. Infrastructure protection, unsupported endpoints and HTTP-layer mitigation are distinct. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline) |
| DDOS-STD-002 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DDOS-STD-003 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| DDOS-STD-004 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline) |
| DDOS-STD-005 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| DDOS-STD-006 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| DDOS-STD-007 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| DDOS-STD-008 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [SE:12](https://learn.microsoft.com/en-us/azure/well-architected/security/incident-response) |
| DDOS-STD-009 | [ddos-protection](../../infra/terraform/modules/networking/ddos-protection) | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/ddos-protection/tests/baseline.tftest.hcl) | Reconcile the supplied IP inventory against all protected addresses and verify notification delivery. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DDOS-STD-010 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DDOS-STD-011 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| DDOS-STD-012 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DDOS-STD-013 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| DDOS-STD-014 | You set it | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| DDOS-STD-015 | [ddos-protection](../../infra/terraform/modules/networking/ddos-protection) | Not checked | [ddos-protection-operations.md](../../architecture/runbooks/ddos-protection-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/ddos-protection/tests/baseline.tftest.hcl) | Verify deployed protection and alert tags against the approved cost catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 12 |
| Cost Optimization | 2 |
| Operational Excellence | 4 |
| Performance Efficiency | 3 |
