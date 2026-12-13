---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# ARM and Bicep deployment standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision ARM and Bicep deployment.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

Not applicable: The deployment record and stack are control-plane artefacts. Network controls for deployed resources remain in their own standards.

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-001 | Must | Use a dedicated deployment identity with least-privilege scope. | Overprivileged automation can change unrelated resources. | Inspect deployment role grants and test denied out-of-scope operations. | None | Approved exception only | Our choice |
| TD-STD-002 | Must | Assign stack deny-setting exemptions only to approved identities.<br>Applies when: Where stack deny settings are used. | Broad exemptions can bypass deployment protection. | Inspect stack deny settings, excluded principals and emergency access approval. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-003 | Must | Keep secrets out of template parameters, outputs and deployment logs. | Deployment history can expose unprotected sensitive values. | Inspect secure parameter references and scan source, outputs and deployment records. | None | Approved exception only | Our choice |

## Resilience

Not applicable: Template deployment is not the workload runtime. The resilience of deployed resources is addressed by their own standards.

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-004 | Must | Retain versioned templates and approved deployment parameters. | A destructive or failed change may require configuration reconstruction. | Inspect source version, recoverable parameters and tested redeployment procedure. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-005 | Must | Collect deployment failures and privileged stack changes centrally. | Unnoticed changes can undermine infrastructure controls. | Inspect activity and deployment logs and verify alert delivery. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-006 | Must | Scan templates and referenced modules before approved deployment. | Untrusted configuration can provision insecure resources. | Inspect source integrity checks and reviewed security findings. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-007 | Must | Assign each managed resource to one authoritative infrastructure deployment method. | Multiple tools can overwrite configuration or delete resources unexpectedly. | Inspect ownership inventory and deployment state boundaries. | None | Approved exception only | Our choice |
| TD-STD-008 | Must | Review legacy Blueprint dependencies against the published migration guidance. | Assignment updates stop on 31 December 2026. On 31 January 2027 the portal removes definitions and assignments. Azure ultimately deletes them. Replace Blueprint locks before retirement. | Check subscription assignments and unassigned management group definitions. Verify exports before retirement and test the replacement permissions for each lock. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement-faq) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-009 | Should | Set deployment stack removal behaviour to detach managed resources by default.<br>Applies when: Where deployment stacks manage resources. | Automatic deletion can permanently remove workloads and data. | Inspect action-on-unmanage settings and approved impact assessment before any delete action. | `detachAll`<br>Input `action_on_unmanage`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Deletion requires explicit resource-owner approval and recovery evidence. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| TD-STD-010 | Must | Review a deployment what-if result before applying production changes. | Unexpected resource changes may cause downtime or data loss. | Inspect reviewed preview, known limitations and explicit deletion approvals. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| TD-STD-011 | Must | Use incremental deployment mode for ordinary ARM template deployments.<br>Applies when: For ordinary ARM template deployments, excluding deployment stacks. | Complete mode may remove resources that are absent from the template. | Inspect deployment mode in approved pipeline configuration. | `Incremental`<br>Input `deployment_mode`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-STD-012 | Must | Assign costs for resources created by deployment templates to accountable owners. | Automated deployment can create unbudgeted capacity. | Inspect deployed resource tags, approved estimates and billing allocation. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| TD-STD-001 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| TD-STD-002 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| TD-STD-003 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets), [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| TD-STD-004 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| TD-STD-005 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| TD-STD-006 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| TD-STD-007 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| TD-STD-008 | You set it | Not checked | None | Export definitions and assignments before retirement. Check assignment freezes, removal of each lock and the replacement permissions. Portal removal does not prove immediate deletion of stored definitions. Keep export and migration evidence. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| TD-STD-009 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| TD-STD-010 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| TD-STD-011 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| TD-STD-012 | You set it | Not checked | None | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 5 |
| Cost Optimization | 1 |
| Operational Excellence | 9 |
| Performance Efficiency | 1 |
