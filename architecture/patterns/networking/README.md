# Networking patterns

Scope: topology, segmentation, connectivity and private service access.

- [Virtual Network golden component](virtual-network.md) — buildable, not
  verified end-to-end; a module, single-service root and partial tag controls
  exist. Azure deployment and verification are unreported. Networking work is
  partial and not yet verified end to end.
- [Private service access with Azure Private Link and private DNS](privatelink-standard.md):
  guidance only, no Terraform yet.

The
[VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
exists. `infra/terraform/modules/networking/private-link-dns/` is a planned
path that does not exist. Check
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and assess
[GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) for each design.
Document DNS, routing and client connectivity dependencies and validate the
actual flows. See the [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
and [pattern index](../README.md).
