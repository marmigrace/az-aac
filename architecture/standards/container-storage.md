---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Container Storage standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Container Storage.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-003 | Must | Use private endpoints for Elastic SAN volume groups.<br>Applies when: Azure Container Storage 2.x on Azure Kubernetes Service (AKS) uses Elastic SAN volumes. | Selecting the wrong endpoint type requires a different volume group. | Check the storage class against the volume group. Prove private name resolution from allowed nodes and denied access from an unrelated network. | `privateEndpoint`<br>Input `san_endpoint_type`<br>Our choice: Limit access to the approved storage network. | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/container-storage/use-container-storage-with-elastic-san) |
| ACST-STD-004 | Must | Disable public network access on the backing Elastic SAN.<br>Applies when: The SAN uses private endpoints exclusively. | A second access path can bypass the intended network boundary. | Inspect the SAN network configuration and confirm connections via the public path fail. | `false`<br>Input `san_public_network_access`<br>Our choice: Remove the unused public path. | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-networking-concepts) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-005 | Must | Limit driver permissions to the backing resources needed by the selected provisioning mode.<br>Applies when: The workload uses Azure Elastic SAN. | A shared node identity could alter storage belonging to another workload. | Compare effective node identity grants with the provisioning plan. Verify that the driver cannot modify an unrelated volume group. | None | Approved exception only | Our choice |
| ACST-STD-006 | Must | Allow workload claims only against reviewed Kubernetes storage classes. | An unrestricted claim can select the wrong durability or deletion policy. | Submit allowed and disallowed test claims in each tenant namespace. Confirm only the approved class binds. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-007 | Must | Block use of unencrypted Elastic SAN transport without an approved GR-002 exception.<br>Applies when: The workload uses Azure Elastic SAN. | A private path alone leaves storage traffic unencrypted. | Check the current service matrix. Require a signed exception for unencrypted paths with scope, controls, owner and expiry. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction) |
| ACST-STD-008 | Must | Check encryption at rest for each storage class. | A node or volume can retain sensitive data. | Match node disk or SAN encryption evidence to the data classification. Test key recovery where the workload supplies keys. | None | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-002 | Must | Restrict local NVMe disks to workloads that tolerate node loss.<br>Applies when: The workload requests local NVMe storage. | Stopping a node can destroy the local copy. | In a test pool, replace the node and demonstrate reconstruction or failover from an independent replica. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/container-storage/use-container-storage-with-local-disk) |
| ACST-STD-009 | Must | Use zone-redundant storage for Elastic SAN volumes that must survive a zone outage.<br>Applies when: The region supports zone redundancy and the workload requires zone survival. | Single-location copies can fail together. | Confirm zone-redundant placement and mount a test volume from surviving nodes within the recovery target. | `ZRS`<br>Input `san_redundancy`<br>Our choice: Use independent zones for durable data. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/container-storage/enable-multi-zone-redundancy) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-001 | Must | Keep required data recoverable independently of the AKS cluster backup.<br>Applies when: The application holds data it cannot rebuild. | AKS Backup excludes Azure Container Storage persistent volumes. | Restore a separate copy to a clean cluster. Compare application records and elapsed time with the agreed recovery targets. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-012 | Must | Alert the storage operator when a claim stays unbound beyond [your: provisioning limit]. | Pods waiting for storage can delay a release. | Use a test claim with no matching capacity and confirm the alert identifies its namespace and storage class. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-013 | Must | Enable Defender for Containers on the hosting cluster.<br>Applies when: Defender supports the hosting configuration. | Malicious workloads could reach storage through their host. | Confirm plan coverage and healthy runtime protection for the relevant node pools under AKS-STD-011. | `true`<br>Input `defender_for_containers`<br>Our choice: Cover the workloads that mount the volumes. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-containers-introduction) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-010 | Must | Set the reclaim policy to Retain for durable Elastic SAN volumes.<br>Applies when: The volume must outlive its claim. | A deleted claim can otherwise trigger removal of its storage. | Inspect the bound volume policy. Delete a disposable test claim and verify operators can reclaim the original data. | `Retain`<br>Input `reclaim_policy`<br>Our choice: Separate claim removal from permanent data deletion. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-011 | Must | Test the storage extension upgrade on a matching cluster before rollout. | A driver change can leave existing claims unusable. | Keep the tested version pair, mount results, data comparison and recovery procedure with the change. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACST-STD-014 | Should | Test the storage class against the workload input and output profile before expanding capacity. | More capacity can add cost without resolving a node bottleneck. | Compare measured throughput, latency and cost at peak load with the agreed target. | None | Record why | Our choice |
| ACST-STD-015 | Must | Tag each eligible backing resource at creation under GR-003. | Missing ownership obscures storage costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ACST-STD-001 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No independent volume restore has been demonstrated. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ACST-STD-002 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/container-storage/tests/baseline.tftest.hcl) | The installer requires a rebuildable workload declaration. The cluster owner must enforce admission and demonstrate recovery after node replacement. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| ACST-STD-003 | You set it | Not checked | None | No volume group connectivity test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACST-STD-004 | You set it | Not checked | None | The SAN public access setting has no automated check. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACST-STD-005 | You set it | Not checked | None | No role test distinguishes dynamic from pre-provisioned storage. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACST-STD-006 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No admission test covers storage class selection. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ACST-STD-007 | You set it | Not checked | None | No exception or transport protection has been demonstrated. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ACST-STD-008 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No driver-specific encryption evidence exists. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ACST-STD-009 | You set it | Not checked | None | Zone failover has not been exercised. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| ACST-STD-010 | You set it | Not checked | None | No reclaim test or retained-volume cleanup record exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| ACST-STD-011 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No extension upgrade test exists. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| ACST-STD-012 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No alert delivery test covers unbound claims. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| ACST-STD-013 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No runtime protection report covers these nodes. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ACST-STD-014 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No workload storage benchmark exists. | [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| ACST-STD-015 | You set it | Not checked | [container-storage-operations.md](../../architecture/runbooks/container-storage-operations.md) | No cost report ties storage charges to approved tag values. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 7 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
