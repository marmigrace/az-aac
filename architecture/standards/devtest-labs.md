---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# DevTest Labs standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision DevTest Labs.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-001 | Must | Disable shared public IP access on lab subnets by default. | The initial shared public IP setting can expose lab machines. | Inspect lab subnet settings and attempt external access to a test VM. | `false`<br>Input `shared_public_ip`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | [Our choice](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-shared-ip) |
| DTL-STD-002 | Must | Separate lab connectivity from production trust boundaries. | Experimental software can compromise production systems. | Inspect network segmentation and test that unapproved production paths fail. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-guidance-governance-resources) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-003 | Must | Restrict lab owner and user roles to approved groups. | Broad lab roles permit uncontrolled provisioning. | Review direct and inherited roles and test a restricted user. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-004 | Must | Encrypt lab disks and storage to the approved baseline. | Test data and credentials may be sensitive. | Inspect disk and storage encryption for sampled lab machines. | None | Approved exception only | Our choice |

## Resilience

Not applicable: Lab VMs are disposable and outside production availability commitments. Any persistent dependency must meet its own service standard.

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-005 | Must | Retain valuable lab work outside the lab before VM expiry or deletion. | Deleted VMs and labs cannot be recovered through normal undelete. | Inspect backup or export records and a representative recovery test. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/devtest-labs/devtest-lab-delete-lab-vm) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-006 | Must | Alert on unauthorised lab configuration changes. | Policy or network changes can widen exposure. | Test activity log alert delivery to the responsible team. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-007 | Must | Apply approved endpoint threat protection to eligible lab VMs. | Untrusted test tools can introduce malicious code. | Inspect security agent or approved alternative coverage. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-008 | Must | Restrict lab images and artefacts to an approved catalogue. | Unreviewed artefacts may contain vulnerable software. | Inspect allowed images, repositories and artefact approval records. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-009 | Must | Require approval for shared environment templates before publication. | Unsafe templates can create unintended resources. | Inspect approved sources, version history and representative deployment test. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DTL-STD-010 | Must | Set lab VM size and count limits against approved spending targets. | Unbounded self-service provisioning increases cost. | Inspect lab policies and an attempted out-of-policy deployment. | None | Approved exception only | Our choice |
| DTL-STD-011 | Should | Enable automatic shutdown for eligible disposable lab VMs. | Idle lab compute wastes money. | Inspect shutdown policies and recent VM stop results. | `true`<br>Input `auto_shutdown`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| DTL-STD-001 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| DTL-STD-002 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| DTL-STD-003 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| DTL-STD-004 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| DTL-STD-005 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| DTL-STD-006 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DTL-STD-007 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| DTL-STD-008 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| DTL-STD-009 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| DTL-STD-010 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| DTL-STD-011 | You set it | Not checked | [devtest-labs-operations.md](../../architecture/runbooks/devtest-labs-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/devtest-labs/tests/requirements.tftest.hcl) | The test covers the lab shutdown schedule. Verify actual shutdown times, exemptions and restarts for eligible VMs. Policy enforcement remains unverified. | [CO:08](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-environment-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 1 |
| Security | 7 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 1 |
