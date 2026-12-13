# Networking patterns

Select the traffic path and confirm who controls routing, name resolution and cutover.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [Bastion](bastion-standard.md) | Use a private Premium host. Test native client access and an independent recovery route. | [Example](../../../infra/terraform/examples/bastion/README.md) | [Runbook](../../runbooks/bastion-operations.md) |
| [DDoS Protection](ddos-standard.md) | Create a plan and alerts for known addresses. The network owner controls association and verifies coverage. | [Example](../../../infra/terraform/examples/ddos-protection/README.md) | [Runbook](../../runbooks/ddos-protection-operations.md) |
| [Edge traffic management](edge-global.md) | Direct clients to a standby endpoint. Check both origins, certificates and DNS cache expiry. | [Example](../../../infra/terraform/examples/edge-traffic-management/README.md) | [Runbook](../../runbooks/edge-traffic-management.md) |
| [Network security and inspection](firewall-standard.md) | Review each component separately. Forwarding remains blocked until both traffic directions pass inspection checks. | Separate components · [Security group](../../../infra/terraform/examples/network-security-group/README.md), [Routes](../../../infra/terraform/examples/route-table/README.md), [Policy](../../../infra/terraform/examples/firewall-policy/README.md), [Firewall](../../../infra/terraform/examples/azure-firewall/README.md) | [Runbook](../../runbooks/network-security-inspection-operations.md) |
| [Hub and spoke](hub-spoke-platform.md) | Compose a hub, spokes and peerings. Verify routes, security controls and client connections. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) | [Runbook](../../runbooks/hub-spoke-platform.md) |
| [Hybrid connectivity](hybrid-standard.md) | Prepare a redundant gateway. Confirm both tunnels, approved routes and remaining capacity with the site owner. | [Example](../../../infra/terraform/examples/hybrid-connectivity/README.md) | [Runbook](../../runbooks/hybrid-connectivity.md) |
| [Regional traffic management](loadbalancing-regional.md) | Use a private TCP listener on port 443. Supply healthy backends and verify application certificates. | [Example](../../../infra/terraform/examples/regional-traffic-management/README.md) | [Runbook](../../runbooks/regional-traffic-management-operations.md) |
| [NAT Gateway](natgateway-standard.md) | Reserve a StandardV2 gateway and static address. Review filtering and attach the subnet separately. | [Example](../../../infra/terraform/examples/nat-gateway/README.md) | [Runbook](../../runbooks/nat-gateway-operations.md) |
| [Private connectivity](privatelink-standard.md) | Approve the endpoint, verify private resolution and test registry access from permitted and untrusted clients. | Separate components · [DNS zone](../../../infra/terraform/examples/private-dns-zone/README.md), [Endpoint](../../../infra/terraform/examples/private-endpoint/README.md) | [Runbook](../../runbooks/private-connectivity-operations.md) |
| [Virtual Network](virtual-network.md) | Define a network and subnet. Check security rules against actual workload paths. | [Example](../../../infra/terraform/examples/virtual-network/README.md) | [Runbook](../../runbooks/virtual-network.md) |
| [Virtual WAN](vwan-standard.md) | Prepare a regional hub with no branch connections. Review advertised routes before connecting sites. | [Example](../../../infra/terraform/examples/virtual-wan/README.md) | [Runbook](../../runbooks/virtual-wan-operations.md) |

Check the [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md) and [network design decision](../../standards/decisions/0001-hub-spoke-private-link-networking.md). The [network foundations handover](../../../docs/architecture/network-foundations/README.md) explains how to test the components together. The [Virtual Network](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) and [hub-spoke platform](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md) evidence records cover the 11 December 2026 Azure component tests.

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
Check the [pattern index](../README.md) for maturity and the [coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
