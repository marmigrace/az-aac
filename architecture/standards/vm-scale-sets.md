---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# VM Scale Sets standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision VM Scale Sets.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-003 | Must | Block direct public administration on every instance. | A new instance can expose management ports when the group expands. | Inspect the network model and test denied public access on an existing VM and a newly scaled VM. | `false`<br>Input `public_admin_access`<br>Our choice: Keep management on approved private paths. | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | Our choice |
| VMSS-STD-004 | Must | Configure an explicit route for approved outbound traffic. | A scale-out can fail if new instances cannot reach provisioning services. | Confirm new instances reach required dependencies while unapproved destinations remain blocked. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-005 | Must | Restrict instance identities to the resources needed by the workload. | An excessive grant can expose other services to every instance. | Compare the group model and effective grants on a new instance with its approved role list. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-006 | Must | Use encryption at host for eligible new instances.<br>Applies when: The selected security type and size support encryption at host. | Instance caches may hold sensitive workload data. | Check model and active instances. For previous Azure Disk Encryption use, plan a supported replacement under VM-STD-002. | `true`<br>Input `encryption_at_host`<br>Our choice: Protect cached data as the set scales. | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-007 | Must | Spread instances across supported zones before accepting production traffic.<br>Applies when: The workload requires zone survival and the selected size supports zones. | A zonal outage could remove all healthy capacity. | Compare actual placement and surviving capacity with [your: availability target] in a zone loss exercise. | None | Approved exception only | Our choice |
| VMSS-STD-008 | Must | Block automated scale-in until active work can finish or resume safely. | Deleting a busy instance can interrupt in-flight requests. | Force scale-in during a test run. Verify each accepted request completes once or is safely retried. | `false`<br>Input `allow_untested_scale_in`<br>Our choice: Preserve active work until safe removal is proven. | Approved exception only | Our choice |
| VMSS-STD-009 | Must | Set capacity bounds from measured demand and available quota. | An unreachable maximum or undersized minimum can prevent recovery. | Compare minimum and maximum capacity with load tests, regional quota, boot time and update headroom. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-002 | Must | Keep required state recoverable outside replaceable virtual machine (VM) instances. | Automatic repairs can replace an instance and discard local changes. | Replace a test instance from the approved model and verify the service resumes without losing committed records. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-instance-repairs) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-010 | Must | Monitor application health independently of VM power state. | A responsive guest may still return failed requests. | Induce a failed dependency and confirm the health signal identifies the affected instance before automated repair starts. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-011 | Must | Enable Defender for Servers for each supported instance configuration.<br>Applies when: The selected configuration supports Defender for Servers. | Uniform orchestration provides only partial feature coverage. | Verify effective protection on new instances and record compensating monitoring for missing capabilities by mode. | `true`<br>Input `defender_for_servers`<br>Our choice: Detect threats as instances join the set. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/supported-machines-endpoint-solutions-clouds-servers) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-001 | Must | Choose Flexible orchestration when creating a scale set. | The mode cannot change in place. | Compare the deployed mode with the reviewed creation plan and required features. | `Flexible`<br>Input `orchestration_mode`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes) | Uniform requires an approved feature need, a compatibility review and a plan for gaps in health checks and protection. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-012 | Must | Use staged upgrades with a health check between batches. | An unhealthy model can otherwise replace the entire running fleet. | Demonstrate that a failing test batch stops the rollout and leaves the required healthy capacity. | `Staged`<br>Input `upgrade_strategy`<br>Our choice: Limit the number of instances affected by a defective release. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-upgrade-policy) |
| VMSS-STD-013 | Must | Rehearse rollback to the last approved image and model. | Restoring only the image can leave a faulty configuration active. | Compare the recovered instances with the previous approved revision and run a service check. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VMSS-STD-014 | Should | Review scaling rules after sustained oscillation. | Repeated scale-out and scale-in cycles waste capacity and interrupt work. | Compare load, instance count, warm-up time and spend over the affected period before adjusting triggers. | None | Record why | Our choice |
| VMSS-STD-015 | Must | Tag each eligible scale set or instance at creation under GR-003. | Missing ownership obscures elastic compute costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| VMSS-STD-001 | [vm-scale-sets](../../infra/terraform/modules/compute/vm-scale-sets) | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | The mock checks the Flexible resource. Verify the deployed mode and required features before handing over the scale set. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| VMSS-STD-002 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md) | No instance replacement test exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VMSS-STD-003 | [vm-scale-sets](../../infra/terraform/modules/compute/vm-scale-sets) | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | The planned model uses a private network configuration and SSH keys. Verify public access fails on an existing worker and after scale-out. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VMSS-STD-004 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md) | No provisioning route test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| VMSS-STD-005 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | The mock checks the assigned identity. The operator must compare actual role assignments on new workers and test denied access. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| VMSS-STD-006 | [vm-scale-sets](../../infra/terraform/modules/compute/vm-scale-sets) | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl), [VMSS_STD_006.rego](../../infra/policy-as-code/opa/vm-scale-sets/VMSS_STD_006.rego), [VMSS_STD_006_test.rego](../../infra/policy-as-code/opa/vm-scale-sets/VMSS_STD_006_test.rego) | The model and scoped OPA check require host encryption. Verify each active worker, including replacements, on a supported size. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VMSS-STD-007 | [vm-scale-sets](../../infra/terraform/modules/compute/vm-scale-sets) | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | The plan balances workers across the selected zones. Check deployed placement and measure capacity after losing a zone. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| VMSS-STD-008 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md) | No drain test exists. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing) |
| VMSS-STD-009 | [vm-scale-sets](../../infra/terraform/modules/compute/vm-scale-sets) | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | Terraform checks desired capacity against the supplied limits. Validate those limits with demand, quota and rollout headroom. The example does not configure autoscaling. | [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VMSS-STD-010 | [vm-scale-sets](../../infra/terraform/modules/compute/vm-scale-sets) | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | The mock checks the application health extension. Test the real endpoint with a failed dependency and confirm the affected worker is identified. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| VMSS-STD-011 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md) | No coverage inventory distinguishes orchestration modes. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VMSS-STD-012 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | The mock checks manual upgrade mode. The operator controls batches and must demonstrate that failed health stops the next batch. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| VMSS-STD-013 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md) | No rollback record exists. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VMSS-STD-014 | You set it | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md) | No scaling cost review exists. | [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs), [PE:05](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/scale-partition) |
| VMSS-STD-015 | [vm-scale-sets](../../infra/terraform/modules/compute/vm-scale-sets) | Not checked | [compute-vmss-standard.md](../../architecture/patterns/compute/compute-vmss-standard.md), [vm-scale-sets-operations.md](../../architecture/runbooks/vm-scale-sets-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-scale-sets/tests/requirements.tftest.hcl) | The mock checks the model tags. Verify approved values on new workers, interfaces and disks, then reconcile charges. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 8 |
| Security | 5 |
| Cost Optimization | 2 |
| Operational Excellence | 5 |
| Performance Efficiency | 2 |
