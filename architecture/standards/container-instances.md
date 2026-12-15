---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Container Instances standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

**Stop · ACI-STD-006** Do not use the shared registry for network-restricted image pulls while it disables the trusted services bypass required by this path. Require GR-001 approval, verified provider support and a fresh digest pull with the approved identity. Confirm denial for an unauthorised identity. Review references alone do not prove access.

What to meet if you provision Container Instances.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-002 | Must | Place network-integrated groups in a dedicated delegated subnet.<br>Applies when: The group runs in a virtual network. | An unsuitable subnet can prevent the group from starting. | Check subnet delegation and confirm only container groups use its address space. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-virtual-network-concepts) |
| ACI-STD-003 | Must | Configure a network address translation (NAT) gateway for virtual network egress.<br>Applies when: A group in a virtual network needs outbound internet connectivity. | Unsupported routing can block necessary outbound requests. | Verify the subnet association and observed source address from a controlled outbound test. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-virtual-network-concepts) |
| ACI-STD-004 | Must | Restrict inbound access to approved private callers.<br>Applies when: A container listens for connections. | An exposed group can receive requests from unexpected networks. | Confirm there is no public address and test the permitted and denied paths. | `false`<br>Input `public_ip_enabled`<br>Our choice: Keep application ports off the internet. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-005 | Must | Use a least-privilege managed identity for supported Azure dependencies.<br>Applies when: The target supports managed identity. | An embedded credential may give access beyond the task lifetime. | Confirm the group can perform its assigned operation and cannot read an unrelated resource. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-managed-identity) |
| ACI-STD-006 | Must | Test the approved identity path for private Azure Container Registry pulls.<br>Applies when: The group pulls from a network-restricted Azure container registry. | The documented trusted services prerequisite conflicts with the existing private registry pattern. | Check the user-assigned identity, read permissions and GR-001 bypass approval before a fresh pull by digest. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/container-instances/using-azure-container-registry-mi) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-007 | Must | Require encrypted transport for each container connection. | Traffic inside a shared network can still expose workload data. | Check protocol negotiation and certificate validation from both callers and the running container. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-008 | Must | Set a restart policy that matches the task completion rule.<br>Applies when: The task must stop after successful completion. | A repeated job can write results twice. | Test normal and failed exits and confirm duplicate attempts cannot repeat committed changes. | `Never`<br>Input `restart_policy`<br>Our choice: Avoid restarting a successful one-off task. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-restart-policy) |
| ACI-STD-009 | Must | Spread independent container groups across supported zones.<br>Applies when: The service must continue through a zone outage and zonal deployment is available. | A single group can disappear during a zone outage. | Check placement and demonstrate service continuity with one zone unavailable. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-instances) |
| ACI-STD-015 | Must | Test processor and memory requests against peak task demand. | Resource exhaustion can interrupt a long-running job. | Compare observed peak use and completion time with the request and [your: completion target]. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-001 | Must | Keep required state outside the container group.<br>Applies when: The task produces data that must survive an interruption. | A restart can erase local files. | Replace the test group and confirm the replacement can read the last committed result. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-volume-azure-files) |
| ACI-STD-010 | Must | Rehearse recreation from a versioned group definition. | A replacement may lose network access or fail to pull its image. | Check a fresh group reaches required dependencies and resumes from its recorded checkpoint. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-011 | Must | Alert when a group fails to start or finish as expected. | Repeated image pull errors can silently delay work. | Trace a failed test run from the group events and exit status to the assigned operator. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-012 | Must | Scan the exact image before authorising deployment. | A vulnerable image can expose every group that runs it. | Match the scan digest to the release and confirm the result meets [your: vulnerability policy]. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-013 | Must | Check the image platform against supported group configurations before release. | An incompatible image can strand a scheduled job. | Match image architecture and operating system to the supported regional configuration. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-014 | Must | Pin the deployed image to its approved digest. | A mutable tag can change the workload during recreation. | Compare the group image reference with the digest in the approved release record. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACI-STD-016 | Must | Apply the four GR-003 tags to every taggable resource at creation.<br>Applies when: The resource supports tags. | Missing tags leave shared charges unallocated. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. | None | Approved exception only | Our choice |
| ACI-STD-017 | Should | Review container groups still running after their scheduled finish. | An idle process can keep resources allocated. | Compare running groups with the approved job schedule and flag overdue groups for their owner. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ACI-STD-001 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ACI-STD-002 | [container-instances](../../infra/terraform/modules/containers/container-instances) | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl) | The mock checks a single subnet reference. Inspect delegation and exclusive use of the supplied subnet before deployment. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACI-STD-003 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACI-STD-004 | [container-instances](../../infra/terraform/modules/containers/container-instances) | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl), [ACI_STD_004.rego](../../infra/policy-as-code/opa/container-instances/ACI_STD_004.rego), [ACI_STD_004_test.rego](../../infra/policy-as-code/opa/container-instances/ACI_STD_004_test.rego) | The plan and scoped OPA check require a private address type. Verify effective ingress restrictions, including the declared private port. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACI-STD-005 | [container-instances](../../infra/terraform/modules/containers/container-instances) | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl) | The mock checks the user-assigned identity on the group. Verify its actual permissions and denied access to unrelated resources. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACI-STD-006 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl) | The mock checks the registry identity and requires review references. The shared registry disables the required bypass. Resolve provider support and grant an approved exception before a fresh pull test. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACI-STD-007 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances encryption check is recorded. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ACI-STD-008 | [container-instances](../../infra/terraform/modules/containers/container-instances) | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl) | The mock checks the Never restart policy. Exercise success, failed exit and an explicit restart. Verify only one durable result. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| ACI-STD-009 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances resilience test is recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| ACI-STD-010 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ACI-STD-011 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances alert test is recorded. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| ACI-STD-012 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances threat detection test is recorded. | [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle) |
| ACI-STD-013 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl) | The mock checks the Linux group setting. The release owner must verify the image architecture and regional support for the complete configuration. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ACI-STD-014 | [container-instances](../../infra/terraform/modules/containers/container-instances) | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl) | The mock checks digest pinning. Match the pulled digest to the approved release record. | [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| ACI-STD-015 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| ACI-STD-016 | [container-instances](../../infra/terraform/modules/containers/container-instances) | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/containers/container-instances/tests/requirements.tftest.hcl) | The mock checks the group tags. Confirm approved values at creation and reconcile costs for the external dependencies. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| ACI-STD-017 | You set it | Not checked | [containers-containerinstances-standard.md](../../architecture/patterns/containers/containers-containerinstances-standard.md), [container-instances-operations.md](../../architecture/runbooks/container-instances-operations.md) | No Container Instances cost check is recorded. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 8 |
| Cost Optimization | 2 |
| Operational Excellence | 2 |
| Performance Efficiency | 1 |
