# Networking patterns

Choose the network boundary and the assurance you need before using an example.

| Need | Pattern | What still needs evidence |
| --- | --- | --- |
| One network | [Virtual Network](virtual-network.md) | The [kit](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) tested a network, subnet and security group. Check workload paths separately. |
| A shared hub | [Hub and spoke](hub-spoke-platform.md) | The [root](../../../infra/terraform/environments/reference-landing-zone/README.md) creates peerings. Verify routes, controls and clients. |
| Inspected traffic between spokes | [Firewall guidance](firewall-standard.md) | The current forwarding controls block this design. No inspection module or Azure proof exists. |
| Private service access | [Private Link and DNS](privatelink-standard.md) | The [DNS example](../../../infra/terraform/examples/private-dns-zone/README.md) covers a new zone and explicit links only. Verify the endpoint, client lookup, service access and denials. |

See the [network foundations handover](../../../docs/architecture/network-foundations/README.md) for test scope and integration steps.

## Related guidance

Check [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and assess
[GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) for each design.
Document DNS, routing and client connectivity dependencies and validate the
actual flows. See the [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
and [pattern index](../README.md).
