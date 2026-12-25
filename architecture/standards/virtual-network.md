---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Virtual Network (hub-spoke landing zone) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Virtual Network (hub-spoke landing zone).

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-001 (was VNET-REQ-013) | Must | Use an address space that does not overlap any network this one connects to or plans to connect to. | Overlapping ranges cannot be routed between, so a later peering or on-premises link fails or needs address translation. | Each address range of the virtual network is compared with the address inventory, every connected network and every planned network, and none overlaps. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/concepts-and-best-practices) |
| VNET-STD-002 | Must | Put a network security group on every subnet. | Without a group nothing filters traffic between subnets, and a subnet with no group is open to any other subnet in the virtual network. | Each subnet shows a network security group association, except the subnets named in the exception. | None | The subnet is GatewaySubnet, AzureFirewallSubnet, AzureFirewallManagementSubnet or RouteServerSubnet. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/concepts-and-best-practices) |
| VNET-STD-003 | Must | Turn off default outbound access on every subnet. | Default outbound access gives a virtual machine an implicit public address that nobody reviewed. | Each subnet has default outbound access off and a planned outbound path is tested. A permitted path works and a path nobody approved is refused. The flag alone creates no outbound path. A virtual machine that already has a default outbound IP address keeps it until it is stopped and deallocated. | `false`<br>Input `default_outbound_access_enabled`<br>Our choice: Microsoft makes new virtual networks private by default only for API versions released after 31 March 2026. This standard sets the value on every subnet so an older API or an existing network does not differ. | An Azure service delegates or manages the subnet and private subnets do not apply. A recorded exception also needs a skip of the repository policy check. | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) |
| VNET-STD-006 | Must | Route spoke traffic that leaves Azure through your approved firewall or appliance with user-defined routes. | Traffic that bypasses the firewall or appliance is not inspected or logged, so a compromised workload can send data out unseen. | Each spoke subnet that sends traffic out of Azure has a route table with a route to the approved firewall or appliance, and a test flow shows that it passes through it. | None | The design records another approved egress path. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |
| VNET-REQ-001 | Must | Separate hub and workload networks by the boundaries the network owner selects for workload, environment and trust. | Without a boundary, a compromise in one workload or environment can spread to the others. | A design record names the network owner and shows the boundaries for each workload, environment and trust level. Each boundary is a separate virtual network, subnet or firewall rule. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VNET-REQ-002 | Must | Record ingress, egress and inter-segment flows in an approved flow matrix. | A flow nobody wrote down cannot be reviewed, tested or blocked. | An approved flow matrix lists the source, destination, port and direction of each ingress, egress and inter-segment flow and names the approver and date. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-003 | Must | Give the virtual network component address prefixes in canonical IPv4 form. | A prefix that is not canonical, such as a host address with a mask, is misread or rejected at deployment. | Each prefix passed to the component is a canonical IPv4 CIDR block. The module test rejects a malformed prefix. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/manage-virtual-network) |
| VNET-REQ-004 | Must | Use address space that the network owner has reserved. | Address space nobody reserved can be given to another network, and the overlap shows up only when the networks connect. | Each address range of the virtual network appears in the address inventory with the network owner as the approver. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/plan-for-ip-addressing) |
| VNET-REQ-008 | Must | Use private endpoints to reach supported Azure services. | A private endpoint removes the need for a public address and shrinks the attack surface. | Each supported Azure service that the workload uses has an approved private endpoint in a subnet of the virtual network. | None | An approved exception allows another path for the named service. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |
| VNET-REQ-009 | Must | Give each subnet that needs outbound connectivity an explicit, approved outbound method. | With default outbound access off, a subnet has no internet path until someone gives it one, and an unapproved path is an unreviewed exit. | Each such subnet names its approved outbound method, for example a firewall route or a NAT gateway, and a test shows that the method carries the traffic. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) |
| VNET-REQ-011 | Must | Test that each flow in the approved flow matrix is permitted or denied as recorded. | A rule that looks right can still allow or block the wrong flow, and only a test shows what traffic does. | A dated test record names each flow, its expected result and its actual result. A test uses a new connection, because a changed rule does not end a connection that is already open. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview) |
| VNET-REQ-012 | Must | Give the virtual network component address prefixes that do not overlap or repeat one another. | Azure rejects overlapping ranges in one virtual network, so a repeated or overlapping prefix fails the deployment late. | No two prefixes passed to the component overlap or repeat. The module test rejects an overlapping list. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/manage-virtual-network) |
| VNET-REQ-015 | Must | Resolve private endpoint service names to private addresses for intended clients. | A name that still resolves to the public address sends clients to the public endpoint or makes the connection fail. | A name lookup from each intended client returns the private IP address of the private endpoint. A lookup from a client that is not intended does not need to. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview) |
| VNET-REQ-016 | Must | Disable public network access to supported Azure services. | A service with public access on stays reachable from the internet even when a private endpoint exists. | Each supported Azure service used by the workload shows public network access as disabled. | None | An approved exception names the service and the reason. | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview) |

## Identity

Not applicable: The virtual network holds no identity of its own and the module creates no role assignments. Who may change the network is a platform design choice outside this standard. Unverified.

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-REQ-007 | Must | Encrypt data in transit on workload and connectivity paths with TLS or another approved encrypted transport. | Traffic on a private network can still be read by anything on the path, so the network boundary is not a substitute for encryption. | Each workload and service owner shows a test that its path uses TLS or the approved transport. A virtual network cannot show this, and virtual network encryption is optional. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |

## Resilience

Not applicable: Microsoft says a virtual network is zone redundant where the region supports zones, so this standard sets no redundancy requirement for the network itself. Zone and region choices for public IP addresses, NAT gateways and firewalls belong to their own standards.

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-REQ-019 | Must | Keep a recovery procedure for the virtual network and its dependencies. | A network is deployed once and rarely changed, so nobody knows how to rebuild it until it has to be rebuilt. | The network owner holds a recovery procedure with recovery objectives. A dated exercise shows the network and its routes and rules rebuilt in the time stated. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-004 | Must | Turn on virtual network flow logs. | Without flow logs nobody can show which flows crossed the network, so an investigation has no record to read. | A flow log exists for the virtual network and shows traffic records in its storage account. Container Apps, Functions, App Service and several database services are not covered by virtual network flow logs, so record each such service as a coverage limit. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |
| VNET-STD-007 | Must | Store flow logs in a Standard storage account in the same region as the virtual network. | Flow logging needs a Standard storage account in the network region, and delivery stops when that is not so. | The storage account is Standard performance, not Premium, and its region matches the virtual network. After any change or rotation of a customer-managed key on the account, flow logs are disabled and enabled again and new records appear. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) |
| VNET-STD-008 | Must | Keep flow logs for [your: flow log retention period]. | A retention period that is too short removes evidence before an investigation needs it, and one that is too long adds storage cost. | A retention rule on the flow log storage account covers the flow log blobs and matches the period your organisation set. A rule that does not cover those blobs does not count. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) |
| VNET-REQ-010 | Must | Keep a monitoring procedure for the virtual network and its dependencies. | Without a procedure a failure or an unusual flow is found by users, not by the network owner. | The network owner holds a procedure that lists what is watched, how often, and who receives an alert. The last live exercise is dated. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |

## Threat protection

Not applicable: This standard sets no threat protection requirement. DDoS Protection is an optional module input and is not required here. Whether to require it is for the owner to decide.

## Lifecycle

Not applicable: This standard sets no lock or deletion approval for the virtual network. Whether to require one is for the owner to decide.

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-REQ-017 | Must | Keep a change procedure for the virtual network and its dependencies. | Network changes are hard to roll back, so an unreviewed change can cut off workloads for a long time. | The network owner holds a change procedure that requires evidence before a rule or route change is enforced and names a rollback step. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |
| VNET-REQ-018 | Must | Keep a drift review procedure for the virtual network and its dependencies. | Rules and ranges that nobody reviews fall out of line with the design and leave gaps. | The network owner holds a drift review procedure with an interval, and a dated review record compares the live network with the approved design. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-005 (was VNET-REQ-005) | Must | Tag the virtual network with cost_centre, owner, environment and data_classification. | Without tags nobody can find the owner or the cost of the network. The four key names are this project's choice. | The virtual network carries all four tag keys with non-blank values. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) |
| VNET-REQ-006 | Must | Use virtual network tag values from the approved catalogue. | Free text values split one cost centre or classification into many, which makes cost and classification reports wrong. | Every tag value on the virtual network matches an entry in the approved catalogue of values. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) |
| VNET-REQ-014 | Must | Check virtual network tag values against cost reporting. | Tags that no one reconciles drift from the cost reports, so cost is charged to the wrong owner. | A dated reconciliation shows that the cost centre values on the virtual network match the cost report and lists each difference. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| VNET-STD-001 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | Nothing compares the prefixes with an address inventory. The module rejects overlap inside one address list only. | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VNET-STD-002 | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-001 | None | The association is checked on the plan. An association does not prove that the rules in the group allow only the intended flows. VNET-REQ-011 covers that with path tests. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VNET-STD-003 | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-001 | None | The checks read the subnet setting on the plan. No test deploys a virtual machine to show an approved path works and an unintended path fails. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VNET-STD-004 | You set it | Not checked | None | The example can add a flow log with traffic analytics and leaves it off unless you supply it. No code or policy makes it a requirement and no test shows log delivery. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VNET-STD-005 | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-003 | [GR_003_vnet_tags.py](../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [test_vnet.py](../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py), [GR_003.rego](../../infra/policy-as-code/opa/vnet/GR_003.rego), [GR_003_test.rego](../../infra/policy-as-code/opa/vnet/GR_003_test.rego), [GR-003-vnet-tags.json](../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json), [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| VNET-STD-006 | You set it | Not checked | None | The module writes no routes and no check reads them. The routes belong to the hub-spoke platform standard. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-STD-007 | You set it | Not checked | None | Nothing checks the account type, region or key rotation. The account must also be in the same subscription as the virtual network or in a subscription of the same Microsoft Entra tenant. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VNET-STD-008 | You set it | Not checked | None | The period is the adopter's input and no default is given here. A storage account supports 100 retention rules, and each rule takes 10 blob prefixes. No test reads the rule back. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VNET-REQ-001 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No test or policy checks that boundaries match an approved design. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VNET-REQ-002 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check confirms that an approved flow matrix exists. The flow matrix does not ask for a criticality rating, so the Reliability fit is partial. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-003 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The module accepts IPv4 only. It supports no IPv6 prefix. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| VNET-REQ-004 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check compares prefixes with an address inventory. Microsoft does not require a particular tool for it. | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VNET-REQ-006 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check validates values against a catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| VNET-REQ-007 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | A virtual network cannot prove this, so each workload and service owner must test its own transport. No automated check exists. The module has an optional encryption input and it is off by default. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VNET-REQ-008 | You set it | Not checked | None | No virtual network check of private endpoints. The virtual network runbook does not operate private endpoints. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-009 | You set it | Not checked | [GR_001_vnet_subnets.py](../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego), [GR_001_test.rego](../../infra/policy-as-code/opa/vnet/GR_001_test.rego), [GR-001-vnet-subnets.json](../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The listed policies check that default outbound access is off, not that an approved outbound method exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-010 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The monitoring procedure needs agreed intervals, alert routing and a live exercise. Test kit exception, accepted by the repository owner on 26 December 2026. A throwaway test group cannot prove a procedure that the network owner holds and exercises. The requirement still applies to adopters. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| VNET-REQ-011 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No automated path test. The GR-001 controls check subnet network security group association and default outbound access only. | [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| VNET-REQ-012 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| VNET-REQ-014 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check reconciles costs. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| VNET-REQ-015 | You set it | Not checked | None | No virtual network check of name resolution. The virtual network runbook does not operate private DNS. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-016 | You set it | Not checked | None | A virtual network cannot prove this. The ACR public access check is covered by ACR-REQ-008. The virtual network runbook does not operate service public access settings. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VNET-REQ-017 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The dependency change procedure and rollback checks have not been rehearsed. Test kit exception, accepted by the repository owner on 26 December 2026. A throwaway test group cannot prove a procedure that the network owner holds. The requirement still applies to adopters. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| VNET-REQ-018 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The dependency drift review remains untested. The kit checked drift on one subnet only. Test kit exception, accepted by the repository owner on 26 December 2026. A throwaway test group has no review interval or approved design to compare. The requirement still applies to adopters. | [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| VNET-REQ-019 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The restoration procedure needs agreed objectives and a timed recovery exercise. The requirement does not ask for the procedure to be tested, so the fit is partial. Test kit exception, accepted by the repository owner on 26 December 2026. A throwaway test group has no agreed recovery objectives to time an exercise against. The requirement still applies to adopters. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 17 |
| Cost Optimization | 3 |
| Operational Excellence | 8 |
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

VNET-REQ-003, VNET-REQ-006, VNET-REQ-007, VNET-REQ-009, VNET-REQ-012, VNET-REQ-014, VNET-STD-002, VNET-STD-003, VNET-STD-004, VNET-STD-005, VNET-STD-006, VNET-STD-007, VNET-STD-008.
