---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Virtual WAN standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Virtual WAN.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-001 | Must | Choose the WAN tier from the required connection and transit features. | An incompatible tier cannot provide required transit or inspection. | Compare VPN, ExpressRoute, VNet transit and firewall capabilities with tier support. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about) |
| VWAN-STD-002 | Must | Record hub and connected network address ranges before provisioning connections. | Overlapping or insufficient ranges prevent routing and growth. | Review hub, spoke and branch address plans against limits. | Approved exception only | Our choice |
| VWAN-STD-003 | Must | Restrict transit between connected networks to the approved flow matrix. | Any-to-any connectivity can allow unintended lateral access. | Test permitted, denied and bypass paths between relevant connection types. | Approved exception only | Our choice |
| VWAN-STD-004 | Must | Choose routing intent or custom route tables for each hub before onboarding. | The routing models have incompatible configuration conditions. | Record tables, static routes, propagations and next hops against current prerequisites. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-wan/how-to-routing-policies) |
| VWAN-STD-005 | Must | Test inspected traffic across every applicable hub and connection path.<br>Applies when: Central inspection is required. | Correct policy on one hub does not prove inspection across others. | Correlate effective routes and security logs in both directions, including bypass tests. | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-006 | Must | Restrict hub, gateway, connection and routing policy changes to authorised roles. | Privileged changes can expose multiple networks. | Review direct and inherited assignments against approved roles. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-007 | Must | Require approved transport encryption on each applicable WAN segment. | Private circuits or managed transit do not prove encryption. | Record encryption coverage and test protocols for applicable connections. | A GR-002 exception names the segment, risk, compensating control and expiry. | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-008 | Must | Choose hub redundancy and gateway capacity against [your: failure and availability targets]. | A single hub or saturated appliance can interrupt multiple connections. | Record failure domains, independent paths, regional support and measured demand. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-009 | Must | Rehearse WAN failover and recovery against [your: recovery target]. | A configured backup does not prove routes or applications recover. | Test agreed failures, route convergence, security and return paths. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-010 | Must | Monitor hub routing, gateway health and inspection capacity at an approved destination. | Unhealthy transit or router saturation can affect all connected networks. | Verify applicable metrics, logs and alert delivery. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-011 | Must | Review exposure and protection for each WAN internet-facing endpoint. | Hub-managed endpoints may differ from spoke resources in protection eligibility. | Record current DDoS eligibility, approved controls and residual risk. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-012 | Must | Review supported tier transitions before changing the WAN. | A tier change can be irreversible. | Document the transition, current restrictions and impact on dependent connections. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-013 | Must | Keep a copy of the hub routing configuration before enabling routing intent.<br>Applies when: Routing intent is being enabled or materially changed. | The previous configuration is not automatically restored. | Inspect versioned gateways, connections and route tables and rehearse restoration. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-wan/how-to-routing-policies) |
| VWAN-STD-014 | Must | Test changed route propagation before admitting consumer traffic to a modified hub. | A routing change can leak prefixes or bypass inspection. | Record routes, fresh allowed and denied paths and the rollback decision. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VWAN-STD-015 | Should | Review hub and gateway charges against [your: WAN budget]. | Redundant transport and shared hubs can create unexpected recurring costs. | Compare capacity, processing, inspection and shared allocation with approved estimates. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| VWAN-STD-001 | [virtual-wan](../../infra/terraform/modules/networking/virtual-wan) | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-wan/tests/baseline.tftest.hcl) | Scope: Azure Virtual WAN, managed hubs, connections and routing intent. Underlying VNet, hybrid and inspection standards apply separately. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. Confirm the selected Standard tier fits the required connections and transit features. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| VWAN-STD-002 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning), [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VWAN-STD-003 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VWAN-STD-004 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| VWAN-STD-005 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| VWAN-STD-006 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| VWAN-STD-007 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VWAN-STD-008 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VWAN-STD-009 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| VWAN-STD-010 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| VWAN-STD-011 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VWAN-STD-012 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| VWAN-STD-013 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VWAN-STD-014 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| VWAN-STD-015 | You set it | Not checked | [virtual-wan-operations.md](../../architecture/runbooks/virtual-wan-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 9 |
| Cost Optimization | 1 |
| Operational Excellence | 5 |
| Performance Efficiency | 5 |
