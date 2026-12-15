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
| VNET-STD-001 (was VNET-REQ-013) | Must | Use an address space that does not overlap any network this one connects to or is planned to connect to. | Two networks with the same address space cannot be connected to the same on-premises network without routing problems, and a range that holds resources is hard to change. | The address plan shows no overlap between each address prefix of this network and any range of a connected or planned network, including on-premises ranges. The module checks overlap within one address list only (VNET-REQ-012). | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/concepts-and-best-practices) |
| VNET-STD-002 | Must | Assign a network security group to every subnet. | A subnet with no network security group has no rule set between it and the traffic that can reach it. | Every subnet that is not exempt shows an associated network security group in the same subscription and location as the virtual network. | None | The subnet is GatewaySubnet, AzureFirewallSubnet, AzureFirewallManagementSubnet or RouteServerSubnet. Other controls on the subnet still apply. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/concepts-and-best-practices) |
| VNET-STD-003 | Must | Turn off default outbound access on every subnet. | A subnet with default outbound access sends traffic to the internet from an address that Azure owns and can change. | `defaultOutboundAccess` is `false` on every subnet. | `false`<br>Input `default_outbound_access_enabled`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access). The page sets the property to false by default only for new virtual networks made with the API released after 31 March 2026, so set it yourself. | An Azure service delegates or manages the subnet and private subnets do not apply. A recorded exception also needs a skip of the repository policy check. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) |
| VNET-STD-006 | Must | Route spoke traffic that leaves Azure through your approved firewall or appliance with user-defined routes. | Spoke traffic that leaves Azure by the default route is not inspected or logged by the firewall. | The effective routes of a network interface in each spoke subnet show 0.0.0.0/0 with a next hop type of virtual appliance, and the appliance is the approved firewall or appliance. No route table with a 0.0.0.0/0 route is on a gateway subnet that serves a VPN gateway. | None | The design records another approved egress path. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |
| VNET-REQ-001 | Must | Separate hub and workload networks by the boundaries the network owner selects for workload, environment and trust. | Networks that share a boundary across workloads or environments let a fault or breach spread between them. | The approved design records each boundary and its owner, and each hub and workload network sits inside the boundary it names. | None | Approved exception only | Our choice |
| VNET-REQ-002 | Must | Record ingress, egress and inter-segment flows in an approved flow matrix. | Flows that are not written down cannot be allowed, denied or tested on purpose. | An approved flow matrix names each ingress, egress and inter-segment flow, its owner and its approval. | None | Approved exception only | Our choice |
| VNET-REQ-003 | Must | Use canonical IPv4 prefixes for every address prefix supplied to the VNet component. | A prefix with host bits set describes a different range from the one intended. | The module rejects an address prefix with host bits or an invalid format at plan time. | None | Approved exception only | Our choice |
| VNET-REQ-004 | Must | Require the network owner to reserve address space before the virtual network uses it. | Address space taken without the network owner can collide with a range that is already in use or planned. | The network owner's address inventory lists each address prefix of the virtual network, with its owner. | None | Approved exception only | Our choice |
| VNET-REQ-008 | Must | Use private endpoints to reach supported Azure services. | A service reached over its public address exposes that path to the internet. | Each supported Azure service used from the network has an approved private endpoint connection. | None | An approved exception is recorded for the service. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/secure-virtual-network) |
| VNET-REQ-009 | Must | Give each subnet that needs outbound connectivity an explicit, approved outbound method. | A private subnet has no default outbound access, so a workload with no explicit method cannot reach public endpoints. | Each such subnet shows an approved method: a NAT gateway on the subnet, a firewall or appliance reached by a user-defined route, a public IP address on the network interface, or an outbound rule on a Standard public load balancer. No route relies on a next hop type of Internet in a private subnet. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) |
| VNET-REQ-011 | Must | Test that each flow in the approved flow matrix is permitted or denied as recorded. | A flow that was never tested can be open when it should be closed, or closed when it should be open. | A dated path test result for each flow in the matrix matches the matrix. Tests open new connections, because removing a rule leaves existing connections uninterrupted. | None | Approved exception only | Our choice |
| VNET-REQ-012 | Must | Use address prefixes that do not overlap or repeat one another in the VNet component. | Overlapping or repeated prefixes in one network give ambiguous routing. | The module rejects a list of address prefixes that overlap or repeat at plan time. | None | Approved exception only | Our choice |
| VNET-REQ-015 | Must | Resolve private endpoint service names to private addresses for intended clients. | A name that resolves to a public address sends the client around the private endpoint. | Resolving each service name from each intended client returns a private address. | None | Approved exception only | Our choice |
| VNET-REQ-016 | Must | Turn off public network access to supported Azure services. | A service that accepts public connections can be attacked from the internet even when a private endpoint exists. | Each supported Azure service used from the network shows public network access disabled. | None | An approved exception is recorded for the service. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/secure-virtual-network) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-013 | Must | Limit network role assignments to the settings each person's job needs. | A broad network role lets one account change routes and rules for every workload that uses the network. | Role assignments that can change the virtual network, its subnets, rules and routes, such as Network Contributor, are held only by people and groups that need them, at the narrowest scope that does the job. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/secure-virtual-network) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-014 | Should | Turn on Virtual Network encryption.<br>Applies when: The network is in an Azure public region and its virtual machines use sizes that support Virtual Network encryption and Accelerated Networking. | Without it nothing enforces encryption of traffic between virtual machines in the network. | Virtual network encryption is enabled with enforcement AllowUnencrypted. Existing virtual machines were stopped and started after enabling it. Flow logs confirm whether traffic between virtual machines is encrypted. | `AllowUnencrypted`<br>Input `encryption_enforcement`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-encryption-overview). The page says it is the only supported enforcement at general availability. The module also accepts DropUnencrypted. | Record why | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |
| VNET-REQ-007 | Must | Use TLS or another approved encrypted transport for data in transit on workload and connectivity paths. | Unencrypted traffic on a path can be read or changed by anyone who can see that path. | Each workload and service owner has a dated test result that shows its own paths use TLS or another approved encrypted transport. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/secure-virtual-network) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-012 | Should | Create the virtual network in a region that supports availability zones. | Zone redundancy applies only in regions with availability zones, and the service has no defined service-level agreement. | The region of the virtual network offers availability zones. Nothing is configured: the reliability page says zone redundancy is automatic and has no extra cost there. | None | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-virtual-network) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-REQ-019 | Must | Keep a recovery procedure for the virtual network and its dependencies. | A lost network with no agreed way back to service has an unplanned and slow recovery. | A written recovery procedure rebuilds the virtual network and its dependencies from code. The reliability page says virtual networks store no data that needs backup, and rebuilding needs the virtual machines and other resources redeployed. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-004 | Must | Turn on virtual network flow logs for every virtual network. | Without flow logs nobody can show which traffic crossed the network when an incident is investigated. | A virtual network flow log is enabled with this virtual network as its target. Its record names a storage account (VNET-STD-007) and a retention (VNET-STD-008). | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-network/secure-virtual-network) |
| VNET-STD-007 | Must | Store virtual network flow logs in a Standard storage account in the same region as the virtual network. | A Premium storage account or one in another region is not supported, so the flow log cannot be relied on. | The storage account named by the flow log is in the same region as the virtual network, and its performance tier is Standard. It may sit in another subscription of the same Microsoft Entra tenant. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) |
| VNET-STD-008 | Must | Retain flow log data for [your: flow log retention days] days. | Logs kept too briefly cannot support an investigation, and logs kept without limit add storage cost. | The flow log retention equals the retention your organisation sets. A value of 0 keeps data until someone deletes it, and the page says the retention option needs a Standard general-purpose v2 storage account. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-manage) |
| VNET-REQ-010 | Must | Keep a monitoring procedure for the virtual network and its dependencies. | Without a procedure, a fault in the network is found when a workload fails. | A written monitoring procedure names the signals, the alert recipients and the response for the virtual network and each dependency. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-015 | Should | Enable Azure DDoS Protection for the virtual network or for each public IP address in it.<br>Applies when: The virtual network hosts public IP addresses. | A public IP address with no DDoS protection can be taken offline by a volumetric attack. | The virtual network uses a DDoS protection plan, or each public IP address in it has DDoS IP Protection turned on. | None | Record why | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-010 | Must | Move each network security group flow log to a virtual network flow log before 30 September 2027.<br>Applies when: A network security group flow log exists. | Network security group flow logs retire on 30 September 2027, so a flow record that relies on them ends. | No network security group flow log is left after the retirement date, and each virtual network that had one has a virtual network flow log. The old flow log is disabled before the new one is enabled on the same workload, to avoid duplicate records and cost. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-overview) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-009 | Must | Turn flow logs off and on again after the storage account's customer-managed key changes.<br>Applies when: The flow log storage account is encrypted with a customer-managed key. | Virtual network flow logs stop working after the key changes until they are disabled and enabled again. | Each customer-managed key change on a flow log storage account has a dated record that the flow log was disabled and enabled again, and new log blobs appear afterwards. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) |
| VNET-STD-011 | Should | Stop and deallocate each virtual machine in a subnet after the subnet is made private.<br>Applies when: An existing subnet that holds virtual machines is changed to private. | A virtual machine keeps its default outbound IP address until it is stopped and deallocated, so the subnet is not private in effect. | Each virtual machine in the subnet was stopped and deallocated after the change. `defaultOutboundConnectivityEnabled` on its network interface shows the default outbound IP address is no longer allocated. The page does not state the passing value. | None | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) |
| VNET-REQ-017 | Must | Keep a change procedure for the virtual network and its dependencies. | An unplanned change to routes, rules or address space can cut off workloads. | A written change procedure covers the virtual network, subnets, rules, routes, peering, gateways, private endpoints and DNS. | None | Approved exception only | Our choice |
| VNET-REQ-018 | Must | Keep a drift review procedure for the virtual network and its dependencies. | A change made outside the code goes unseen until it breaks something. | A written drift review procedure names the interval, the dependencies it covers and the owner. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VNET-STD-005 (was VNET-REQ-005) | Must | Tag the virtual network with cost_centre, owner, environment and data_classification. | A virtual network without these tags cannot be charged to an owner or classified for handling. | The virtual network carries a non-blank value for each of the four tag keys. The keys are a repository choice (GR-003). | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) |
| VNET-REQ-006 | Must | Use tag values from the approved catalogue on the virtual network. | Free-text tag values split cost and classification reports into groups that mean the same thing. | Each tag value on the virtual network appears in the approved catalogue. | None | Approved exception only | Our choice |
| VNET-REQ-014 | Must | Check virtual network tag values against cost reporting. | Tag values that cost reports do not use leave spend unassigned. | A dated reconciliation shows cost reports use the same tag values, or each difference has a recorded reason. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| VNET-STD-001 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The concepts page advises no overlap with the organisation's other in-use ranges. Overlap with a planned network is our choice. No check compares prefixes with an address inventory, and the 2026-12-11 Azure run did not check this line. | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VNET-STD-002 | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-001 | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [GR_001_vnet_subnets.py](../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py), [test_vnet.py](../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego), [GR_001_test.rego](../../infra/policy-as-code/opa/vnet/GR_001_test.rego), [GR-001-vnet-subnets.json](../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json), [evidence-2026-12-11.md](../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) | The module requires a group ID for each non-exempt subnet and rejects one on a reserved subnet. Checkov and OPA check the plan, and the 2026-12-11 Azure run read one subnet back with a group. The Azure Policy definition defaults to Audit, and its assignment, scope and effect are unverified. The checks do not read the group's rules. The gateway settings, firewall FAQ and route server FAQ pages say a group is not supported on GatewaySubnet, AzureFirewallSubnet and RouteServerSubnet. No page read covers AzureFirewallManagementSubnet, so that exemption is unverified. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VNET-STD-003 | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-001 | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [GR_001_vnet_subnets.py](../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py), [test_vnet.py](../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego), [GR_001_test.rego](../../infra/policy-as-code/opa/vnet/GR_001_test.rego), [GR-001-vnet-subnets.json](../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json), [evidence-2026-12-11.md](../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) | The module sets the input to false for each subnet unless a subnet says otherwise. The 2026-12-11 Azure run read the property back as false, then found a hand change to true as drift. The page says existing virtual networks are not changed and earlier API versions keep the earlier default, so an existing network stays as it is until its subnets are changed. A private subnet needs an explicit outbound method (VNET-REQ-009) and breaks routes with next hop type Internet. The subnet page labels Private Subnet as Preview, while the default outbound page gives no status, so general availability is open. No virtual machine was deployed, so loss of the default outbound IP address was not tested. The Azure Policy definition defaults to Audit and its assignment is unverified. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VNET-STD-004 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The module creates no flow log. The example root creates one only when its flow_log input is supplied, so nothing sets it by default. No check looks for it, and the 2026-12-11 Azure run supplied none. The runbook step is untested. Traffic analytics has no free tier, so cost applies if it is added. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VNET-STD-005 | [virtual-network](../../infra/terraform/modules/networking/virtual-network) | GR-003 | [GR_003_vnet_tags.py](../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [test_vnet.py](../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py), [GR_003.rego](../../infra/policy-as-code/opa/vnet/GR_003.rego), [GR_003_test.rego](../../infra/policy-as-code/opa/vnet/GR_003_test.rego), [GR-003-vnet-tags.json](../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json), [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [evidence-2026-12-11.md](../../infra/tests/azure/virtual-network/evidence-2026-12-11.md), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The 2026-12-11 Azure run read the virtual network's tags back and passed. It did not read tags on the network security group. The Azure Policy definition's assignment, scope and effect are unverified. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| VNET-STD-006 | You set it | Not checked | None | The module takes a route table ID for each subnet but creates no route table, and the example root cannot attach one. No test or policy reads routes. The 2026-12-11 Azure run built no firewall, appliance or route table. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-STD-007 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | Nothing checks the region or the tier. The runbook tells the operator to confirm the region. The page lists both as storage account requirements, so this is the feature's constraint made into a line, not a Microsoft recommendation. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| VNET-STD-008 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No authority gives a retention value, so there is no default. The example root takes retention_days as an input. Nothing checks the value against the organisation's retention, and the runbook step is untested. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| VNET-STD-009 | You set it | Not checked | None | No runbook step, code or check covers key rotation. The page gives disabling and enabling again as the fix. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| VNET-STD-010 | You set it | Not checked | None | The module and example root create virtual network flow logs only. Nothing finds network security group flow logs in an existing estate, and no runbook step covers the move. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| VNET-STD-011 | You set it | Not checked | None | No runbook step, code or check covers it. The 2026-12-11 Azure run deployed no virtual machine. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| VNET-STD-012 | You set it | Not checked | None | The region is an adopter input (location). The module only checks that it is not blank, and no check looks for availability zones. Virtual Network is a single-region service, so a regional outage makes the network unavailable (VNET-REQ-019). | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| VNET-STD-013 | You set it | Not checked | None | The module creates no role assignment and no access review has been run. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| VNET-STD-014 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl) | The module input encryption_enforcement defaults to null, which is off, so nothing sets it. The plan test shows AllowUnencrypted reaches the virtual network. It has not run in Azure. The module also accepts DropUnencrypted, which the page says will be supported in the future. The page says encryption applies only between virtual machines, is in public preview in Azure Government, and must not be used for sizes without Accelerated Networking support. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VNET-STD-015 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl) | The module input ddos_protection_plan_id takes the ID of an existing plan and defaults to null, so nothing sets it. The module creates no public IP address and no IP protection. The plan test shows the plan ID reaches the virtual network. It has not run in Azure. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-001 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No test or policy checks that boundaries match an approved design. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| VNET-REQ-002 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check confirms that an approved flow matrix exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-003 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The module's own plan tests cover this. They are plan-time tests with a mock provider and did not run in Azure. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| VNET-REQ-004 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check compares prefixes with an address inventory. | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| VNET-REQ-006 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check validates values against a catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| VNET-REQ-007 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | A virtual network cannot prove this; each workload and service owner must test its own transport. No automated check exists (see architecture/standards/all-resources/coverage.yaml). | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VNET-REQ-008 | You set it | Not checked | None | No VNet-side check of private endpoints. The VNet runbook does not operate private endpoints. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-009 | You set it | Not checked | [GR_001_vnet_subnets.py](../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego), [GR_001_test.rego](../../infra/policy-as-code/opa/vnet/GR_001_test.rego), [GR-001-vnet-subnets.json](../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The listed policies check that default outbound access is off, not that an approved outbound method exists. The module accepts a NAT gateway ID and a route table ID for each subnet. The 2026-12-11 Azure run's test subnet had no outbound method. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-010 | You set it | Not checked | None | No monitoring procedure exists. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| VNET-REQ-011 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No automated path test. The VNet GR-001 controls check subnet NSG association and default outbound access only (see architecture/standards/all-resources/coverage.yaml). | [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| VNET-REQ-012 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl), [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The module's own plan tests cover this. They are plan-time tests with a mock provider and did not run in Azure. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| VNET-REQ-014 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | No check reconciles costs. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| VNET-REQ-015 | You set it | Not checked | None | No VNet-side check of name resolution. The VNet runbook does not operate private DNS. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VNET-REQ-016 | You set it | Not checked | None | A virtual network cannot prove this. The ACR public access check is covered by ACR-REQ-008. The VNet runbook does not operate service public access settings. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| VNET-REQ-017 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The runbook covers changes to the virtual network and its subnets only, and is untested. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| VNET-REQ-018 | You set it | Not checked | [virtual-network.md](../../architecture/runbooks/virtual-network.md) | The runbook reviews the virtual network, routes and security rules only, and is untested. The 2026-12-11 Azure run found one hand change to default outbound access as drift. | [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| VNET-REQ-019 | You set it | Not checked | None | No recovery procedure or test exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 21 |
| Cost Optimization | 3 |
| Operational Excellence | 11 |
| Performance Efficiency | 2 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network).
Also used: <https://learn.microsoft.com/en-us/azure/virtual-network/secure-virtual-network>.
Also used: <https://learn.microsoft.com/en-us/azure/virtual-network/concepts-and-best-practices>.
Also used: <https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access>.
Also used: <https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-manage-subnet>.
Also used: <https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview>.
Also used: <https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-udr-overview>.
Also used: <https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-encryption-overview>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-virtual-network>.
Also used: <https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview>.
Also used: <https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-manage>.
Also used: <https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-overview>.
Also used: <https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpn-gateway-settings>.
Also used: <https://learn.microsoft.com/en-us/azure/firewall/firewall-faq>.
Also used: <https://learn.microsoft.com/en-us/azure/route-server/route-server-faq>.
Also used: <https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging>.
Also used: <https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/virtual-network-security-baseline>.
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
| VNET-MS-006 | Add zone or region redundancy to NAT gateways, public IPs, firewalls and networks where needed. | Not covered | Only the virtual network's own region is covered (VNET-STD-012). Zone or region redundancy for NAT gateways, public IP addresses and firewalls is not covered. |
| VNET-MS-007 | Keep the network simple: fewer DNS zones and straightforward routing. | Not covered | No guidance on reducing DNS zones or simplifying routing. |
| VNET-MS-008 | Test network resilience by simulating connectivity failures. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). Failure and restoration tests are asked for; none is supplied and Chaos Studio is not described. |
| VNET-MS-009 | Monitor traffic flows for effects on reliability. | You do it | [main.tf](../../infra/terraform/examples/virtual-network/main.tf), [virtual-network.md](../../architecture/runbooks/virtual-network.md). The example can add a flow log; it is off unless you supply it. |
| VNET-MS-010 | Size networks and subnets for growth and avoid overlap with connected networks. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md), [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf). The module rejects overlap within one address list only. |
| VNET-MS-011 | Use Standard SKU public IP addresses for zone resilience. | Not covered | The component creates no public IP addresses. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| VNET-MS-012 | Adopt the Azure security baseline for Virtual Network. | Not covered | The baseline page says it follows an earlier benchmark version (v1.0) and points to the secure virtual network guide. Parts of that guide are mapped in this standard. The baseline itself has not been mapped. |
| VNET-MS-013 | Review security group rules and address ranges regularly. | You do it | [virtual-network.md](../../architecture/runbooks/virtual-network.md). A drift review exists; no rule review frequency is set. |
| VNET-MS-014 | Segment with security groups, route external traffic through a firewall, filter internet access by name and use private endpoints while blocking outbound connections. | In code | [main.tf](../../infra/terraform/modules/networking/virtual-network/main.tf), [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf), [GR_001.rego](../../infra/policy-as-code/opa/vnet/GR_001.rego). Partial. Only security group association and default outbound access off are in code. Rules, routes, firewall, name filtering and private endpoints are yours. |
| VNET-MS-015 | Grant network roles with least privilege. | You do it | [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md), [hub-spoke-platform.md](../../architecture/reference-architectures/networking/hub-spoke-platform.md). No role assignments are created. |
| VNET-MS-016 | Limit public IP addresses and prefer private connectivity. | You do it | [GR-001-network-isolation.md](../../architecture/standards/all-resources/GR-001-network-isolation.md), [hub-spoke-landing-zone.md](../../architecture/reference-architectures/networking/hub-spoke-landing-zone.md). Private access is the default; nothing limits or checks public IP resources. |
| VNET-MS-055 | Treat network rule changes as design changes and check their effect on live traffic before enforcing them. | You do it | [network-security-inspection-platform.md](../../architecture/reference-architectures/networking/network-security-inspection-platform.md), [virtual-network.md](../../architecture/runbooks/virtual-network.md). Change review and flow testing only; rule impact analyzer is not described. |
| VNET-MS-017 | Use Virtual Network encryption. | You do it | [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf). Optional module input, off by default (VNET-STD-014). Check VM size support before enabling. The module also accepts DropUnencrypted, which the encryption page says will be supported in the future. |
| VNET-MS-018 | Use Virtual Network Verifier to test reachability before production, not in production. | You do it | [virtual-network.md](../../architecture/patterns/networking/virtual-network.md), [virtual-network.md](../../architecture/runbooks/virtual-network.md). Path tests are required; Verifier itself is not described. |
| VNET-MS-019 | Enable DDoS protection that suits your requirements. | You do it | [variables.tf](../../infra/terraform/modules/networking/virtual-network/variables.tf). Optional module input for an existing DDoS plan, off by default (VNET-STD-015). |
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
| VNET-MS-043 | Use flow logs, traffic analytics, connection monitor and the Sentinel connector for flow logs. | You do it | [main.tf](../../infra/terraform/examples/virtual-network/main.tf). The example can add a flow log with traffic analytics, off by default. Traffic analytics has no free tier. Connection monitor and Sentinel are not covered. |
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

VNET-REQ-003, VNET-REQ-006, VNET-REQ-007, VNET-REQ-009, VNET-REQ-012, VNET-REQ-014, VNET-STD-002, VNET-STD-003, VNET-STD-005, VNET-STD-007, VNET-STD-008, VNET-STD-009, VNET-STD-010, VNET-STD-011.
