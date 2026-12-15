---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Microsoft Foundry standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Microsoft Foundry.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-001 | Must | Disable public access to Foundry resource endpoints where supported. | Public model endpoints increase exposure. | Inspect selected resource network settings and test private client and dependency paths. | `false`<br>Input `public_network_access`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |
| FND-STD-002 | Must | Restrict agent and tool outbound paths to approved destinations.<br>Applies when: When agent capabilities are enabled. | Agents may disclose data through unintended tools or endpoints. | Inspect tool inventory, destination controls and denied egress tests. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-003 | Must | Assign project and deployment access at the narrowest supported scope. | Shared resources may expose other consumers through broad roles. | Inspect resource and project roles and test denied cross-project access. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry) |
| FND-STD-004 | Must | Use managed identities for supported model and dependency authentication. | Long-lived keys may expose multiple projects. | Inspect role grants, endpoint authentication and credential-free request tests. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-005 | Must | Check data protection for every selected deployment and tool. | Model processing and state may cross approved data boundaries. | Inspect approved processing locations, retention, transport and encryption arrangements. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-006 | Must | Define model capacity and failure behaviour against workload objectives. | Model quotas and regional availability can interrupt consumers. | Inspect approved deployment types, load tests and explicit fallback behaviour. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-007 | Must | Retain reproducible model and agent configuration outside the runtime resource. | Deletion or retirement may require reconstruction. | Inspect versioned definitions and rebuild tests, including dependent state stores. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-008 | Must | Collect inference health, usage and safety telemetry without unnecessary sensitive content. | Unmonitored failures or prompt logging can expose data. | Inspect diagnostic configuration, redaction and tested alerts. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-009 | Must | Test agent permissions and model safety controls against approved misuse scenarios.<br>Applies when: When agents or generative models are used. | Untrusted instructions may bypass intended application boundaries. | Inspect negative tests for prompt injection, unsafe tool calls and unauthorised data access. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-010 | Must | Use approved supported model versions and deployment types. | Version retirement and unsupported previews can disrupt production. | Inspect model inventory, lifecycle dates and approved replacement plans. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-011 | Must | Require approval of model, content safety and agent tool changes before production rollout. | Behaviour changes can weaken security or application quality. | Inspect evaluation results and explicit rollback or replacement plan. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-STD-012 | Must | Assign model usage and capacity costs to each accountable consumer. | Shared quotas and usage can conceal cost drivers. | Inspect consumption reports, quota allocations and alert thresholds. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| FND-STD-001 | [microsoft-foundry](../../infra/terraform/modules/ai/microsoft-foundry) | GR-001 | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl), [GR_001_foundry_network.py](../../infra/policy-as-code/checkov/microsoft-foundry/checks/GR_001_foundry_network.py), [GR_001.rego](../../infra/policy-as-code/opa/microsoft-foundry/GR_001.rego), [GR_001_test.rego](../../infra/policy-as-code/opa/microsoft-foundry/GR_001_test.rego), [GR-001-microsoft-foundry-public-access.json](../../infra/policy-as-code/azure-policy/microsoft-foundry/GR-001-microsoft-foundry-public-access.json) | GR-001 checks public access only. Verify private DNS, endpoint approval, bypass and denied requests. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| FND-STD-002 | You set it | Not checked | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| FND-STD-003 | You set it | Not checked | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| FND-STD-004 | [microsoft-foundry](../../infra/terraform/modules/ai/microsoft-foundry) | Not checked | [GR_004_microsoft_foundry_local_auth.py](../../infra/policy-as-code/checkov/microsoft-foundry/checks/GR_004_microsoft_foundry_local_auth.py), [GR_004.rego](../../infra/policy-as-code/opa/microsoft-foundry/GR_004.rego), [GR_004_test.rego](../../infra/policy-as-code/opa/microsoft-foundry/GR_004_test.rego), [GR-004-microsoft-foundry-local-auth.json](../../infra/policy-as-code/azure-policy/microsoft-foundry/GR-004-microsoft-foundry-local-auth.json), [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl) | GR-004 checks local authentication only. Verify the system identities, grants and credential-free access to each dependency. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| FND-STD-005 | You set it | Not checked | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| FND-STD-006 | [microsoft-foundry](../../infra/terraform/modules/ai/microsoft-foundry) | Not checked | [check_ai_deployment.py](../../scripts/check_ai_deployment.py), [test_ai_deployment.py](../../scripts/tests/test_ai_deployment.py), [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl) | Optional deployment capacity is explicit. Confirm headroom, throttle handling and failure behaviour under representative load. | [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| FND-STD-007 | You set it | Not checked | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| FND-STD-008 | You set it | Not checked | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| FND-STD-009 | You set it | Not checked | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| FND-STD-010 | [microsoft-foundry](../../infra/terraform/modules/ai/microsoft-foundry) | Not checked | [check_ai_deployment.py](../../scripts/check_ai_deployment.py), [test_ai_deployment.py](../../scripts/tests/test_ai_deployment.py), [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl) | The optional deployment pins a version and type. Check support, approval, retirement and replacement evidence separately. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| FND-STD-011 | You set it | Not checked | [check_ai_deployment.py](../../scripts/check_ai_deployment.py), [test_ai_deployment.py](../../scripts/tests/test_ai_deployment.py), [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl) | The plan checks a supplied safety policy name only. The owner must approve the model, policy and any future tool changes. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| FND-STD-012 | You set it | Not checked | [foundry-standard.md](../../architecture/patterns/ai/foundry-standard.md), [microsoft-foundry.md](../../architecture/runbooks/microsoft-foundry.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl) | Zero deployments by default does not allocate costs. Reconcile capacity and usage with consumer budgets and alerts. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 3 |
