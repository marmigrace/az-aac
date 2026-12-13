---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# AI gateway standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision AI gateway.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-001 | Must | Restrict model backend access to approved gateway and operational paths. | Direct client access can bypass gateway policy and quotas. | Inspect backend access rules and test unauthorised direct requests. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-002 | Must | Authenticate each gateway consumer with a distinct approved identity. | Shared caller identities prevent reliable usage attribution and revocation. | Inspect authentication policy and denied unauthenticated requests. | Approved exception only | Our choice |
| AIG-STD-003 | Must | Use narrowly scoped backend identities or approved protected credentials. | Gateway compromise could expose every model backend. | Inspect backend role scope, credential storage and rotation evidence. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-004 | Must | Protect model traffic and diagnostic content to the approved data classification. | Prompts and outputs may contain sensitive data. | Verify encrypted transport, logging redaction and authorised diagnostic access. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-005 | Must | Define explicit model routing and failover behaviour for each exposed API. | Silent substitution can change model output or data processing location. | Inspect backend map, approved regions and tested outage behaviour. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-006 | Must | Retain versioned gateway policies and backend mappings. | A configuration error may require rapid reconstruction. | Inspect source-controlled policies and a tested rollback or rebuild. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-007 | Must | Collect per-consumer usage, latency and gateway error signals. | Unattributed failures and consumption impede operations. | Inspect telemetry dimensions, alert delivery and representative requests. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-008 | Must | Test gateway policies against unauthorised model access and policy bypass. | Malicious requests can defeat intended safeguards. | Inspect negative tests for routing, limits and credential handling. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-009 | Must | Check AI gateway capabilities against the selected APIM tier. | Required capabilities may be unavailable on the selected tier. | Inspect supported policy inventory and tier assessment. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-010 | Must | Test policy and backend model changes with representative inference requests before approval. | Routing changes can alter application behaviour or residency. | Inspect reviewed policy diff and regression results. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| AIG-STD-011 | Must | Set per-consumer token or request limits against agreed consumption targets. | Uncontrolled usage can cause cost spikes or contention. | Inspect applicable policies and test enforcement, including streaming and retries. | Approved exception only | Our choice |
| AIG-STD-012 | Must | Check gateway usage against actual provider billing. | Gateway token metrics do not establish a hard spending cap. | Inspect usage reports and billing reconciliation with accountable owners. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| AIG-STD-001 | You set it | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md) | Policy attachment cannot restrict the direct provider path. Check network and model permissions with the backend owner. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AIG-STD-002 | [ai-gateway](../../infra/terraform/modules/ai/ai-gateway) | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl), [check_policy.py](../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py) | Check the effective inherited policy and demonstrate token rejection before backend contact. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AIG-STD-003 | [ai-gateway](../../infra/terraform/modules/ai/ai-gateway) | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl), [check_policy.py](../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py) | The policy requests a managed identity token. Verify the scope of the backend grant and denial without that identity. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| AIG-STD-004 | [ai-gateway](../../infra/terraform/modules/ai/ai-gateway) | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl), [check_policy.py](../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py) | The child uses HTTPS without local body capture. Inspect inherited policies and all diagnostic destinations for disclosure. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| AIG-STD-005 | [ai-gateway](../../infra/terraform/modules/ai/ai-gateway) | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl), [check_policy.py](../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py) | The child specifies one route. Test for inherited retries, substitutions and unexpected redirects during failure. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| AIG-STD-006 | You set it | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| AIG-STD-007 | You set it | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl), [check_policy.py](../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py) | The child emits admitted requests by API. Correlate the sole client with usage, latency, gateway errors and alerts at the service. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| AIG-STD-008 | You set it | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md), [check_policy.py](../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| AIG-STD-009 | You set it | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| AIG-STD-010 | You set it | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AIG-STD-011 | [ai-gateway](../../infra/terraform/modules/ai/ai-gateway) | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl), [check_policy.py](../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py) | The policy sets request windows for one client. Test distributed enforcement, retries, streaming and token spend. | [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| AIG-STD-012 | You set it | Not checked | [gateway-standard.md](../../architecture/patterns/ai/gateway-standard.md), [ai-gateway.md](../../architecture/runbooks/ai-gateway.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 5 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 3 |
