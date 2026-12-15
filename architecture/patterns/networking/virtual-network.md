---
type: pattern
maturity: buildable
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Virtual Network golden component

## Document information

| Field | Value |
| --- | --- |
| Maturity | Buildable; module and single-service root exist, no end-to-end verification. Networking work is partial and not yet verified end to end |
| Version | 0.1 |
| Domain | Networking |
| Owner | Network platform owner; Terraform and policy owners to confirm |
| Last reviewed | 2026-12-08 |

## Purpose and selection

Recommend one reusable Azure Virtual Network (VNet) for a hub or workload spoke.
The [landing-zone reference](../../reference-architectures/networking/hub-spoke-landing-zone.md)
owns the topology and end-to-end flows; the component creates a network and the subnets you specify. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended, not Accepted. See Microsoft's [VNet overview](https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview).

| Requirement | Recommended decision | Trade-off and verification |
| --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md): defined boundaries and approved flows | Use a separate VNet where the network owner has selected a hub or spoke boundary. | A VNet alone neither approves flows nor enforces all segmentation; independently design and test subnet, NSG, routing and connectivity controls. |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): protect data in transit | Workload and connectivity owners provide approved encrypted transport on applicable paths. | This component does not configure TLS or prove encryption of workload traffic. |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): cost metadata | Require the four exact tag keys with operator-approved values on the VNet. | Validate actual tags and cost allocation; this does not tag external resources. |

A separate VNet is not automatically needed for every workload. A different
segmentation design may fit after security, operational and cost review.

## Assumptions, dependencies and boundaries

| Dependency | Owner and required decision |
| --- | --- |
| Azure scope and resource group | Platform owner supplies an existing resource group, approved region, runtime subscription selection and least-privilege deployment identity. Verify permissions, region, quotas and naming. |
| Address management | Network owner reserves non-overlapping address space against connected VNets and hybrid networks, including growth. Local syntax validation cannot establish organisation-wide uniqueness. |
| Subnets and rules | Network owner supplies subnet definitions and security group and route table IDs as module inputs, as required by the approved flow matrix; the module creates the subnets and associations. The security groups, their rules and route tables are managed separately. Prevent two Terraform configurations from managing the same subnets. |
| Peering and connectivity | Network owner separately approves and configures peering, gateway or other connectivity, egress and inspection. Explicitly review forwarded traffic, gateway transit, route propagation and both directions; do not infer authorisation from connectivity. |
| DNS and private services | Network and service owners separately design DNS, private endpoints, service public-access settings and client resolution where required. No private endpoint or DNS integration is created here. |
| Governance and operations | Governance owner supplies approved tag values and policy scope; security and workload owners approve flows, encryption, exceptions and monitoring. Terraform operator supplies protected state and change controls. |

The module creates one VNet and the subnets you list. Each subnet must have a
network security group that you supply, except Azure reserved subnets. It does
not create security groups, route tables, NAT gateways, peering, gateways,
firewalls, private endpoints, DNS zones, role assignments or policy
assignments. The example root adds one security group with Azure's default
rules only. It rejects `AzureBastionSubnet` and cannot attach a NAT gateway or
route table, so its subnets get no outbound internet path from the root. Call
the module directly for either need. Inputs do not grant traffic permissions, and a security group with
default rules is not proof of isolation. Review system routes and default rules
against approved flows; see [network security groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
and [routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview).
The VNet must not be used for workloads until the required external controls
and their verification are in place.

### Default outbound access

For API versions released after 31 March 2026, new virtual networks default to
private subnets, which need an explicit outbound method. See
[default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access).
The module sets default outbound access to false unless you override it.
An override requires a delegated or managed service where private subnets do
not apply, a recorded exception and a separate policy skip under VNET-STD-003. The network
owner must design and test an explicit outbound method for any subnet that
needs one, and can attach it with `route_table_id` or `nat_gateway_id`.

**Warning for existing subnets:** a change to or from a private subnet takes
effect on existing virtual machines only after they are stopped and deallocated.
Configured routes with next hop type `Internet` break in a private subnet. Plan
both before applying the module to a subnet that is in use; see the
[runbook](../../runbooks/virtual-network.md#add-or-change-a-subnet-or-connection).

## Golden component and parameters

| Field | Recommended contract |
| --- | --- |
| Implementation status | Module and root exist; not verified end-to-end or declared deployable. |
| Terraform component | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md); Azure Verified Module `avm-res-network-virtualnetwork` 0.23.0 (AzAPI), no sibling module calls. |
| Version or revision | Standalone VNet tested at commit `b7f4148` ([11 December evidence](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)). End-to-end traffic evidence TBD. |
| Baseline | One VNet with optional subnets: security group required, default outbound access off, telemetry off. Standalone VNet, subnet and drift verified on 11 December 2026. Application traffic remains unverified. |

### Module interface

`name`, `parent_id`, `location`, `address_space` and `tags` are required. No
network, DNS or connectivity default is approved by this pattern. The module does not configure custom DNS servers;
the network owner must explicitly assess the resulting DNS behaviour and
provide any required DNS configuration through an agreed separate mechanism.

| Input | Type and source validation | Operator responsibility |
| --- | --- | --- |
| `name` | `string`; validated syntax and 2–64 characters | Supply an approved name unique within its scope; verify current Azure restrictions. |
| `parent_id` | `string`; resource group ID | Select an existing resource group; the module does not create it. |
| `subnets` | `map(object)`; optional; security group required except on reserved subnets | Supply prefixes inside the address space, security groups and any outbound path. |
| `diagnostic_settings`, `lock`, `enable_telemetry` | Optional; telemetry defaults to `false` | Supply the log destination; decide on a delete lock. |
| `encryption_enforcement`, `ddos_protection_plan_id` | Optional; both off | Decide from requirements and cost; check VM size support for encryption. |
| `location` | `string`; non-blank, no surrounding whitespace | Select an approved region consistent with the resource group and design. |
| `address_space` | `list(string)`; non-empty, canonical non-overlapping IPv4 CIDRs; IPv6 unsupported | Reserve approved ranges, confirm capacity and avoid overlap with all connected and planned networks. Do not commit environment-specific addresses. |
| `tags` | `map(string)`; require non-blank `cost_centre`, `owner`, `environment`, `data_classification`; permit additional approved keys | Provide approved, non-sensitive values; review effective tags and cost allocation. Presence validation alone cannot prove value quality. |

The module exposes outputs `id`, `name`, `parent_id`, `location`,
`address_space` and `subnet_ids` for use by separately managed resources and composition.
Outputs expose network metadata; protect state and downstream access. Exact
validation and provider compatibility need Terraform-owner review for the
intended use. DNS configuration, peering or other
connectivity additions change the component boundary and require architecture
and security review; do not silently extend the baseline.

### Deployment entrypoint

| Field | Mechanism and gap |
| --- | --- |
| Terraform root | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md) calls the module, not a cross-domain composition. |
| Prerequisites | Root documents Terraform 1.9+, AzAPI 2.x, AzureRM 4.11 or later 4.x and its provider lock; operator supplies approved inputs, existing resource group, identity and protected backend. Root defaults to local state; do not deploy using that default. Never commit credentials, state, plans or real addresses. |
| Verification | Module and root provide mock tests and documented local commands. The [11 December Azure test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md) (commit `b7f4148`) verified plan, OPA/Checkov checks, apply, as-built `VNET-STD-002`/`003`/`005` and drift fix. Verify the target backend and complete application paths separately. |

Use the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
for cross-domain composition. It creates networks and peerings, using the
security group IDs you supply. Before introducing state, agree on ownership,
locking, recovery and migration. Stop if two states would manage one network.

The [hub and spoke test](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
covered the existing topology. Read the [inspection pattern](firewall-standard.md)
before proposing routes between spokes. The current peering controls block that design.

## Requirement inheritance

The [standard](../../standards/virtual-network.md) defines the exceptions.
The [runbook](../../runbooks/virtual-network.md) gives the operating steps.
Inherited requirements still need evidence from the owners listed here.

| ID | Disposition | Evidence needed or limit |
| --- | --- | --- |
| VNET-STD-001 | Inherited | The network owner compares the proposed ranges with the entire connected and planned address inventory. Input validation sees this request only. |
| VNET-STD-002 | Inherited | Confirm the NSG reference on each eligible subnet. Check the four named exclusions in the standard. Inspect effective rules separately. |
| VNET-STD-003 | Inherited | Check each planned and deployed subnet for disabled default outbound access. Reconcile any service-specific exception with the rule and the policy check. |
| VNET-STD-004 | Inherited | The example makes flow logs optional. Supply the required destination, compare its region and retention, then find a fresh flow record. A missing input leaves this obligation open. |
| VNET-STD-007 | Inherited | The module does not create the flow log or the storage account. The example root takes the account ID you supply. Nothing checks that the account is Standard, in the network region, or that flow logs resume after a key change. Check these yourself ([runbook](../../runbooks/virtual-network.md#turn-on-flow-logs)). |
| VNET-STD-008 | Inherited | The retention period is your input and has no default. The example root passes it to the flow log. No test reads the retention rule back from the storage account. Check it yourself ([runbook](../../runbooks/virtual-network.md#turn-on-flow-logs)). |
| VNET-STD-005 | Inherited | Check the four nonblank tag values on the planned and actual network. The tag catalogue check is separate. |
| VNET-STD-006 | Inherited | For spoke traffic leaving Azure, route through the approved firewall or appliance using user-defined routes, or record the approved alternative. Match the effective next hop and the observed path. |
| VNET-REQ-001 | Inherited | Match each hub and spoke to the approved workload, trust and environment boundaries. |
| VNET-REQ-002 | Inherited | Record source, destination, route, port, protocol, direction, purpose, owner and permit or deny decision. Keep the approval with the matrix. |
| VNET-REQ-003 | Inherited | Test canonical IPv4 prefixes with a valid plan and rejected malformed or noncanonical examples. |
| VNET-REQ-004 | Inherited | Obtain the network owner's reservation reference before allocating the range. |
| VNET-REQ-006 | Inherited | Compare actual values with the approved tag catalogue. Presence alone cannot prove attribution. |
| VNET-REQ-007 | Inherited | Have each client owner demonstrate the negotiated transport against the approved baseline. |
| VNET-REQ-008 | Inherited | Check endpoint approval and binding for every supported service. Retain any approved exception with its scope and expiry. |
| VNET-REQ-009 | Inherited | For every subnet that needs egress, identify who supplies the outbound method and test the allowed destination. |
| VNET-REQ-010 | Inherited | Monitor paths and their dependencies using the monitoring procedure in the runbook. |
| VNET-REQ-011 | Inherited | Use fresh sessions to test allowed and denied flows. Identify the enforcing control. A timeout alone is inconclusive. |
| VNET-REQ-012 | Inherited | The module rejects duplicate and overlapping network address ranges. The network owner checks subnet containment, sibling overlap and the connected estate. |
| VNET-REQ-014 | Inherited | The cost owner reconciles resource tags with billed usage and assigns any unmatched spend. |
| VNET-REQ-015 | Inherited | Resolve each service name from each intended client location and compare the result with the approved endpoint. |
| VNET-REQ-016 | Inherited | The target service owner verifies the public setting and denial from an external test client, or documents an approved exception. |
| VNET-REQ-017 | Inherited | The network owner sequences changes across filters, routes, gateways, endpoints, DNS and peering. Retain the dependency plan and rollback criteria. |
| VNET-REQ-018 | Inherited | Compare the approved design with the live paths and each owning configuration. Record emergency changes separately. |
| VNET-REQ-019 | Inherited | Rehearse dependency restoration against agreed objectives and preserve the measured outcome. |

## Guardrail lifecycle mapping

The [VNet policy notes](../../../infra/policy-as-code/VNet.md) describe
partial GR-001 (subnet NSG and disabled default outbound access) and GR-003
(tag) controls and remaining gaps. File existence does not establish
test success, Azure assignment or complete guardrail coverage.

| Guardrail and scope | Checkov | OPA and unit tests | Azure Policy definition and assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md): boundaries and approved flows | [Checkov check](../../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py): security group associated, default outbound off. | [OPA policy](../../../infra/policy-as-code/opa/vnet/GR_001.rego) and [tests](../../../infra/policy-as-code/opa/vnet/GR_001_test.rego). | [Definition](../../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json); assignment, scope and effect unverified. | Partial: does not check rules, routes, flows or reachability. Network and policy owners verify those manually. |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encrypted paths and data | VNet-specific coverage not present; TLS is outside this resource. | VNet-specific coverage and tests not present. | Applicable definition and assignment for dependent services not established. | Security, workload and policy owners must assess dependent endpoints and transports, validate encryption and TLS, and document service-specific controls. Do not imply this VNet enforces TLS. |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): four mandatory tags | [Checkov check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [OPA policy](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [Definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment, scope and effect unverified. | Partial: checks presence and non-empty values, not approved values or attribution; the module, Checkov and OPA reject whitespace-only values. The Azure Policy definition allows them. Governance and policy owners must test and verify actual tags and costs. |

Before deployment, run applicable shift-left checks on a complete,
appropriately resolved configuration or plan and test the policy rules with
positive and negative fixtures. Verify Azure Policy scope and actual effect,
then monitor compliance and drift. Automated checks cannot alone establish
flow approval, encrypted application transport or meaningful cost allocation.
Record exceptions with reason, compensating controls, accountable approver and
review or expiry date in accordance with each guardrail.

## Tests and validation

The module, root, GR-001 and GR-003 controls have local test files, and the
[11 December Azure test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
(commit `b7f4148`) ran OPA and Checkov against a real plan before apply. The
evidence below remains required for full integration and policy assignment. Mock
tests do not establish end-to-end Azure behaviour.

| Area | Required positive and negative evidence | Owner |
| --- | --- | --- |
| Module contract | Validate one VNet and outputs with approved inputs; reject blank names, invalid or overlapping input prefixes and missing or blank mandatory tags. Verify subnets carry a security group and disable default outbound access, and that no other connectivity is created. | Terraform engineer |
| Entrypoint and backend | Verify root lockfile, provider and input handling, approved backend initialisation and state safeguards. If a backend is added, test failed backend access without fallback. Record exact commands and revision. | Terraform engineer |
| GR-001 integration | With separately managed controls, verify approved and denied ingress, egress and inter-segment paths, DNS and return routes from representative clients; test unintended direct paths. | Network and workload owners |
| GR-002 integration | Verify encryption and approved TLS or other transport on actual workload paths, and record any approved exception. | Security and workload owners |
| GR-003 | Test missing and invalid tags in component and controls; check effective Azure tags, approved values and cost attribution. | Governance and policy owners |
| Control lifecycle | Test applicable Checkov checks, OPA policies and unit tests, plus Azure Policy definitions, assignments and effects using compliant and non-compliant cases. | Policy owner |

Only after local and control tests, obtain approval for a suitable Azure
environment to verify actual resource configuration, external dependencies,
monitoring, reachability and expected denials. Record evidence without
sensitive environment details; the [11 December run](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
checked a network, subnet and security group. Application traffic remains untested.

## Limitations and operations

The network owner maintains address allocation, VNet changes, capacity,
dependency inventory and incident response. Workload owners maintain approved
flows and transport protection; governance and policy owners maintain tags,
exceptions and compliance monitoring. Agree change and recovery procedures,
including the impact of address-space changes on connected networks. Inspect
effective routes and security rules and review drift and flow approvals after
changes.

Costs depend on the complete design, including connected services, traffic,
inspection and operations; obtain current pricing for selected services and
agree shared-cost allocation. A VNet tag alone does not ensure every charge
is attributable.

### Well-Architected considerations

| Pillar | Decision and remaining work |
| --- | --- |
| Reliability | Plan address capacity and dependency recovery; VNet creation alone supplies no workload recovery design. |
| Security | Enforce and test approved paths externally; verify transport protection and identity separately. |
| Cost Optimization | Apply tags and reconcile shared connectivity costs; validate the budget. |
| Operational Excellence | Assign ownership, state protection, change review, monitoring and incident procedures. |
| Performance Efficiency | Size address space and validate throughput and latency of the complete connectivity path. |

## Related artefacts and sources

- [Landing-zone reference](../../reference-architectures/networking/hub-spoke-landing-zone.md),
  [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md),
  [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).
- Microsoft Learn: [Virtual Network overview](https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview),
  [NSG overview](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview),
  [routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview),
  [peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview).
- Microsoft Learn: [Encryption](https://learn.microsoft.com/azure/security/fundamentals/encryption-overview),
  [TLS](https://learn.microsoft.com/en-us/azure/security/fundamentals/encryption-overview#tls-encryption),
  [resource tags](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources),
  [Well-Architected pillars](https://learn.microsoft.com/azure/well-architected/pillars).
- Microsoft Learn: [default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access).
- Operating and example documents: [runbook](../../runbooks/virtual-network.md),
  [sample workload design](../../workload-designs/virtual-network-sample.md),
  [resource standard](../../standards/virtual-network.md).

Sources were opened and checked 2026-12-08. Recheck current product documentation, provider behaviour and applicable
policy aliases before implementation; these links are not evidence of an Azure
deployment or control test.
