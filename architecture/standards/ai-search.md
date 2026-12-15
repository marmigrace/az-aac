---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# AI Search standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision AI Search.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-001 | Must | Disable public search endpoint access where the selected service supports private connectivity. | Public query endpoints increase exposure. | Inspect network settings, private DNS and allowed and denied client tests. | `false`<br>Input `public_network_access`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |
| SEA-STD-002 | Must | Restrict indexer connectivity to approved source and enrichment services.<br>Applies when: When indexers are used. | Private query access alone does not secure indexing paths. | Inspect source network and authentication configuration and denied source tests. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-003 | Must | Use Entra role-based authentication for search clients. | Shared API keys weaken access accountability. | Inspect service authentication settings and verify data-plane role-based requests. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/search/search-security-rbac) |
| SEA-STD-004 | Must | Disable API-key authentication where all approved clients support Entra roles. | Service keys can grant excessive data-plane access. | Verify rejected key-authenticated requests and successful approved identity access. | `false`<br>Input `local_auth`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Approved exception only | Our choice |
| SEA-STD-005 | Must | Test document-level access restrictions independently of service role assignments.<br>Applies when: Where documents have different access entitlements. | A valid service caller may retrieve documents outside the intended user scope. | Run representative allowed and denied document retrieval tests. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/search/search-security-rbac) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-006 | Must | Protect indexed content and source connections to the approved encryption baseline. | Searchable content may duplicate sensitive source data. | Inspect data classification, transport, service encryption and key requirements. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-007 | Must | Set replica and partition counts against agreed availability and query objectives. | Insufficient capacity can disrupt indexing or query service. | Inspect tier limits, redundancy and representative load and failure tests. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-008 | Must | Rehearse rebuilding critical indexes from authoritative data. | Index deletion or corruption may require a full reload. | Inspect versioned schema, source inventory and measured rebuild result. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-009 | Must | Alert on indexing failures, query errors and sustained capacity pressure. | Silent indexing errors can return incomplete results. | Inspect service metrics, indexer results and tested alert delivery. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-010 | Must | Review abnormal retrieval patterns and privileged configuration changes. | Compromised callers can extract large volumes of content. | Inspect threat detections and security response ownership. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-011 | Must | Require approval of search API versions and knowledge capabilities before production use. | Preview or retiring interfaces may change behaviour. | Inspect supported API inventory and migration plan. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-012 | Must | Test schema changes against representative search results before switching production queries. | Schema changes can break query contracts or require reindexing. | Inspect versioned index configuration, result comparison and rollback evidence. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SEA-STD-013 | Must | Review index storage and query capacity against measured demand. | Overprovisioning wastes capacity while underprovisioning increases throttling. | Inspect storage, query load, capacity and cost reports. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| SEA-STD-001 | [ai-search](../../infra/terraform/modules/ai/ai-search) | GR-001 | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-search/tests/baseline.tftest.hcl), [GR_001_aisearch_network.py](../../infra/policy-as-code/checkov/ai-search/checks/GR_001_aisearch_network.py), [GR_001.rego](../../infra/policy-as-code/opa/ai-search/GR_001.rego), [GR_001_test.rego](../../infra/policy-as-code/opa/ai-search/GR_001_test.rego), [GR-001-ai-search-public-access.json](../../infra/policy-as-code/azure-policy/ai-search/GR-001-ai-search-public-access.json) | GR-001 checks public access only. Confirm private DNS, endpoint approval and denied public requests. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| SEA-STD-002 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| SEA-STD-003 | [ai-search](../../infra/terraform/modules/ai/ai-search) | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-search/tests/baseline.tftest.hcl) | The plan checks identity and authentication settings. Verify index permissions and the effective data-plane identity separately. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| SEA-STD-004 | [ai-search](../../infra/terraform/modules/ai/ai-search) | GR-004 | [GR_004_ai_search_local_auth.py](../../infra/policy-as-code/checkov/ai-search/checks/GR_004_ai_search_local_auth.py), [GR_004.rego](../../infra/policy-as-code/opa/ai-search/GR_004.rego), [GR_004_test.rego](../../infra/policy-as-code/opa/ai-search/GR_004_test.rego), [GR-004-ai-search-local-auth.json](../../infra/policy-as-code/azure-policy/ai-search/GR-004-ai-search-local-auth.json), [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-search/tests/baseline.tftest.hcl) | The plan disables local authentication. Prove that a key-only request fails and an authorised Entra request succeeds. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| SEA-STD-005 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| SEA-STD-006 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| SEA-STD-007 | [ai-search](../../infra/terraform/modules/ai/ai-search) | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md), [baseline.tftest.hcl](../../infra/terraform/modules/ai/ai-search/tests/baseline.tftest.hcl) | The plan checks bounded unit counts. Confirm quota, performance and recovery with representative demand. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| SEA-STD-008 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| SEA-STD-009 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| SEA-STD-010 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| SEA-STD-011 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:04](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/tools-processes), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| SEA-STD-012 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| SEA-STD-013 | You set it | Not checked | [search-standard.md](../../architecture/patterns/ai/search-standard.md), [ai-search.md](../../architecture/runbooks/ai-search.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:05](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/scale-partition) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 8 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 4 |
