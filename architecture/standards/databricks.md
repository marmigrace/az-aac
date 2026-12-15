---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Databricks standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Databricks.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-001 | Must | Use private workspace access where supported by the selected deployment. | Public workspace endpoints increase exposure. | Inspect inbound connectivity and DNS from approved client networks. | None | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | [Our choice](https://learn.microsoft.com/en-us/azure/databricks/security/) |
| DBX-STD-002 | Must | Restrict classic compute network access to approved dependencies. | Uncontrolled compute egress enables exfiltration. | Inspect compute network design, effective rules and denied egress tests. | None | Approved exception only | Our choice |
| DBX-STD-003 | Must | Require approval of serverless network controls before enabling serverless workloads. | Classic network settings may not govern serverless compute. | Inspect serverless connectivity, egress policy and negative tests. | `false`<br>Input `serverless_approved`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/databricks/security/) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-004 | Must | Assign Unity Catalog privileges at the narrowest required scope. | Broad data grants can expose unrelated datasets. | Export catalog, schema and object permissions and test denied access. | None | Approved exception only | Our choice |
| DBX-STD-005 | Must | Use managed identities for supported access to Azure storage. | Long-lived credentials increase exposure. | Inspect access connectors, storage grants and authentication logs. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-006 | Must | Protect workspace data and external storage using approved encryption. | Sensitive datasets may be exposed if keys are mismanaged. | Inspect data locations, encryption settings and key recovery obligations. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-007 | Must | Define compute and workspace availability against agreed workload objectives. | A shared workspace or compute failure can interrupt multiple pipelines. | Review region and zone design, capacity and failure tests. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-008 | Must | Test restoration of critical data and workspace definitions. | Source code alone does not restore datasets or governance metadata. | Recreate a representative workload and verify data access and results. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-009 | Must | Collect workspace audit events and job health telemetry centrally. | Privileged changes and failed workloads can go unnoticed. | Verify audit events, job metrics and tested alert delivery. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-010 | Must | Review unusual privileged access and data movement. | Compromised identities may extract large datasets. | Inspect detection rules, tested alerts and investigation ownership. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-011 | Must | Restrict compute runtimes to supported approved versions. | Outdated runtimes increase vulnerability and compatibility risks. | Inspect compute policies, runtime inventory and lifecycle review. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-012 | Must | Deploy notebooks and infrastructure through reviewed versioned deployment. | Ad hoc changes undermine reproducibility. | Inspect code review, release evidence and rollback or restore test. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DBX-STD-013 | Must | Set compute scaling and termination policies for eligible workloads. | Unbounded compute creates excessive cost and contention. | Inspect cluster and warehouse policies, usage attribution and performance metrics. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| DBX-STD-001 | [databricks](../../infra/terraform/modules/data/databricks) | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/databricks/tests/baseline.tftest.hcl) | Verify private API access and the separate browser authentication path. Policy enforcement remains unverified. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DBX-STD-002 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DBX-STD-003 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Apply the serverless check only when serverless compute is proposed. Verify prior approval, allowed destinations and a denied outbound request. The classic profile supplies no serverless evidence. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DBX-STD-004 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| DBX-STD-005 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| DBX-STD-006 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| DBX-STD-007 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| DBX-STD-008 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DBX-STD-009 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DBX-STD-010 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DBX-STD-011 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| DBX-STD-012 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| DBX-STD-013 | You set it | Not checked | [databricks-operations.md](../../architecture/runbooks/databricks-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs), [PE:05](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/scale-partition) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 9 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
