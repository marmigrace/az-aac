---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Chaos Studio standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Chaos Studio.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-001 | Must | Restrict scenario execution to approved target and service dependency paths. | Agent or service connections may reach unintended systems. | Inspect target inventory, allowed endpoints and tested connectivity. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-002 | Must | Grant scenario identities only the actions needed for approved faults. | Broad roles allow disruption outside the intended scope. | Inspect target-level role assignments and deny tests outside scope. | None | Approved exception only | Our choice |
| CHAOS-STD-003 | Must | Separate scenario authoring from production run approval. | A single privileged author could run unreviewed destructive faults. | Inspect role assignments and approval evidence for a production run. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-004 | Must | Protect scenario definitions and execution reports according to classification. | Fault descriptions may reveal sensitive topology or credentials. | Inspect data classification, storage protection and authorised report access. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-005 | Must | Define measurable abort conditions before a disruptive run. | An uncontrolled fault may exceed the tolerated impact. | Inspect tested stop criteria, blast radius and stop procedure. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-006 | Must | Rehearse recovery outside production before disruptive production scenarios. | Fault cancellation alone may not restore the workload. | Inspect independent recovery runbook and measured recovery results. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-007 | Must | Check scenario execution reports against workload health signals. | A successful API call does not prove the intended fault or recovery. | Inspect timestamps, target fault status and application measurements. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-008 | Must | Review scenario activity for unexpected targets or unauthorised executions. | Misuse can resemble an intentional resilience test. | Inspect audit records, alert routing and review evidence. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-009 | Should | Use Workspaces for new scenarios unless a required fault needs the classic model. | Legacy experiments introduce migration and support risk. | Inspect resource model and documented capability gap for any classic use. | `workspaces`<br>Input `resource_model`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-010 | Must | Require explicit risk approval before any destructive fault. | Some actions may cause permanent damage. | Inspect fault parameters, scope, stop criteria and signed approval. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHAOS-STD-011 | Must | Review the cost impact of each scenario before execution. | Faults can trigger scaling, replacement and extra service charges. | Inspect predicted impact and actual post-run cost review. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| CHAOS-STD-001 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| CHAOS-STD-002 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| CHAOS-STD-003 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| CHAOS-STD-004 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| CHAOS-STD-005 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| CHAOS-STD-006 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| CHAOS-STD-007 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| CHAOS-STD-008 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| CHAOS-STD-009 | [chaos-studio](../../infra/terraform/modules/management/chaos-studio) | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/management/chaos-studio/tests/baseline.tftest.hcl) | Confirm regional and fault support before creating any scenarios in the Workspace. Policy enforcement remains unverified. | [OE:04](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/tools-processes) |
| CHAOS-STD-010 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| CHAOS-STD-011 | You set it | Not checked | [chaos-studio-operations.md](../../architecture/runbooks/chaos-studio-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 5 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 1 |
