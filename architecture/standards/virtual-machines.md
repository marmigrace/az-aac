---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Virtual Machines standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Virtual Machines.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-004 | Must | Block direct public administration of each VM. | Direct access exposes guest sign-in services to unnecessary traffic. | Check effective network rules and address assignments. Verify the approved management route succeeds and a public connection fails. | `false`<br>Input `public_admin_access`<br>Our choice: Limit guest access to controlled administration paths. | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | Our choice |
| VM-STD-005 | Must | Route required outbound traffic through an explicit egress path. | An undefined route can interrupt patching or allow unintended destinations. | Inspect effective routes and test both required update services and a denied destination. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-006 | Must | Restrict guest administration to named privileged roles. | Uncontrolled local accounts make changes hard to attribute. | Reconcile directory groups, local administrators and emergency accounts. Test that an ordinary user cannot elevate privileges. | None | Approved exception only | Our choice |
| VM-STD-007 | Must | Use a least-privilege managed identity for workload access.<br>Applies when: The target service supports managed identity authentication. | A stored service password can leak through machine images. | Check effective grants and confirm the workload reaches only its intended resource without stored credentials. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-002 | Must | Move workloads off Azure Disk Encryption before 15 September 2028.<br>Applies when: The estate includes Azure Disk Encryption workloads or their backups. | A reboot after retirement risks leaving encrypted disks inaccessible. | Inventory active disks and backup recovery paths. Demonstrate a supported replacement can boot and read the restored data before cutover. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate) |
| VM-STD-003 | Must | Enable encryption at host on eligible new VMs.<br>Applies when: The selected security type and size support encryption at host. | Disk caches and temporary storage can contain sensitive data. | Verify size support and the active encryption setting. Plan replacement for machines that previously used Azure Disk Encryption. | `true`<br>Input `encryption_at_host`<br>Our choice: Protect temporary storage and cached data. | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-008 | Must | Spread redundant VMs across availability zones.<br>Applies when: Zone survival is required and supported by all critical dependencies. | One zone failure can remove every copy of a service. | Check placement and demonstrate the remaining instances meet [your: degraded service target] during a simulated outage. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-009 | Must | Rehearse recovery of each distinct VM configuration. | A backup can succeed while a restored workload fails to start. | Restore or rebuild in isolation and verify boot, service health, data consistency and recovery time. | None | Approved exception only | Our choice |
| VM-STD-010 | Should | Store persistent workload data on a separate data disk.<br>Applies when: The VM stores persistent workload data locally. | Rebuilding the operating system can overwrite colocated application state. | Compare the application data paths with mounted disks and confirm they do not depend on the operating system disk. | None | Record why | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-machines) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-011 | Must | Alert on loss of guest health telemetry. | A running VM can hide a failed guest agent or operating system. | Interrupt a test heartbeat and confirm the operator receives the VM name and last healthy time. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-012 | Must | Enable Defender for Servers on supported VMs.<br>Applies when: Defender supports the machine configuration. | Guest changes can bypass control-plane monitoring. | Verify effective plan coverage and recent protection status for each supported machine. | `true`<br>Input `defender_for_servers`<br>Our choice: Detect guest changes outside the deployment process. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-machines) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-001 | Must | Keep required managed disks when deleting the virtual machine (VM).<br>Applies when: The disk holds data that must outlive the VM. | Deleting an attached disk with its VM can destroy retained data. | Compare each attached disk deletion setting with its retention record. Confirm a retained test disk survives VM removal. | `Detach`<br>Input `retained_disk_delete_option`<br>Our choice: Retain the disk until the data owner authorises disposal. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/delete) |
| VM-STD-014 | Must | Deploy a supported, versioned machine image. | An unknown image version can delay rollback or introduce unsupported software. | Match the deployed version and size with the approved catalogue and support dates. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-013 | Must | Patch the guest operating system within [your: patch deadline]. | A current base image does not protect long-running guests from later vulnerabilities. | Compare guest update reports with the patch schedule, restart status and approved deferrals. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VM-STD-015 | Should | Review VM size against peak demand before renewing capacity. | Idle compute can hide a disk or network limit. | Compare peak processor, memory, disk and network demand with the selected size and its cost. | None | Record why | Our choice |
| VM-STD-016 | Must | Tag each eligible VM or attached resource at creation under GR-003. | Missing ownership obscures compute costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| VM-STD-001 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No disk retention test exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VM-STD-002 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No legacy encryption migration test exists. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VM-STD-003 | [virtual-machines](../../infra/terraform/modules/compute/virtual-machines) | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/virtual-machines/tests/requirements.tftest.hcl), [VM_STD_003.rego](../../infra/policy-as-code/opa/virtual-machines/VM_STD_003.rego), [VM_STD_003_test.rego](../../infra/policy-as-code/opa/virtual-machines/VM_STD_003_test.rego) | The mock and scoped OPA check require host encryption in the plan. Check size support, encryption history and the active setting on the VM. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VM-STD-004 | [virtual-machines](../../infra/terraform/modules/compute/virtual-machines) | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/virtual-machines/tests/requirements.tftest.hcl) | Terraform rejects public addresses on the supplied interface. Inspect NAT associations, effective rules and both allowed and denied administration paths in Azure. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VM-STD-005 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No VM egress test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| VM-STD-006 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/virtual-machines/tests/requirements.tftest.hcl) | The mock checks a named SSH user and disabled password authentication. The guest owner must review actual privileged roles, emergency accounts and escalation paths. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| VM-STD-007 | [virtual-machines](../../infra/terraform/modules/compute/virtual-machines) | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/virtual-machines/tests/requirements.tftest.hcl) | The module attaches a user-assigned identity. Verify effective grants through an allowed operation and an unrelated denied operation. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| VM-STD-008 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No zone failure exercise exists. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| VM-STD-009 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No VM recovery record exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VM-STD-010 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No disk layout check exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VM-STD-011 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No heartbeat alert test exists. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| VM-STD-012 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No per-VM threat protection report exists. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VM-STD-013 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No patch compliance report exists. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VM-STD-014 | [virtual-machines](../../infra/terraform/modules/compute/virtual-machines) | GR-009 | [GR_009_vm_image.py](../../infra/policy-as-code/checkov/virtual-machines/checks/GR_009_vm_image.py), [GR_009.rego](../../infra/policy-as-code/opa/virtual-machines/GR_009.rego), [GR_009_test.rego](../../infra/policy-as-code/opa/virtual-machines/GR_009_test.rego), [GR-009-approved-image.json](../../infra/policy-as-code/azure-policy/virtual-machines/GR-009-approved-image.json), [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/virtual-machines/tests/requirements.tftest.hcl) | The mock checks a specific Ubuntu image version. Verify its provenance, support dates and regional availability before release. The OPA check recognises selected Linux VM version formats only. Reconcile all expected VM IDs and sizes with a dated approved image list and support dates. Hold empty, incomplete or unknown inventories. A numeric version alone is insufficient. | [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VM-STD-015 | You set it | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md) | No sizing review exists. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VM-STD-016 | [virtual-machines](../../infra/terraform/modules/compute/virtual-machines) | Not checked | [compute-vm-standard.md](../../architecture/patterns/compute/compute-vm-standard.md), [virtual-machines-operations.md](../../architecture/runbooks/virtual-machines-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/virtual-machines/tests/requirements.tftest.hcl) | The mock checks the VM tags. Verify approved values and tag coverage on each interface and disk, then reconcile charges. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 9 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 1 |
