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

The reference architecture needs a repeatable way to do three things:

- separate workload networks and limit traffic between trust boundaries
- share connectivity and DNS without coupling every workload module to them
- reach Azure platform services without public exposure as the default

Terraform modules are flat and independently owned under
`infra/terraform/modules/<domain>/<service>/`. Only the reference landing zone
composes them across domains.

This decision assumes that:

- workloads can be grouped into spokes by an agreed trust and operational boundary
- a central network team can own shared connectivity and DNS standards

Validate topology, addressing, traffic inspection and service support for each
environment.

Microsoft documents hub-spoke as a topology for shared services and
connectivity. It documents Private Link as private connectivity to supported
services. A topology alone does not give complete isolation, and not every
Azure service supports private endpoints.

## Options

| Option | For | Against |
| --- | --- | --- |
| Separate, independently connected workload networks | Simple boundaries for small or isolated deployments | Duplicates shared connectivity and services as workloads grow. Can still suit workloads that need no central services. |
| Hub-spoke with explicit network controls | Shares connectivity and separates workloads | Adds central dependencies and complexity. Routing, DNS, capacity and failure modes need owners. |
| Public service endpoints as the default | Can mean less private DNS and routing work | Does not meet workloads that require private access, and can increase exposure. Use only where justified and controlled. |

## Decision

Use hub-spoke as the default reference topology, with private endpoints as the
default path to supported Azure services. This is a repository recommendation,
not a requirement for every deployment.

- Put shared network capabilities in the hub and workloads in segmented spokes.
- Define allowed inter-spoke and hub-to-spoke flows. Peering or shared placement
  does not authorise application traffic.
- Include private DNS and client name resolution in configuration and validation.
- Disable public network access by default where the service supports it.
- Where private endpoints or public access controls are unsupported, or public
  access is justified, record an exception. Give the reason, compensating
  controls, accountable approver and review or expiry date.
- Compose shared and workload modules in the reference landing zone. A module
  does not call a sibling module.

This decision does not choose a routing, firewall or DNS product configuration.
The [virtual network standard](../virtual-network.md) says what each
virtual network must have.
[GR-001](../all-resources/GR-001-network-isolation.md) and
[GR-002](../all-resources/GR-002-encryption-and-tls.md) apply.

## Consequences

Benefits:

- Workload separation and shared connectivity start from the same design.
- Private DNS and allowed traffic paths become explicit design work.
- Network modules stay independent and are composed centrally.

Costs and risks:

- The hub can become a dependency or bottleneck. It needs availability,
  capacity, change and incident owners.
- Private endpoints add DNS, routing and lifecycle work. Wrong DNS can stop
  clients reaching the endpoint.
- A linked private DNS zone can break access to other resources of the same
  service type. A resource reached publicly, with private endpoints elsewhere,
  can get `NXDOMAIN`
  ([private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)).
  Check this before you link a zone. Assess the Fallback to Internet option case
  by case.
- Service support and public network controls vary. Check them before design.
- Private endpoints do not replace identity or application authorisation.

Follow-up:

- [ ] Network platform owner: define topology, address allocation, egress, DNS
  and connectivity ownership standards.
- [ ] Workload owner: validate private endpoint behaviour, client DNS and
  required flows for each service.
- [ ] Terraform and policy owners: align implementation and validation with
  GR-001. This ADR is not evidence that controls exist.

## Sources

- Microsoft Learn: [Hub-spoke network topology in Azure](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke).
- Microsoft Learn: [What is Azure Private Link?](https://learn.microsoft.com/azure/private-link/private-link-overview).
- Microsoft Learn: [Azure Private Endpoint DNS configuration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
