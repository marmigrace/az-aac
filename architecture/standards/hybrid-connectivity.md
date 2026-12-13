---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Hybrid connectivity (incl. ExpressRoute) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Hybrid connectivity (incl. ExpressRoute).

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-001 | Must | Record approved Azure and external network prefixes before enabling hybrid route exchange. | Unexpected prefixes can break reachability or leak routes. | Review address plan, advertised and accepted prefixes and exceptions. | Approved exception only | Our choice |
| HYC-STD-002 | Must | Restrict hybrid reachability to the approved traffic matrix. | Shared private paths can expose unrelated networks. | Test allowed, denied, alternate and return paths from both sides. | Approved exception only | Our choice |
| HYC-STD-003 | Must | Check hybrid route selection in both directions when adding a backup transport.<br>Applies when: A backup transport is deployed. | A backup can become preferred or cause asymmetric inspection. | Compare effective routes and observed traffic during normal operation, failover and failback. | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-004 | Must | Restrict gateway, circuit, connection and routing configuration changes to authorised roles. | Unrestricted control-plane access can redirect traffic. | Review assignments and provider handover permissions. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-005 | Must | Require approved encrypted transport on each hybrid segment. | ExpressRoute private connectivity alone does not provide encryption. | Record coverage and test encryption on links and application endpoints. | An approved GR-002 exception names the unencrypted segment, data classification, compensating control and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-about-encryption) |
| HYC-STD-006 | Must | Protect VPN keys and certificates in the approved secret store.<br>Applies when: The transport uses shared keys or certificates. | Exposed credentials can enable unauthorised connections. | Review key access, rotation and secret-free deployment records. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-007 | Must | Choose redundant transports from [your: hybrid availability and recovery targets]. | A single provider, site or device can remain a shared failure domain. | Record gateway, provider, peering location, physical path and external device dependencies. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/expressroute/designing-for-disaster-recovery-with-expressroute-privatepeering) |
| HYC-STD-008 | Should | Use redundant VPN devices or an active-active gateway where the availability target requires it.<br>Applies when: Site-to-site VPN carries a service with a failover target. | Gateway instance redundancy alone may not protect the external path. | Record supported gateway and device capabilities with evidence of both paths. | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-highlyavailable) |
| HYC-STD-009 | Must | Plan shared gateway throughput against [your: aggregate hybrid traffic target]. | VPN tunnels share gateway capacity. | Record traffic measurements, throughput headroom and selected gateway sizing. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpngateways) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-010 | Must | Rehearse hybrid failover and failback in both traffic directions.<br>Applies when: A redundant or backup path is part of the design. | Tunnel establishment does not demonstrate application recovery. | Record route changes, security checks and measured restoration against targets. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-011 | Must | Monitor transport health at an approved destination. | Partial connectivity faults can persist unnoticed. | Verify applicable circuit, gateway, tunnel and route signals and test escalation. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-012 | Must | Alert on unexpected hybrid routing or connection configuration changes. | Route leaks or added connections can expose consumer networks. | Test a change alert and its investigation procedure. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-013 | Must | Review gateway SKU, public IP and provider retirement notices before upgrades. | Retired configurations may lose service or need migration. | Record current support and migration plans for affected components. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-014 | Must | Keep a reviewed rollback configuration for every hybrid routing change. | Failed route changes can isolate Azure and external services. | Inspect saved configuration, approval, rollback trigger and traffic tests. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| HYC-STD-015 | Should | Review circuit and provider charges against [your: hybrid budget]. | Redundant circuits and low utilisation can create avoidable costs. | Reconcile gateway costs, throughput, redundancy and allocation with the business case. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| HYC-STD-001 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | Scope: Site-to-site VPN Gateway and ExpressRoute private peering. Virtual WAN-managed hub routing belongs to the Virtual WAN standard. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| HYC-STD-002 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| HYC-STD-003 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| HYC-STD-004 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| HYC-STD-005 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| HYC-STD-006 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| HYC-STD-007 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics) |
| HYC-STD-008 | [hybrid-connectivity](../../infra/terraform/modules/networking/hybrid-connectivity) | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/hybrid-connectivity/tests/baseline.tftest.hcl) | The plan checks two gateway interfaces. Verify address zones, peer capabilities and path recovery under load. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics) |
| HYC-STD-009 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| HYC-STD-010 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| HYC-STD-011 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| HYC-STD-012 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| HYC-STD-013 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| HYC-STD-014 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| HYC-STD-015 | You set it | Not checked | [hybrid-standard.md](../../architecture/patterns/networking/hybrid-standard.md), [hybrid-connectivity.md](../../architecture/runbooks/hybrid-connectivity.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 9 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 3 |
