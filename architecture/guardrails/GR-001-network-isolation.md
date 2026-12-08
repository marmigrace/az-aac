---
type: guardrail
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# GR-001: Network isolation

## Requirement

Workloads must use explicit network boundaries and controlled connectivity.
Inbound, outbound, and workload-to-workload paths must be limited to documented
business and operational requirements.

## Scope and application

Apply this guardrail to workload networks and to any shared network components
that provide connectivity to them. Use segmentation appropriate to workload,
environment, and trust boundary. Do not treat network placement alone as a
substitute for identity and application-level access controls.

For Azure services that support private endpoints, private endpoints are the
default access path. Disable public network access by default wherever the
service provides that control. If a service does not support private
endpoints or public access must remain enabled for a justified use case, record
the reason, compensating controls, accountable approver, and review or expiry
date. This is an architecture default, not a claim that every Azure service
supports private endpoints or configurable public network access.

## Required controls

- Document approved ingress, egress, and inter-segment flows, including
  operational dependencies such as name resolution.
- Deny unsolicited inbound connectivity by default; expose only approved
  endpoints and ports.
- Use workload/environment segmentation and restrictive network rules. Permit
  only required traffic between segments.
- Use private endpoints for supported Azure services by default. Integrate and
  test private DNS resolution for intended clients; do not assume that
  creating an endpoint alone establishes end-to-end name resolution or access.
  Before linking a private DNS zone, check for resources of the same service
  type that clients reach publicly but that have private endpoints elsewhere:
  the zone can answer `NXDOMAIN` for them
  ([private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)).
  Assess the Fallback to Internet option case by case.
- Keep public network access disabled by default where the service supports
  that setting. Document and approve exceptions, including unsupported
  services and justified public access, with compensating controls and a
  review or expiry date.
- Route outbound traffic through the approved egress design where central
  inspection or control is required; document any direct-egress exception.
- Review network paths and exceptions when workload dependencies or trust
  boundaries change.

## Evidence and operations

Keep the approved flow design, rule ownership, private DNS configuration, and
exception approvals with the workload's architecture and operational records.
Test reachability from representative client networks, including expected
denials and name resolution. Monitor network-rule and connectivity changes, and
review the design periodically.

This is an architecture requirement, not evidence that corresponding
preventive policy or automated checks have been implemented. Those controls
must be aligned with GR-001 by their implementation owners.

## Assumptions and limitations

Private connectivity is conditional on service support and workload
requirements. Routing, DNS, inspection, and availability designs are
environment-specific and require validation before deployment. An approved
exception does not remove identity, authentication, or data-protection
requirements.

## Related artefacts and sources

- Capability register: all domains; apply according to service capability and
  workload network paths.
- ADR: [ADR-0001: Hub-spoke and Private Link networking](../adrs/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn: [Hub-spoke network topology in Azure](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke).
- Microsoft Learn: [What is Azure Private Link?](https://learn.microsoft.com/azure/private-link/private-link-overview).
- Microsoft Learn: [Azure Private Endpoint DNS configuration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
