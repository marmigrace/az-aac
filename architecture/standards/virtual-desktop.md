---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Virtual Desktop standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Virtual Desktop.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-001 | Must | Block unsolicited inbound internet access to session hosts. | Public RDP exposes the desktop estate to attack. | Inspect public IPs and effective NSG rules, then test that external RDP fails. | `false`<br>Input `allow_public_rdp`<br>Our choice: Proposed starting configuration for the stated scope, subject to documented applicability. | Where private access is unsupported or public access is essential, obtain the GR-001 exception with compensating controls, approver and review date. | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-desktop/security-recommendations) |
| AVD-STD-002 | Must | Restrict session host egress to approved service dependencies. | Unrestricted egress permits data theft while overblocking breaks sign-in. | Test AVD agent, identity, DNS and profile storage flows against the approved allowlist. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-003 | Must | Assign application groups only to approved identity groups. | Unrestricted assignment exposes published desktops. | Export application group assignments and test authorised and unauthorised users. | None | Approved exception only | Our choice |
| AVD-STD-004 | Must | Require multifactor authentication for desktop access. | Stolen credentials can grant access to sensitive sessions. | Inspect applicable Conditional Access policies and sign-in results, including emergency access exceptions. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-005 | Must | Protect session host disks and profile storage with approved encryption. | Profiles and disks may contain sensitive user data. | Inspect disk and storage encryption and documented key custody. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-006 | Must | Set host pool capacity for the agreed session demand during host failure. | Loss of a host can exhaust capacity. | Record pooled or personal design, zone support, spare capacity and load test results. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-desktop/service-architecture-resilience) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-007 | Must | Test recovery of user profiles against agreed recovery objectives. | A host replacement must not destroy durable user data. | Restore a representative profile and verify sign-in, permissions and data integrity. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-desktop/service-architecture-resilience) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-008 | Must | Collect connection and session host health telemetry centrally. | Without health signals, failed connections remain invisible. | Verify recent connection diagnostics, agent health and tested alert delivery. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-009 | Must | Enable approved endpoint threat protection on eligible session hosts. | A compromised host can expose multiple users. | Inspect onboarding status and test security alert routing. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-010 | Must | Use supported session host images and AVD agents. | Unsupported components may miss fixes or fail connectivity. | Compare image, OS and agent inventory with current support guidance. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-011 | Must | Stop new sessions on pooled hosts before disruptive maintenance.<br>Applies when: For pooled host maintenance. | Updates may terminate active sessions. | Inspect drain state, session inventory and approved maintenance record. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AVD-STD-012 | Must | Define scaling and licensing rules for each host pool. | Idle hosts and invalid licensing increase cost and risk. | Inspect scaling schedule, entitlements, cost allocation and utilisation review. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| AVD-STD-001 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AVD-STD-002 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| AVD-STD-003 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AVD-STD-004 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AVD-STD-005 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| AVD-STD-006 | [virtual-desktop](../../infra/terraform/modules/compute/virtual-desktop) | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md), [baseline.tftest.hcl](../../infra/terraform/modules/compute/virtual-desktop/tests/baseline.tftest.hcl) | The plan calculates nominal spare capacity from supplied hosts. Verify registration, load and sessions after one host loss. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| AVD-STD-007 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Test the external profile store independently from the session hosts. Restore a representative profile, verify ownership and permissions, then sign in from a replacement host. A host recovery test alone is insufficient. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AVD-STD-008 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| AVD-STD-009 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| AVD-STD-010 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| AVD-STD-011 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AVD-STD-012 | You set it | Not checked | [virtualdesktop-standard.md](../../architecture/patterns/compute/virtualdesktop-standard.md), [virtual-desktop.md](../../architecture/runbooks/virtual-desktop.md) | Requirement-specific automated enforcement and operational evidence have not been established in this candidate review. | [CO:05](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/get-best-rates), [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs), [PE:05](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/scale-partition) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
