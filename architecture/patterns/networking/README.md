# Networking patterns

Choose the network boundary and the assurance you need before using an example.

| Need | Pattern | What still needs evidence |
| --- | --- | --- |
| One network | [Virtual Network](virtual-network.md) | The [kit](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) tested a network, subnet and security group. Check workload paths separately. |
| A shared hub | [Hub and spoke](hub-spoke-platform.md) | The [root](../../../infra/terraform/environments/reference-landing-zone/README.md) creates peerings. Verify routes, controls and clients. |
| Inspected traffic between spokes | [Firewall guidance](firewall-standard.md) | Review the NSG, route table, policy and firewall examples separately. Forwarding is blocked. Effective routing and inspection need live tests. |
| Private service access | [Private Link and DNS](privatelink-standard.md) | The [DNS](../../../infra/terraform/examples/private-dns-zone/README.md) and [registry endpoint](../../../infra/terraform/examples/private-endpoint/README.md) examples run separately. Verify approval, name resolution, authorised pulls and denials. |
| A redundant gateway for a site | [Hybrid connectivity](hybrid-standard.md) | Confirm both tunnels, approved routes, remaining capacity and recovery with the site owner. |
| DNS selection between two sites | [Edge traffic management](edge-global.md) | Confirm both origins, certificates, cache expiry, failure and recovery. |

See the [network foundations handover](../../../docs/architecture/network-foundations/README.md) for test scope and integration steps.

## Related guidance

Check [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and assess
[GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) for each design.
Document DNS, routing and client connectivity dependencies and validate the
actual flows. See the [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
and [pattern index](../README.md).
