---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Virtual Network (hub-spoke landing zone) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Virtual Network (hub-spoke landing zone), it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Test or runbook | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-001 (was VNET-REQ-013) | Use an address space that does not overlap any network this one connects to or is planned to connect to. | No exception | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/virtual-network/concepts-and-best-practices) | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VNET-STD-002 | Associate a network security group with every subnet. | The subnet is GatewaySubnet, AzureFirewallSubnet, AzureFirewallManagementSubnet or RouteServerSubnet. | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-001 | None | [Microsoft](https://learn.microsoft.com/en-us/azure/virtual-network/concepts-and-best-practices) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VNET-STD-003 | Turn off default outbound access on every subnet. | An Azure service delegates or manages the subnet and private subnets do not apply. A recorded exception also needs a skip of the repository policy check. | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-001 | None | [Microsoft](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VNET-STD-004 | Turn on virtual network flow logs, stored in a storage account in the same region, with a retention your organisation sets. | No exception | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VNET-STD-005 (was VNET-REQ-005) | Tag the virtual network with cost_centre, owner, environment and data_classification (repository tag keys). | No exception | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-003 | [GR_003_vnet_tags.py](../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [test_vnet.py](../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py), [GR_003.rego](../../infra/policy-as-code/opa/vnet/GR_003.rego), [GR_003_test.rego](../../infra/policy-as-code/opa/vnet/GR_003_test.rego), [GR-003-vnet-tags.json](../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json), [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| VNET-STD-006 | Route spoke traffic that leaves Azure through your approved firewall or appliance with user-defined routes. | The design records another approved egress path. | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |

## Also required

These must be met too. They are this repository's own requirements, not Microsoft
recommendations. A linked test or runbook does not show that a test passed or that a
procedure has been exercised.

| ID | Requirement | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- |
| VNET-REQ-001 | Hub and workload networks must be separated by the boundaries the network owner selects for workload, environment and trust. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No test or policy checks that boundaries match an approved design. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VNET-REQ-002 | Ingress, egress and inter-segment flows must be recorded in an approved flow matrix. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check confirms that an approved flow matrix exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-003 | Address prefixes supplied to the VNet component must be canonical IPv4 prefixes. | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| VNET-REQ-004 | Address space must be reserved by the network owner. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check compares prefixes with an address inventory. | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VNET-REQ-006 | Virtual network tag values must come from the approved catalogue. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check validates values against a catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| VNET-REQ-007 | Data in transit on workload and connectivity paths must use TLS or another approved encrypted transport. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | A virtual network cannot prove this; each workload and service owner must test its own transport. No automated check exists (see architecture/standards/all-resources/coverage.yaml). | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VNET-REQ-008 | Supported Azure services must be reached through private endpoints unless an exception is approved. | None | No VNet-side check of private endpoints. The VNet runbook does not operate private endpoints. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-009 | Each subnet that needs outbound connectivity must have an explicit, approved outbound method. | [GR_001_vnet_subnets.py](../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego), [GR_001_test.rego](../../infra/policy-as-code/opa/vnet/GR_001_test.rego), [GR-001-vnet-subnets.json](../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The listed policies check that default outbound access is off, not that an approved outbound method exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-010 | The network owner must maintain a monitoring procedure for the virtual network and its dependencies. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The monitoring procedure needs agreed intervals, alert routing and a live exercise. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| VNET-REQ-011 | Path tests must confirm that each flow in the approved flow matrix is permitted or denied as recorded. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No automated path test. The VNet GR-001 controls check subnet NSG association and default outbound access only (see architecture/standards/all-resources/coverage.yaml). | [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| VNET-REQ-012 | Address prefixes supplied to the VNet component must not overlap or repeat one another. | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| VNET-REQ-014 | Virtual network tag values must be reconciled with cost reporting. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check reconciles costs. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| VNET-REQ-015 | Private endpoint service names must resolve to private addresses for intended clients. | None | No VNet-side check of name resolution. The VNet runbook does not operate private DNS. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-016 | Public network access to supported Azure services must be disabled unless an exception is approved. | None | A virtual network cannot prove this. The ACR public access check is covered by ACR-REQ-008. The VNet runbook does not operate service public access settings. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VNET-REQ-017 | The network owner must maintain a change procedure for the virtual network and its dependencies. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The dependency change procedure and rollback checks have not been rehearsed. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| VNET-REQ-018 | The network owner must maintain a drift review procedure for the virtual network and its dependencies. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The dependency drift review remains untested. The kit checked drift on one subnet only. | [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| VNET-REQ-019 | The network owner must maintain a recovery procedure for the virtual network and its dependencies. | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The restoration procedure needs agreed objectives and a timed recovery exercise. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 15 |
| Cost Optimization | 3 |
| Operational Excellence | 6 |
| Performance Efficiency | 2 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network).
Summaries are in our words; read the source before relying on a row.

55 recommendations: 4 in code, 31 for you to do, 20 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| VNET-MS-001 | Set reliability targets that include the shared network you depend on. | You do it | [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). We set no targets; they are yours. |
| VNET-MS-002 | Analyse failure modes and remove single points of failure in network connections. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [hybrid-connectivity-platform.md](../../architecture/reference-architectures/networking/hybrid-connectivity-platform.md). No failure mode analysis is done for you. |
| VNET-MS-003 | Leave spare IP address space so workloads can scale. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md). The module checks prefix format, not size or headroom. |
| VNET-MS-004 | Know the Azure networking limits that apply to your design. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [private-service-connectivity-platform.md](../../architecture/reference-architectures/networking/private-service-connectivity-platform.md) |
| VNET-MS-005 | Keep network diagrams that follow user flows. | You do it | [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). The platform design has a diagram placeholder with flows; no diagram of your user flows exists. |
| VNET-MS-006 | Add zone or region redundancy to NAT gateways, public IPs, firewalls and networks where needed. | Not covered | No zone or region guidance for these in the VNet slice. |
| VNET-MS-007 | Keep the network simple: fewer DNS zones and straightforward routing. | Not covered | No guidance on reducing DNS zones or simplifying routing. |
| VNET-MS-008 | Test network resilience by simulating connectivity failures. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). Failure and restoration tests are asked for; none is supplied and Chaos Studio is not described. |
| VNET-MS-009 | Monitor traffic flows for effects on reliability. | You do it | [main.tf](../../infra/terraform/examples/virtual-network/main.tf), [virtual-network.md](../../architecture/runbooks/virtual-network.md). The example can add a flow log; it is off unless you supply it. |
| VNET-MS-010 | Size networks and subnets for growth and avoid overlap with connected networks. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md), [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf). The module rejects overlap within one address list only. |
| VNET-MS-011 | Use Standard SKU public IP addresses for zone resilience. | Not covered | The component creates no public IP addresses. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| VNET-MS-012 | Adopt the Azure security baseline for Virtual Network. | Not covered | The baseline has not been mapped here. |
| VNET-MS-013 | Review security group rules and address ranges regularly. | You do it | [virtual-network.md](../../architecture/runbooks/virtual-network.md). A drift review exists; no rule review frequency is set. |
| VNET-MS-014 | Segment with security groups, route external traffic through a firewall, filter internet access by name and use private endpoints while blocking outbound connections. | In code | [main.tf](../../infra/terraform/modules/networking/virtual-network/main.tf), [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego). Partial. Only security group association and default outbound access off are in code. Rules, routes, firewall, name filtering and private endpoints are yours. |
| VNET-MS-015 | Grant network roles with least privilege. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). No role assignments are created. |
| VNET-MS-016 | Limit public IP addresses and prefer private connectivity. | You do it | [GR-001-network-isolation.md](../../architecture/standards/all-resources/GR-001-network-isolation.md), [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md). Private access is the default; nothing limits or checks public IP resources. |
| VNET-MS-055 | Treat network rule changes as design changes and check their effect on live traffic before enforcing them. | You do it | [network-security-inspection-platform.md](../../architecture/reference-architectures/networking/network-security-inspection-platform.md), [virtual-network.md](../../architecture/runbooks/virtual-network.md). Change review and flow testing only; rule impact analyzer is not described. |
| VNET-MS-017 | Use Virtual Network encryption. | You do it | [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf). Optional module input, off by default. Check VM size support before enabling. |
| VNET-MS-018 | Use Virtual Network Verifier to test reachability before production, not in production. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md), [virtual-network.md](../../architecture/runbooks/virtual-network.md). Path tests are required; Verifier itself is not described. |
| VNET-MS-019 | Enable DDoS protection that suits your requirements. | You do it | [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf). Optional module input for an existing DDoS plan, off by default. |
| VNET-MS-020 | Protect segments with security groups, using application security groups where possible. | In code | [main.tf](../../infra/terraform/modules/networking/virtual-network/main.tf), [main.tf](../../infra/terraform/examples/virtual-network/main.tf), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego). Partial. Association only, with no rules of our own. The example group has Azure default rules; no application security groups. |
| VNET-MS-021 | Reach Azure services through private endpoints. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [private-service-connectivity-platform.md](../../architecture/reference-architectures/networking/private-service-connectivity-platform.md). No private endpoint module for this slice. |
| VNET-MS-022 | Consider a Network Security Perimeter for platform services outside the network. | Not covered | Not discussed. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| VNET-MS-023 | Plan high-volume data transfers, using peering and compression to limit cost. | Not covered | No guidance on high-volume or cross-region data transfer cost. |
| VNET-MS-024 | Include network components and cross-region transfer in the cost model. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [virtual-network.md](../../architecture/patterns/networking/virtual-network.md). Cross-region transfer and appliance licensing are not mentioned. |
| VNET-MS-025 | Review costs and remove capabilities you do not use. | Not covered | No review of unused network resources is described. |
| VNET-MS-026 | Reuse private endpoints where you can to reduce cost. | You do it | [private-service-connectivity-platform.md](../../architecture/reference-architectures/networking/private-service-connectivity-platform.md) |
| VNET-MS-027 | Match traffic inspection to the priority and security needs of each flow. | You do it | [network-security-inspection-platform.md](../../architecture/reference-architectures/networking/network-security-inspection-platform.md), [virtual-network.md](../../architecture/runbooks/virtual-network.md) |
| VNET-MS-028 | Choose efficient protocols and compression in application code. | Not covered | Application design is outside this component. |
| VNET-MS-029 | Use shared resources in a central network to avoid duplication. | You do it | [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md), [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md) |
| VNET-MS-030 | Use peering to move traffic directly between networks, and avoid excessive peering. | Not covered | Peering is described as topology only; cost, firewall bypass and peering count are not. |
| VNET-MS-031 | Remove public IP addresses you do not need. | Not covered | No check or runbook step. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| VNET-MS-032 | Make sure the team understands Azure networking concepts. | Not covered | No training guidance. |
| VNET-MS-033 | Document the network design and changes, and keep it simple. | You do it | [virtual-network.md](../../architecture/runbooks/virtual-network.md), [virtual-network.md](../../architecture/patterns/networking/virtual-network.md) |
| VNET-MS-034 | Use design patterns that minimise network traffic, and scan network configuration during builds. | In code | [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego), [GR_001_vnet_subnets.py](../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py). Partial. Subnet and tag checks only; design patterns that minimise traffic are yours. Our CI tests the checks; run them on your own plans. |
| VNET-MS-035 | Deploy all network components with infrastructure as code, in layers. | In code | [main.tf](../../infra/terraform/modules/networking/virtual-network/main.tf), [main.tf](../../infra/terraform/examples/virtual-network/main.tf). Network and subnets only; peering and private endpoints are not covered. |
| VNET-MS-036 | Monitor the networking stack and alert on disruptions. | You do it | [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf), [virtual-network.md](../../architecture/runbooks/virtual-network.md). The module can send logs and metrics if you supply a destination (off by default); no alerts or dashboards are created. |
| VNET-MS-037 | Plan recovery for networking, which is hard to roll back. | You do it | [virtual-network.md](../../architecture/runbooks/virtual-network.md) |
| VNET-MS-038 | Build disaster recovery networking, routes and rules before you need them. | Not covered | Multi-region recovery is out of scope in the reference designs. |
| VNET-MS-039 | Keep production and recovery address ranges separate. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md). Covered only by the general rule against overlap with connected and planned networks. |
| VNET-MS-040 | Let a central team run shared networking. | You do it | [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md), [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md) |
| VNET-MS-041 | Prefer fewer, larger networks, avoid oversized subnets and consider IPv6 where addresses are scarce. | Not covered | No sizing guidance of this kind; the module does not support IPv6. |
| VNET-MS-042 | Manage connectivity centrally with Azure Virtual Network Manager. | Not covered | Not discussed. |
| VNET-MS-043 | Use flow logs, traffic analytics, connection monitor and the Sentinel connector for flow logs. | You do it | [main.tf](../../infra/terraform/examples/virtual-network/main.tf). The example can add a flow log with traffic analytics, off by default. Connection monitor and Sentinel are not covered. |
| VNET-MS-044 | Use service tags and application security groups instead of IP addresses in routes and rules. | Not covered | No rules or routes are written here. |
| VNET-MS-045 | Use managed Virtual Network routing appliances where you need custom routing. | Not covered | Not discussed. |
| VNET-MS-046 | Use central IP address management across many networks. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md). Address reservation is required; no tool is chosen. |
| VNET-MS-047 | Use Network Watcher troubleshooting tools for connection problems. | Not covered | The runbook does not use them. |
| VNET-MS-048 | Evaluate high-scale connected groups for large mesh estates. | Not covered | Not discussed. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| VNET-MS-049 | Define latency and bandwidth targets. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). No targets are set. |
| VNET-MS-050 | Size subnets for projected growth and revisit as use changes. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md) |
| VNET-MS-051 | Test latency and bandwidth with realistic data. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). No test is supplied. |
| VNET-MS-052 | Monitor traffic and latency across regions. | Not covered | No cross-region monitoring. |
| VNET-MS-053 | Enable Network Watcher connection monitor. | Not covered | Not configured or described. |
| VNET-MS-054 | Keep the address space large enough to scale. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md) |

### Requirements not taken from this guide

These requirements meet no recommendation above. Each is our own choice or rests
on another page; do not read it as a recommendation of this guide:

VNET-REQ-003, VNET-REQ-005, VNET-REQ-006, VNET-REQ-007, VNET-REQ-009, VNET-REQ-012, VNET-REQ-014.
