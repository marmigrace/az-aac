---
title: "Hub-spoke and Private Link networking"
status: Recommended
date: "2026-12-07"
decision-makers:
  - "Architecture decision owner (role; confirm before acceptance)"
  - "Network platform owner (role; confirm before acceptance)"
related:
  - "GR-001"
  - "GR-002"
---

# ADR-0001: Hub-spoke and Private Link networking

## Context

The reference architecture needs a repeatable way to separate workload
networks, manage shared connectivity, and reach Azure platform services without
making public exposure the default. The project requires flat, independently
owned Terraform modules beneath `infra/terraform/modules/<domain>/<service>/`;
cross-domain composition belongs in the reference landing zone.

Assumptions for this decision are that workloads can be grouped into network
spokes by an agreed trust and operational boundary, and that a central network
team can own shared connectivity and DNS standards. The exact topology,
addressing, traffic inspection, and service support must be validated for each
environment.

Microsoft documents hub-spoke as a topology for shared services and
connectivity, and Private Link as private connectivity to supported services.
These are product capabilities, not a claim that a topology alone provides
complete isolation or that every Azure service supports private endpoints.

## Decision drivers

- Separate workload traffic and constrain paths between trust boundaries.
- Provide reusable central network services without coupling every workload
  module to them.
- Make private endpoints the default for supported Azure services and public
  network access disabled by default where configurable, while allowing
  documented and approved exceptions.
- Make DNS, routing, egress, and operations explicit rather than relying on
  implicit connectivity.

## Decision

Use a hub-and-spoke pattern as the default reference topology. Place shared
network capabilities in the hub and workload resources in appropriately
segmented spokes. Define allowed inter-spoke and hub-to-spoke flows explicitly;
do not infer that peering or shared placement authorises application traffic.

Use private endpoints as the default access path for supported Azure services.
Include private DNS design and client-side resolution in the end-to-end
configuration and validation. Disable public network access by default where
the service supports that control. If private endpoints or public access
controls are not supported, or public access is justified, document the reason,
compensating controls, accountable approver, and review or expiry date. This
design default does not imply universal Azure service support.

Keep Terraform network service modules flat and domain-scoped. Compose shared
and workload modules in the reference landing zone rather than having one
module call sibling modules. Apply [GR-001](../guardrails/GR-001-network-isolation.md)
and [GR-002](../guardrails/GR-002-encryption-and-tls.md).

## Alternatives considered

| Option | Benefits | Trade-offs and reason not selected |
| --- | --- | --- |
| Flat, independently connected workload networks | Simple boundaries for small or isolated deployments | Duplicates shared connectivity and services as the number of workloads grows; may still be suitable where there is no need for central services. |
| Hub-spoke with explicit network controls | Supports shared connectivity and workload separation | Adds central dependencies and operational complexity; routing, DNS, capacity, and failure modes need deliberate ownership. Selected as the repository's reusable default, not a universal mandate. |
| Public service endpoints as the default | May reduce private DNS and routing work | Does not meet workloads that require private access and can increase exposure; use only where justified and controlled. |

## Consequences

### Positive

- Provides a consistent starting point for workload separation and shared
  connectivity.
- Makes private DNS and allowed traffic paths explicit design concerns.
- Supports independently maintained network modules and centrally composed
  reference deployments.

### Negative and risks

- Central hub services can become a dependency or bottleneck and require
  availability, capacity, change, and incident ownership.
- Private endpoints add DNS, routing, and lifecycle work; incorrect DNS can
  prevent clients reaching the intended endpoint.
- A linked private DNS zone can break access to other resources of the same
  service type. If such a resource is reached publicly but has private endpoints
  elsewhere, the zone can answer `NXDOMAIN`
  ([private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)).
  Check this before linking a zone, and assess the Fallback to Internet option
  case by case.
- Service-specific support and public-network controls vary and must be checked
  before selection.

## Follow-up

- [ ] Network platform owner: define reusable topology, address allocation,
  egress, DNS, and connectivity ownership standards.
- [ ] Workload owner: validate supported private endpoint behaviour, client DNS,
  and required traffic flows for each selected service.
- [ ] Terraform and policy owners: align implementation and validation with
  GR-001 without treating this ADR as evidence of implemented controls.

## Assumptions and constraints

- Hub-spoke is a reference default, not a requirement for every deployment.
- The architecture does not prescribe a specific routing, firewall, or DNS
  product configuration.
- Private endpoints and public network access controls vary by service; verify
  support before design. Private endpoints do not replace identity or
  application authorisation.

## Sources

- Microsoft Learn: [Hub-spoke network topology in Azure](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke).
- Microsoft Learn: [What is Azure Private Link?](https://learn.microsoft.com/azure/private-link/private-link-overview).
- Microsoft Learn: [Azure Private Endpoint DNS configuration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
