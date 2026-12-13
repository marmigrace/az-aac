---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Workflow and data movement (Logic Apps, Data Factory) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Workflow and data movement (Logic Apps, Data Factory).

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-001 | Must | Disable public inbound access to supported Logic Apps Standard and Data Factory endpoints. | Public service endpoints expose integration interfaces. | Inspect network settings and test approved private callers and denied public paths. | `false`<br>Input `public_network_access`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |
| WD-STD-002 | Must | Configure approved outbound paths independently of Logic Apps private inbound access.<br>Applies when: For Logic Apps Standard. | Private Link alone does not constrain workflow egress. | Inspect virtual network integration and connector paths, then test required and denied destinations. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/logic-apps/secure-single-tenant-workflow-virtual-network-private-endpoint) |
| WD-STD-003 | Must | Restrict Data Factory integration runtime connectivity to approved data sources.<br>Applies when: For Data Factory. | A runtime can move sensitive data across trust boundaries. | Inspect runtime placement, approved private endpoints and denied destination tests. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-004 | Must | Use managed identities for supported workflow and pipeline connections. | Stored credentials can expose connected systems. | Inspect connection authentication and least-privilege role grants. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-005 | Must | Protect workflow history and pipeline data against unauthorised disclosure. | Inputs, outputs and error records may contain sensitive data. | Inspect transport encryption, storage protection and sensitive log settings. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-006 | Must | Define retry and duplicate-handling behaviour for integration operations. | Retries can repeat irreversible writes. | Inspect idempotency design, timeout settings and failed-run recovery tests. | None | Approved exception only | Our choice |
| WD-STD-007 | Must | Set integration runtime capacity against agreed availability and throughput objectives. | Runtime failure or saturation can interrupt data movement. | Inspect runtime topology, redundancy where supported and capacity tests. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-008 | Must | Rehearse restart and reconciliation of interrupted workflows or pipelines. | Partial execution can leave inconsistent target data. | Inspect durable state, checkpoints and tested reconciliation procedures. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-009 | Must | Alert on failed runs and agreed data freshness breaches. | A technically successful pipeline may still leave stale data. | Inspect run telemetry, freshness measures and alert delivery. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-010 | Must | Review unusual connector changes and data transfers. | Compromised integration identities can move large volumes of data. | Inspect audit events and threat detection ownership. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-011 | Must | Use supported connectors and integration runtime versions. | Retiring connectors or runtimes may break dependencies. | Inspect inventory and current support status. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-012 | Must | Plan integration runtime replacement before changing its network model.<br>Applies when: For Data Factory runtime network model changes. | An existing global runtime cannot switch directly to managed virtual network mode. | Inspect new runtime deployment, dependency tests and cutover procedure. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/data-factory/managed-virtual-network-private-endpoint) |
| WD-STD-013 | Must | Deploy workflow and pipeline definitions through reviewed releases. | Uncontrolled trigger or connection changes may interrupt processing. | Inspect source version, trigger state and rollback or reconciliation evidence. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WD-STD-014 | Must | Track workflow executions and data movement costs against approved allocations. | Connector, runtime and network usage can increase charges. | Inspect usage attribution, utilisation and cost review. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| WD-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| WD-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| WD-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| WD-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| WD-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| WD-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| WD-STD-007 | You set it | Not checked | None | Identify the runtime serving this workflow and test its capacity and recovery. The Logic Apps profile excludes Data Factory. Do not claim evidence for a separate integration runtime from this profile. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| WD-STD-008 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| WD-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| WD-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| WD-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| WD-STD-012 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| WD-STD-013 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| WD-STD-014 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 2 |
