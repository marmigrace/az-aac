# Networking reference architectures

Place networking-domain platform reference architecture documents and
diagrams in this directory. Networking work is partial and not yet verified
end to end.

## Platform designs

- [Hub-and-spoke networking platform](hub-spoke-platform.md) — shared
  connectivity and platform operating boundaries.
- [Private service connectivity and DNS platform](private-service-connectivity-platform.md)
  — private endpoint and DNS integration boundaries.
- [Hybrid connectivity platform](hybrid-connectivity-platform.md) —
  external network and provider connectivity boundaries.
- [Network security and inspection platform](network-security-inspection-platform.md)
  — controlled paths and inspection operating boundaries.
- [Edge connectivity and traffic management platform](edge-connectivity-traffic-management-platform.md)
  — global edge boundaries, including Front Door and Traffic Manager
  exception candidates.
- [Regional traffic management platform](regional-traffic-management-platform.md)
  — Application Gateway and Load Balancer.
- [Azure Bastion administrative access platform](azure-bastion-platform.md) —
  RDP and SSH access to virtual machines without public IP addresses.
- [Azure NAT Gateway outbound connectivity platform](nat-gateway-platform.md)
  — explicit outbound access, addresses and connection capacity.
- [Azure Virtual WAN networking platform](virtual-wan-platform.md) —
  Microsoft-managed hubs, routing choices and limits.
- [Azure DDoS Protection platform](ddos-protection-platform.md) — public IP
  coverage, tier choice, monitoring and response.

## Workload design

The following is an older workload-oriented design, not a platform RA. It has
not been migrated to the platform reference design.

- [Azure landing zone with hub-and-spoke networking](hub-spoke-landing-zone.md):
  standalone Virtual Network and base hub-spoke peering components passed Azure
  tests on 11 December 2026, while the full workload landing zone is not
  deployed.
