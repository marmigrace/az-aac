---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Arc-enabled servers platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; compute domain
with identity, network, security, governance and management dependencies. Owner
and review are unverified. It covers managing servers outside Azure through
Azure. It is not a migration design and does not host the servers.

[Arc-enabled servers](https://learn.microsoft.com/azure/azure-arc/servers/overview)
represents physical servers and VMs hosted outside Azure as Azure resources,
through the Azure Connected Machine agent. It is not designed or supported for
managing VMs running in Azure. The platform team is recommended to own
onboarding, scopes, extensions and policy; server owners keep the operating
system, workload, hardware and network. Region, naming, tag values, targets,
approvals and risk acceptance are inputs from the adopting organisation.

## Topology, flows and decisions

**Diagram placeholder:** on-premises and other-cloud servers, proxy or private
link path, DNS, Arc resource, extensions, monitoring and operators. No figure
exists.

The agent connects each server to Azure; actions on the Azure resource, such as
installing an extension, are relayed to the machine. Update Manager, Azure
Monitor, Defender for Cloud and machine configuration are separate capabilities
you choose to enable.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| ARC-D1 | Choose subscription and resource group scopes deliberately. [Treat administrators above the scope as local administrators](https://learn.microsoft.com/azure/azure-arc/servers/security-overview) of sensitive servers, and consider a dedicated subscription for Tier 0 assets. |
| ARC-D2 | Set an agent extension allowlist and disable unused remote access, extensions or machine configuration. Local agent controls take precedence over cloud settings but add server-side change work. |
| ARC-D3 | Choose public endpoints, proxy or [private link scope](https://learn.microsoft.com/azure/azure-arc/servers/private-link-security). Private link needs ExpressRoute or site-to-site VPN and DNS changes; Microsoft Entra ID and Resource Manager traffic still uses the default route unless handled separately. |
| ARC-D4 | Choose the Azure region for each machine to meet data residency; machine metadata is stored there. |
| ARC-D5 | Protect and rotate onboarding credentials, keep agents and extensions current, and follow cloning guidance. |

Private link limits include one Arc private link scope per virtual network, one
scope per machine, and no support for Windows Admin Center or SSH remote access
over the link. Other services need their own private endpoints.

**A private link scope still allows public access by default**
([private link security](https://learn.microsoft.com/en-us/azure/azure-arc/servers/private-link-security)).
Where private-only access is intended, clear the public network access checkbox
on the scope.
The same virtual network and DNS zone cannot serve both Arc resources that use
private link and those that do not, and a server and its scope must be in the
same Azure region.

ARC-T1: a cloud role holder runs code on a server through an extension; test
denied actions (ARC-D1, D2). ARC-T2: a leaked onboarding credential registers
unwanted machines. ARC-T3: loss of connectivity leaves servers unmanaged. The
agent sends a heartbeat every five minutes; a machine shows Disconnected within
15 to 30 minutes and might expire after 45 days, needing reconnection. No
formal threat model or residual-risk acceptance exists.

## WAF and operations

Reliability: keep a local management and recovery path independent of Arc.
Security: ARC-D1 to D3 and D5; you remain responsible for securing the server.
Cost Optimization: enabled services can be charged separately, for example
machine configuration; current prices are **unverified**. Operational
Excellence: alert on disconnected agents and review extensions and access.
Performance Efficiency: measure agent and extension load on constrained hosts.

Onboard a pilot ring first, with owner, tags, scope and network tests. Monitor
agent status. On offboarding, remove extensions and disconnect the machine,
then confirm dependent services and data are handled.

## Terraform and controls

No usable Azure Verified Module exists for Arc machines: the
[AVM index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
lists it as not yet published (checked 2026-12-08). This repository implements
no module, pattern or runnable root. Onboarding runs on the server, so it needs
its own configuration-management process.
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md)
apply to connectivity, encryption and tags. No Checkov, OPA or Azure Policy
coverage for Arc machines is evidenced.

## Sources and open items

Microsoft Learn pages linked above were opened and checked 2026-12-08; the AVM
index is not a Microsoft Learn page. Supported operating systems, regions,
network endpoints and per-service pricing are **unverified**. ARC-OPEN-001:
server and network owners agree scope and connectivity. ARC-OPEN-002: security
agrees allowlists, roles and incident handling.

- [ARC-SRC-001] — [Private link security for Arc-enabled servers](https://learn.microsoft.com/en-us/azure/azure-arc/servers/private-link-security)
