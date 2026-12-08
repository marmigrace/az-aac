---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Network Watcher platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; management domain
with networking, security and governance dependencies. Owner and review
unverified.

Use [Network Watcher](https://learn.microsoft.com/azure/network-watcher/network-watcher-overview)
as the shared capability for monitoring and diagnosing Azure infrastructure
networks. Microsoft states it is not intended for platform as a service (PaaS)
monitoring or web analytics. Use [Azure Monitor](azure-monitor-platform.md) for
wider telemetry. This is not a network design or a workload monitoring design.

The platform owner maintains the regional instances, flow logs, connection
monitors and access to them. Consumers supply their flows, endpoints and
incident contacts. Network owners act on findings. Regions, retention, targets
and the operating split are inputs the adopting organisation supplies.

## Capabilities

The [overview](https://learn.microsoft.com/azure/network-watcher/network-watcher-overview)
describes these:

- Monitoring: topology view, and connection monitor for Azure and hybrid
  endpoints.
- Diagnostics: IP flow verify, network security group (NSG) diagnostics, next
  hop, effective security rules, connection troubleshoot, packet capture and
  virtual private network (VPN) troubleshoot.
- Traffic: flow logs stored in Azure Storage, and traffic analytics over them.

Network Watcher is enabled automatically in a region when a virtual network is
created or updated there, unless the subscription opted out. The same page
lists a limit of one instance per region per subscription.

NSG flow logs retire on 30 September 2027 and new ones can no longer be
created. Use virtual network flow logs, and migrate existing NSG flow logs.

## Topology, flows and decisions

**Diagram placeholder:** virtual networks, regional Network Watcher, flow log
storage, Log Analytics workspace, operators and hybrid endpoints. No figure
exists. Flow logs and packet captures describe network traffic, so treat their
storage and readers as a sensitive boundary.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| NW-D1 | Manage the regional instance and its settings as part of the landing zone, rather than relying only on automatic enablement; this adds configuration to own. |
| NW-D2 | Use virtual network flow logs where traffic evidence is needed; storage, analytics and retention add cost. |
| NW-D3 | Use connection monitor for agreed critical paths and the diagnostic tools for incidents; continuous tests need owners and alert routing. |
| NW-D4 | Restrict who can run packet capture and read captures and flow logs; tighter access may slow troubleshooting. |

NW-T1: sensitive traffic data read or kept too long (GR-002). Security and data
owners test allowed and denied access and retention.
NW-T2: a network failure goes unnoticed. Operations tests alert delivery for a
deliberately broken path. Formal threat model and risk acceptance are absent.

## WAF and operations

Reliability: monitor critical paths (NW-D3). Security: protect captures and
logs (NW-D4, [GR-002](../../guardrails/GR-002-encryption-and-tls.md)). Cost
Optimization: agree which networks are logged and for how long (NW-D2), and tag
resources under [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
Operational Excellence: write troubleshooting runbooks around the diagnostic
tools. Performance Efficiency: check service limits before scaling monitors;
current regional limits and pricing are unverified here.

Onboard a network by confirming its region, flow log need and paths to monitor.
On offboarding, remove monitors and apply authorised retention to stored logs.

## Terraform and controls

Azure Verified Modules lists a
[Terraform resource module for Network Watcher](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/).
This repository implements no Network Watcher module, pattern or policy.
Guardrail coverage for this design is unverified.

## Sources and open items

NW-SRC-001: [Network Watcher overview](https://learn.microsoft.com/azure/network-watcher/network-watcher-overview),
opened and checked 2026-12-08. The module index is a Microsoft-maintained list
outside Microsoft Learn, checked the same day.

- NW-OPEN-001: network and security owners agree logging scope, access and
  retention.
- NW-OPEN-002: engineering establishes deployment and policy coverage.
