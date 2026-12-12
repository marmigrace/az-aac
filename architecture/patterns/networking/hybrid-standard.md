---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Prepare an active-active VPN gateway for one external site

Guidance, version 0.1, 13 December 2026. Network platform owner.
Catalogue `networking-hybrid-standard`. Azure plan, deployment and traffic tests **NOT RUN**.

## Use this pattern?

The [module](../../../infra/terraform/modules/networking/hybrid-connectivity/) creates one route-based
virtual private network (VPN) gateway. It uses [Generation 2 VpnGw2AZ](https://learn.microsoft.com/en-us/azure/vpn-gateway/about-gateway-skus)
with two active instances. Border Gateway Protocol (BGP) is off. Choose this
[networking option](../../tech-select-guide/technology-selection-guide-networking.md)
for a stable set of prefixes and an external device that can terminate both tunnels.

**Replacing the gateway interrupts both paths.** Retain the peer configuration and check addresses before reconnection.
The [hybrid design](../../reference-architectures/networking/hybrid-connectivity-platform.md)
separates gateway capacity from reachability. This root creates no peer, key, tunnel, route or circuit.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Losing the site, device or carrier must leave service intact | Both tunnels share those dependencies | Design independent sites and transports. Reassess BGP and inspection. |
| A dedicated circuit is mandatory | This gateway supplies no carrier service | Obtain a funded ExpressRoute design and [separate encryption decision](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-about-encryption). |

Price gateway hours including build and removal, public addresses, transfer, monitoring and external support.
Stop before provisioning if the owner cannot fund the entire test window or coordinate both ends.

### What you supply

Use the [hybrid example](../../../infra/terraform/examples/hybrid-connectivity/).

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `name`, `tags` | Isolated scope, available region, gateway name and allocation tags | Platform owner |
| `gateway_subnet_id` | Existing hub subnet called `GatewaySubnet` | Network owner |
| `public_ip_ids` | Two distinct, unused [static Standard addresses](https://learn.microsoft.com/en-us/azure/vpn-gateway/about-active-active-gateways) in stable order, same region and compatible zones | Network owner |
| Deployer identity | Manage the gateway, read and join only the specified subnet and addresses | Access owner |
| State backend | Protected Azure Storage container and unique `azurerm` key for this gateway | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Undersized or filtered gateway subnet | A rebuild can interrupt every connected site | Allow at least /27. Prefer /26 or larger for hub growth. Exclude network security groups and default user routes under [gateway settings](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpn-gateway-settings). |
| Change [gateway](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_network_gateway) name, group, region, generation, type or interface bindings | Existing peer associations can fail | Compare both external addresses, retain the approved prior configuration and book a joint maintenance window. |

## Logical diagram

Network operators can see where gateway preparation ends and tunnel operation begins.
[Editable drawing](../../diagrams/networking-hybrid-standard-logical.drawio), guidance 0.1, network platform owner.

![The hub gateway takes two public addresses. The remote peer and later connections belong to separate owners.](../../diagrams/networking-hybrid-standard-logical.drawio.svg)

Only the gateway is new. The external team later establishes [two tunnels for one connection](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-highlyavailable).
Each must carry the approved traffic independently.

## Assumptions, dependencies and constraints

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Hub](../../standards/hub-spoke-platform.md) and [virtual network](../../standards/virtual-network.md) | Network team | Verify subnet size, route propagation, gateway availability, address ownership, zone alignment and quota. Zone redundancy needs regional support and zone-redundant addresses. |
| [Inspection](../../standards/network-security-inspection.md) and name resolution | Security and network teams | Trace forward and return routes through the intended controls. Check internal names from both sides. |
| Peer, link and traffic matrix | Site owner | Confirm device software, tunnel support, non-overlapping prefixes, traffic peaks and accepted downtime. |

### Well-Architected trade-offs

| Pillar | Decision and evidence |
| --- | --- |
| Reliability | Two Azure instances leave one remote device exposed. Measure recovery after losing either tunnel. |
| Security | Approve the public VPN exposure under GR-001. Verify encrypted traffic and denied flows separately. |
| Cost Optimization | Compare shared gateway hours with measured site usage and allocate idle capacity. |
| Operational Excellence | Separate gateway and peer changes. Name one person to coordinate a rollback. |
| Performance Efficiency | Test aggregate demand with one tunnel out. Published benchmarks cannot establish workload throughput. |

## Build it

From the example directory, set `LAB_DIR` to a protected directory outside this repository.
Keep a separate directory for each service’s settings and saved plan.
These steps are untested in Azure. Use only a separately authorised lab.

1. Compare the approved address plan with live inventory. Proceed only with two free addresses and the agreed subnet.
2. Run `terraform init -backend-config="$LAB_DIR/lab.hcl"` in the example with the state owner's private settings. Confirm the isolated state key.
3. Run `terraform plan -var-file="$LAB_DIR/lab.tfvars" -out="$LAB_DIR/lab.plan"` and `terraform show "$LAB_DIR/lab.plan"`. Expect one new gateway with two address bindings and BGP off. Reject other changes.
4. Obtain approval for that plan, then run `terraform apply "$LAB_DIR/lab.plan"`. Compare the gateway ID and both bindings with the approved inputs.
5. Hand the addresses to the site owner. A separate change must configure the local network gateway, connection, peer and static prefixes.
6. Verify both tunnels, then exercise an allowed flow and a prohibited flow in each direction. Reject asymmetric inspection or unexpected reachability.

## Requirement inheritance

The [hybrid standard](../../standards/hybrid-connectivity.md) applies.
Inherited tasks include work outside Terraform. Recommendations keep their original level.

| ID | Disposition | Delivery or check |
| --- | --- | --- |
| HYC-STD-001 | Inherited | Both owners sign off local and remote prefix lists before connecting. Compare expected and effective routes. |
| HYC-STD-002 | Inherited | Retest the traffic matrix on both tunnels, including return traffic and inspection logs. |
| HYC-STD-003 | Not applicable | There is one transport. Reassess route preference both ways before adding any backup transport. |
| HYC-STD-004 | Inherited | Review gateway, connection, peer and routing privileges at both ends before change. |
| HYC-STD-005 | Inherited | Verify negotiated IPsec protection on both tunnels and approved encryption on each application leg. |
| HYC-STD-006 | Inherited | The connection owner stores credentials in the approved vault, tests rotation and checks logs for leakage. |
| HYC-STD-007 | Inherited | Record shared failure domains and compare them with recovery targets. Stop if independent transport is necessary. |
| HYC-STD-008 | Inherited | Confirm active-active in the plan and two working peer tunnels in the lab. |
| HYC-STD-009 | Inherited | Measure aggregate peaks and remaining headroom under single-tunnel operation. |
| HYC-STD-010 | Inherited | Withdraw each test tunnel separately. Time application recovery both ways, restore and repeat the flow checks. |
| HYC-STD-011 | Inherited | Collect gateway and tunnel health centrally. Confirm an operator receives the test outage. |
| HYC-STD-012 | Inherited | Alert on unexpected route and connection writes. Correlate a test edit with its caller and approval. |
| HYC-STD-013 | Inherited | Recheck gateway, public address, device and provider support and retirements before each upgrade. |
| HYC-STD-014 | Inherited | Save reviewed routes, filters and peer configuration with the rollback trigger before changing either end. |
| HYC-STD-015 | Inherited | Compare actual gateway and carrier costs with site allocations and budget. Account for any separate circuits. |

## Run it

The network team owns the gateway. The site team owns the peer and carrier escalation.
Use the [recovery runbook](../../runbooks/hybrid-connectivity.md). Recovery remains untested.

| Alert | Signal | Response |
| --- | --- | --- |
| Applications fail with both tunnels up | Client probe, routes and inspection logs | Compare both directions with the saved baseline before restarting anything. |
| One tunnel down | Peer and gateway diagnostics | Check remaining capacity, escalate to the site owner and retest after restoration. |

| Change | How to do it safely |
| --- | --- |
| Route rollback | Restore both reviewed route sets, confirm denied traffic stays blocked and time application recovery. |
| Removal | Withdraw dependent traffic first. Remove only the test gateway after peer owners confirm disconnection. Retain supplied resources. |

## Gaps and limits

The [provider notes](../../../infra/terraform/modules/networking/hybrid-connectivity/README.md#overview) flag conflicting active-active documentation. Confirm acceptance for this generation and region.
Keep peering transit outside this root. The hub policy rejects enabled transit even where the design allows it.
Without a peer, only configuration and input checks are possible. Static routes, encryption, key rotation and failover need separate proof.
The [guardrail register](../../standards/all-resources/coverage.yaml) gives no gateway-specific Checkov, OPA or Azure Policy proof for GR-001 isolation, GR-002 encryption or GR-003 tags.

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) recommends shared connectivity.
[Evidence and open checks](../../../sources/claims/hybrid-standard.yaml) cover the selected gateway, excluding provider contracts.
