---
type: pattern
status: planned
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Virtual Network golden component

## Document information

| Field | Value |
| --- | --- |
| Status | Planned; module and single-service root exist, no end-to-end verification. Networking work is partial and not yet verified end to end |
| Version | 0.1 |
| Domain | [Networking](../../capabilities/azure-domain-register.yaml) |
| Owner | Network platform owner; Terraform and policy owners to confirm |
| Last reviewed | 2026-12-08 |

## Purpose and selection

Propose one reusable Azure Virtual Network (VNet) for a hub or workload spoke.
The [landing-zone reference](../../reference-architectures/networking/hub-spoke-landing-zone.md)
owns the topology and end-to-end flows; this component provides only a VNet
resource and its address space. [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
is proposed. See Microsoft's [VNet overview](https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview).

| Requirement | Proposed decision | Trade-off and verification |
| --- | --- | --- |
| [GR-001](../../guardrails/GR-001-network-isolation.md): defined boundaries and approved flows | Use a separate VNet where the network owner has selected a hub or spoke boundary. | A VNet alone neither approves flows nor enforces all segmentation; independently design and test subnet, NSG, routing and connectivity controls. |
| [GR-002](../../guardrails/GR-002-encryption-and-tls.md): protect data in transit | Workload and connectivity owners provide approved encrypted transport on applicable paths. | This component does not configure TLS or prove encryption of workload traffic. |
| [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): cost metadata | Require the four exact tag keys with operator-approved values on the VNet. | Validate actual tags and cost allocation; this does not tag external resources. |

A separate VNet is not automatically needed for every workload. A different
segmentation design may fit after security, operational and cost review.

## Assumptions, dependencies and boundaries

| Dependency | Owner and required decision |
| --- | --- |
| Azure scope and resource group | Platform owner supplies an existing resource group, approved region, runtime subscription selection and least-privilege deployment identity. Verify permissions, region, quotas and naming. |
| Address management | Network owner reserves non-overlapping address space against connected VNets and hybrid networks, including growth. Local syntax validation cannot establish organisation-wide uniqueness. |
| Subnets and rules | Network owner separately provides subnet definitions, NSGs, associations and route tables as required by the approved flow matrix. Prevent two Terraform configurations from managing the same subnets. |
| Peering and connectivity | Network owner separately approves and configures peering, gateway or other connectivity, egress and inspection. Explicitly review forwarded traffic, gateway transit, route propagation and both directions; do not infer authorisation from connectivity. |
| DNS and private services | Network and service owners separately design DNS, private endpoints, service public-access settings and client resolution where required. No private endpoint or DNS integration is created here. |
| Governance and operations | Governance owner supplies approved tag values and policy scope; security and workload owners approve flows, encryption, exceptions and monitoring. Terraform operator supplies protected state and change controls. |

The module source defines **one VNet only**. It does not create subnets,
NSGs, associations, routes, peering, gateways, firewalls, public ingress,
egress, private endpoints, DNS zones, role assignments or policy assignments.
Its inputs do not grant traffic permissions. An empty VNet is not proof of
isolation once subnets or workloads are added: Azure networking has system
routes and NSG default rules, and connectivity depends on the full
configuration. Review these explicitly against approved flows; do not assume
an absent NSG or route means deny. See [network security groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
and [routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview).
The VNet must not be used for workloads until the required external controls
and their verification are in place.

### Default outbound access

For API versions released after 31 March 2026, new virtual networks default to
private subnets, which need an explicit outbound method. See
[default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access).
The network owner must design and test explicit outbound connectivity for any
subnet that needs it. This component creates no subnet or outbound method.
The Terraform owner must check the provider's
`default_outbound_access_enabled` setting wherever subnets are managed.
Provider behaviour, including its default and the API version it uses, is
**unverified**.

## Golden component and parameters

| Field | Proposed contract |
| --- | --- |
| Implementation status | Module and root exist; pattern remains planned, not verified end-to-end or declared deployable. |
| Terraform component | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md); one resource, no sibling module calls. |
| Version or revision | Working tree; tested revision and retained evidence unverified. |
| Baseline | Source defines one VNet, no inline subnets or connectivity, with required operator-supplied address space and tags. Deployed configuration unverified. |

### Module interface

All inputs below are required; no network, DNS or connectivity default is
approved by this pattern. The module does not configure custom DNS servers;
the network owner must explicitly assess the resulting DNS behaviour and
provide any required DNS configuration through an agreed separate mechanism.

| Input | Type and source validation | Operator responsibility |
| --- | --- | --- |
| `name` | `string`; validated syntax and 2–64 characters | Supply an approved name unique within its scope; verify current Azure restrictions. |
| `resource_group_name` | `string`; non-blank, no surrounding whitespace | Select an existing resource group; the module does not create it. |
| `location` | `string`; non-blank, no surrounding whitespace | Select an approved region consistent with the resource group and design. |
| `address_space` | `list(string)`; non-empty, canonical non-overlapping IPv4 CIDRs; IPv6 unsupported | Reserve approved ranges, confirm capacity and avoid overlap with all connected and planned networks. Do not commit environment-specific addresses. |
| `tags` | `map(string)`; require non-blank `cost_centre`, `owner`, `environment`, `data_classification`; permit additional approved keys | Provide approved, non-sensitive values; review effective tags and cost allocation. Presence validation alone cannot prove value quality. |

The module exposes outputs `id`, `name`, `resource_group_name`, `location` and
`address_space` for separately managed network resources and composition.
Outputs expose network metadata; protect state and downstream access. Exact
validation and provider compatibility need Terraform-owner review for the
intended use. A subnet, DNS configuration, peering or other connectivity addition
changes the component boundary and requires architecture and security review;
do not silently extend the baseline.

### Deployment entrypoint

| Field | Mechanism and gap |
| --- | --- |
| Terraform root | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md) calls the module, not a cross-domain composition. |
| Terragrunt unit | Not implemented; coordinate any future root/backend pattern with the repository owner. |
| Prerequisites | Root documents Terraform 1.7+, AzureRM 4.x and its provider lock; operator supplies approved inputs, existing resource group, identity and protected backend. Root defaults to local state; do not deploy using that default. Never commit credentials, state, plans or real addresses. |
| Verification | Module and root provide mock tests and documented local commands; results and tested revision are unverified here. Backend initialisation, Azure and end-to-end behaviour are unverified. |

Any future Terragrunt unit must orchestrate a real Terraform root rather than
assuming a module is a runnable root. Backend and provider authentication, state locking,
access, recovery, cache handling and any existing-state migration need
explicit operator procedures; avoid a silent local-state fallback or two
states managing the same VNet. Cross-domain composition remains only in
[`infra/terraform/environments/reference-landing-zone/`](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently scaffolding. Coordinate these future files through the repository
owner; this pattern creates no infrastructure.

## Guardrail lifecycle mapping

The [VNet policy notes](../../../infra/policy-as-code/VNet.md) describe
partial tag controls and remaining gaps. File existence does not establish
test success, Azure assignment or complete guardrail coverage.

| Guardrail and scope | Checkov | OPA and unit tests | Azure Policy definition and assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../guardrails/GR-001-network-isolation.md): boundaries and approved flows | VNet-specific check and tests not present. | VNet-specific policy and `*_test.rego` not present. | Applicable definition, assignment, scope and effect not established. | Network and policy owners must determine enforceable checks and manually verify external subnet, route, NSG, peering and flow controls. A VNet check cannot prove end-to-end isolation. |
| [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encrypted paths and data | VNet-specific coverage not present; TLS is outside this resource. | VNet-specific coverage and tests not present. | Applicable definition and assignment for dependent services not established. | Security, workload and policy owners must assess dependent endpoints and transports, validate encryption and TLS, and document service-specific controls. Do not imply this VNet enforces TLS. |
| [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): four mandatory tags | [Checkov check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [OPA policy](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [Definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment, scope and effect unverified. | Partial: checks presence and non-empty values, not approved values or attribution; whitespace-only values pass these controls. Governance and policy owners must test and verify actual tags and costs. |

Before deployment, run applicable shift-left checks on a complete,
appropriately resolved configuration or plan and test the policy rules with
positive and negative fixtures. Verify Azure Policy scope and actual effect,
then monitor compliance and drift. Automated checks cannot alone establish
flow approval, encrypted application transport or meaningful cost allocation.
Record exceptions with reason, compensating controls, accountable approver and
review or expiry date in accordance with each guardrail.

## Tests and validation

The module, root and GR-003 controls have local test files; their results were
not verified for this update. The evidence below remains required. Mock tests
do not establish Azure behaviour.

| Area | Planned positive and negative evidence | Owner |
| --- | --- | --- |
| Module contract | Validate one VNet and outputs with approved inputs; reject blank names, invalid or overlapping input prefixes and missing or blank mandatory tags. Verify no subnet or connectivity resources are created. | Terraform engineer |
| Entrypoint and backend | Verify root lockfile, provider and input handling, approved backend initialisation and state safeguards. If a Terragrunt unit is proposed, test its source, cache and failed backend access without fallback. Record exact commands and revision. | Terraform engineer |
| GR-001 integration | With separately managed controls, verify approved and denied ingress, egress and inter-segment paths, DNS and return routes from representative clients; test unintended direct paths. | Network and workload owners |
| GR-002 integration | Verify encryption and approved TLS or other transport on actual workload paths, and record any approved exception. | Security and workload owners |
| GR-003 | Test missing and invalid tags in component and controls; check effective Azure tags, approved values and cost attribution. | Governance and policy owners |
| Control lifecycle | Test applicable Checkov checks, OPA policies and unit tests, plus Azure Policy definitions, assignments and effects using compliant and non-compliant cases. | Policy owner |

Only after local and control tests, obtain approval for a suitable Azure
environment to verify actual resource configuration, external dependencies,
monitoring, reachability and expected denials. Record evidence without
sensitive environment details; Azure deployment and connectivity evidence
for this pattern is not established here.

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
  [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md),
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
  [requirement register](../../requirements/vnet.yaml).

Sources were opened and checked 2026-12-08. Recheck current product documentation, provider behaviour and applicable
policy aliases before implementation; these links are not evidence of an Azure
deployment or control test.
