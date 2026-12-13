---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# NAT Gateway standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision NAT Gateway.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-001 | Must | Use NAT Gateway only on subnets approved for direct or inspected egress. | Unintended association can change the outbound path. | Inspect subnet associations against the approved egress topology. | None | Approved exception only | Our choice |
| NAT-STD-002 | Must | Check the effective next hop for each intended outbound path. | A user-defined route can override NAT connectivity. | Inspect effective routes and observe source addresses from representative clients. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview) |
| NAT-STD-003 | Must | Restrict outbound destinations using the approved filtering control. | Address translation does not filter destinations. | Run permitted and denied destination tests through the actual filtering path. | None | Approved exception only | Our choice |
| NAT-STD-004 | Must | Use public IP resources compatible with the chosen NAT Gateway SKU. | Incompatible IPs or prefixes prevent deployment. | Compare public IP SKU and prefix support with the chosen region and gateway. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-005 | Must | Restrict gateway association and public IP changes to authorised network roles. | Unauthorised association can divert shared egress. | Review role assignments on gateways, subnets, public IPs and routes. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-006 | Must | Require approved transport encryption for workloads using NAT egress. | Address translation does not encrypt client traffic. | Confirm negotiated encryption or a documented GR-002 exception. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-007 | Should | Use StandardV2 for production egress where region and configuration support the required resilience.<br>Applies when: StandardV2 supports the required configuration. | Zone redundancy reduces dependence on one availability zone. | Record region support, public IP compatibility and failure-domain design. | `StandardV2`<br>Input `nat_gateway_sku`<br>Our choice: Prefer zone redundancy where compatible. | Record why | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-nat-gateway) |
| NAT-STD-008 | Must | Plan outbound address capacity for [your: peak connection demand]. | Insufficient source network address translation ports can block new connections. | Record concurrent connections, destination distribution, headroom and IP allocation. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-nat-gateway) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-009 | Must | Rehearse recovery of outbound connectivity from approved configuration. | Restored egress may use different source addresses or routes. | Confirm associations, allowlists, observed addresses and application reconnection. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-010 | Must | Monitor failed connections and datapath health against [your: alert thresholds]. | Undetected saturation can cause intermittent failures. | Verify supported metrics, connection demand, thresholds and tested alert delivery. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-011 | Must | Review unexpected changes to gateway associations and outbound paths. | A changed path can bypass controls or disrupt allowlists. | Demonstrate detection and investigation of a configuration change. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-012 | Must | Check SKU, region, provider and public IP compatibility before changing the gateway. | New features or incompatible IP types can require replacement. | Record supported configuration and reviewed provider change plan. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-013 | Must | Plan replacement when migrating a Standard gateway to StandardV2.<br>Applies when: A Standard gateway is being migrated. | The SKU cannot be upgraded in place. | Record compatible IPs, allowlist updates, maintenance window and tested rollback. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NAT-STD-014 | Should | Review gateway hours and processed traffic against [your: egress budget]. | Overprovisioned egress and unplanned traffic increase costs. | Compare measured connections, IP allocation and processed data with the estimate. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| NAT-STD-001 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | Scope: Standard and StandardV2 NAT Gateway with attached subnet egress and inspected egress integration. Not an inbound load balancer or firewall. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| NAT-STD-002 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| NAT-STD-003 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| NAT-STD-004 | [nat-gateway](../../infra/terraform/modules/networking/nat-gateway) | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/nat-gateway/tests/baseline.tftest.hcl) | Verify the deployed IP association and confirm the observed egress address. | [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| NAT-STD-005 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| NAT-STD-006 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| NAT-STD-007 | [nat-gateway](../../infra/terraform/modules/networking/nat-gateway) | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/nat-gateway/tests/baseline.tftest.hcl) | Check regional support and test recovery with the selected gateway and address SKU. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics) |
| NAT-STD-008 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| NAT-STD-009 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| NAT-STD-010 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| NAT-STD-011 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| NAT-STD-012 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| NAT-STD-013 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| NAT-STD-014 | You set it | Not checked | [nat-gateway-operations.md](../../architecture/runbooks/nat-gateway-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 8 |
| Security | 6 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 4 |
