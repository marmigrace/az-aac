---
type: workload-design
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Sample design: spoke network for an order status service

Fictitious workload for illustration. Not deployed or tested.

## Workload

A containerised "order status" web service needs one workload spoke. It pulls
images from a private registry and calls other services that are not chosen
here. Region, addresses, data classification, traffic, targets and budget are
**TBD**.

## Composition

| Part | How the sample uses it | Supplied by |
| --- | --- | --- |
| [VNet pattern](../patterns/networking/virtual-network.md) | One spoke VNet | Pattern, buildable. Single-service VNet kit tested on [2026-12-11](../../infra/tests/azure/virtual-network/evidence-2026-12-11.md), peering, explicit outbound, private endpoints, DNS and this workload design remain untested |
| [Terraform example root](../../infra/terraform/examples/virtual-network/README.md) | Deploys the VNet module only | Repository example |
| Subnets, NSGs, routes | From the approved flow matrix; prefixes TBD | Network owner, not implemented |
| Peering to a hub | Only if the [landing-zone design](../reference-architectures/networking/hub-spoke-landing-zone.md) is chosen | Network owner, not implemented |
| Outbound | Explicit method TBD | Network owner, not implemented |
| Private endpoints and DNS | For the registry and other supported services | Network and service owners, not implemented |

For API versions released after 31 March 2026, new virtual networks default to
private subnets that need explicit outbound
([default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)).
Tools that can specify older API versions, including Terraform, still leave
`defaultOutboundAccess` as null, which implicitly allows outbound access. Set
each subnet to private explicitly and check the saved plan.

### Inputs

| Input | Sample value |
| --- | --- |
| `subscription_id` | Supplied at runtime; never committed |
| `name` | TBD |
| `resource_group_name` | TBD; existing |
| `location` | TBD |
| `address_space` | TBD; reserved by the network owner |
| `subnets` | TBD; name and prefixes for each, from the approved flow matrix |
| `tags` | `cost_centre`, `owner`, `environment`, `data_classification`: approved values TBD |

## Requirement traceability

"Inherited" means the design takes the requirement on. It does not mean the
requirement is met. No exception is recorded.

| Requirement | Treatment | How, and what is open |
| --- | --- | --- |
| VNET-STD-001 (replaces VNET-REQ-013) | Inherited | Address inventory comparison open |
| VNET-STD-002 | Inherited | NSG association required by module for non-reserved subnets. Effective rules open |
| VNET-STD-003 | Inherited | Module sets `defaultOutboundAccess = false`. Verified in single-service kit on 2026-12-11, workload egress still open |
| VNET-STD-004 | Inherited | Virtual network flow logs open. Not created by the module |
| VNET-STD-005 (replaces VNET-REQ-005) | Inherited | Module tag validation and VNet checks |
| VNET-STD-006 | Inherited | Spoke egress routing through firewall or appliance open. No route tables created here |
| VNET-REQ-001 | Inherited | One spoke boundary; approval open |
| VNET-REQ-002 | Inherited | Flow matrix open |
| VNET-REQ-003 | Inherited | Module input validation |
| VNET-REQ-004 | Inherited | Address reservation open |
| VNET-REQ-006 | Inherited | Catalogue open |
| VNET-REQ-007 | Inherited | Application and service transport open; the virtual network cannot prove it |
| VNET-REQ-008 | Inherited | No endpoint implementation |
| VNET-REQ-009 | Inherited | Outbound method open |
| VNET-REQ-010 | Inherited | Monitoring signals and owners open |
| VNET-REQ-011 | Inherited | Path tests open |
| VNET-REQ-012 | Inherited | Module input validation |
| VNET-REQ-014 | Inherited | Reconciliation open |
| VNET-REQ-015 | Inherited | No private DNS implementation |
| VNET-REQ-016 | Inherited | Set and checked per service; open |
| VNET-REQ-017 | Inherited | Partial, untested runbook; owners open |
| VNET-REQ-018 | Inherited | Partial, untested runbook; owners and frequency open |
| VNET-REQ-019 | Inherited | No agreed recovery procedure |

## Validation steps

None of these has been run for this design.

1. Run `terraform init -backend=false -lockfile=readonly`,
   `terraform validate` and `terraform test` in
   `infra/terraform/examples/virtual-network/`, and `terraform test` for the
   module.
2. Run the local checks in the [VNet control notes](../../infra/policy-as-code/VNet.md).
3. Check a saved plan with Checkov and OPA and confirm the expected VNet count.
4. After separate authorisation, deploy to non-production with the external
   controls and test permitted and denied paths, outbound, DNS and effective
   tags.

Operate it using the [VNet runbook](../runbooks/virtual-network.md).

## Open items

- Region, addresses, flows, targets, budget and owners.
- Subnet, rule, route, peering, outbound, endpoint and DNS implementation.
- Explicit outbound egress (NAT gateway or firewall user-defined route) and
  workload traffic remain untested. The
  [2026-12-11 VNet test run](../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
  verified `defaultOutboundAccess = false` and drift repair for VNET-STD-003.
- The automated GR-001 check for virtual networks is partial: it does not cover
  NSG rules, routes, flows, reachability or `azurerm` subnets. There is no
  automated GR-002 check. See the
  [coverage register](../standards/all-resources/coverage.yaml).
- [ADR-0001](../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended, not Accepted.
