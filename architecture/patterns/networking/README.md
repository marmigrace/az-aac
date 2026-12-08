# Networking patterns

Scope: topology, segmentation, connectivity and private service access.

- [Virtual Network golden component](virtual-network.md) — planned and not
  verified end-to-end; a module, single-service root and partial tag controls
  exist. Azure deployment and verification are unreported. Networking work is
  partial and not yet verified end to end.

The [domain register](../../capabilities/azure-domain-register.yaml) lists the
existing [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
and the planned `infra/terraform/modules/networking/private-link-dns/` path. Check
[ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) and assess
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) for each design.
Document DNS, routing and client connectivity dependencies and validate the
actual flows. See the [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
and [pattern index](../README.md).
