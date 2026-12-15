---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Batch standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Batch.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-001 | Must | Disable public network access to Batch accounts where supported. | Public endpoints expand the attack surface. | Inspect account access configuration and test approved private client paths. | `false`<br>Input `public_network_access`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |
| BT-STD-002 | Must | Use simplified node communication for new pools. | Legacy connectivity may depend on unsupported network paths. | Inspect pool communication mode and successful node registration. | `simplified`<br>Input `node_communication_mode`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/batch/security-best-practices) |
| BT-STD-003 | Must | Disable pool node public IP assignment by default. | Public nodes create unnecessary exposure. | Inspect pool network configuration and test required private connectivity. | `false`<br>Input `node_public_ip`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-004 | Must | Use Entra ID for Batch account access. | Shared credentials weaken accountability. | Inspect account authentication modes, role assignments and client authentication tests. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/batch/security-best-practices) |
| BT-STD-005 | Must | Use managed identities for supported pool access to dependent resources. | Embedded keys can leak through job configuration. | Inspect pool identity, scoped roles and evidence of credential-free access. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-006 | Must | Encrypt pool disks and durable workload storage to the approved baseline. | Task inputs and outputs can contain sensitive data. | Inspect encryption capabilities for the selected pool and storage configuration. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-007 | Must | Define pool capacity against job deadlines and interruption tolerance. | Quota exhaustion or interrupted nodes can delay work. | Review quota headroom, node availability and retry or checkpoint tests. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-008 | Must | Store required task outputs outside pool nodes. | Node removal can erase local files. | Run a task, remove a test node and verify durable results remain available. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/batch/nodes-and-pools) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-009 | Must | Alert on failed jobs and unhealthy pools. | Silent failures can miss processing deadlines. | Inspect recent task failures, pool health and alert delivery. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-010 | Must | Enable approved threat protection for eligible pool nodes. | Unmonitored compute can execute compromised workloads. | Confirm eligibility by allocation mode and inspect security coverage or approved alternative. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-011 | Must | Use supported node images and communication modes. | Retired images or protocols can prevent pool operation. | Compare pool inventory against current Batch and OS lifecycle guidance. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-012 | Must | Test replacement pools before redirecting production jobs. | Image or network changes can break task execution. | Inspect a representative task run, validated results and rollback procedure. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BT-STD-013 | Must | Set pool scaling rules against agreed cost and completion targets. | Idle nodes waste money while insufficient nodes miss deadlines. | Inspect pool scaling, job cost allocation, utilisation and completion metrics. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| BT-STD-001 | [batch](../../infra/terraform/modules/compute/batch) | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/batch/tests/requirements.tftest.hcl) | Test private submission, node connectivity and public access denial. Policy enforcement remains unverified. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| BT-STD-002 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| BT-STD-003 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| BT-STD-004 | [batch](../../infra/terraform/modules/compute/batch) | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/batch/tests/requirements.tftest.hcl) | Test Entra sign-in and key rejection from a client. Policy enforcement remains unverified. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| BT-STD-005 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| BT-STD-006 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| BT-STD-007 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| BT-STD-008 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BT-STD-009 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| BT-STD-010 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| BT-STD-011 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| BT-STD-012 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| BT-STD-013 | You set it | Not checked | [batch-operations.md](../../architecture/runbooks/batch-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs), [PE:05](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/scale-partition) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 8 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | 2 |
