# VNet-scoped guardrail coverage

These are partial controls for virtual networks and their subnets, not full
implementations of the guardrails. No Azure Policy assignment is created.

The [VNet module](../terraform/modules/networking/virtual-network/README.md)
uses the Azure Verified Module
`Azure/avm-res-network-virtualnetwork/azurerm` 0.23.0, which creates
`azapi_resource` virtual networks and subnets. On 2026-12-08, OPA and Checkov
were run against offline plans of the module: both passed a compliant plan and
flagged a subnet with default outbound access enabled. Nothing was deployed.

| Guardrail | Coverage and gap |
| --- | --- |
| GR-001 | `CKV_AAC_VNET_001`, OPA `GR-001` denials and `azure-policy/vnet/GR-001-vnet-subnets.json` check that each subnet has an NSG, except the reserved subnets listed below, and that `defaultOutboundAccess` is `false` on every subnet. They do not check NSG rules, routes, peering, DNS, approved flows, default deny or reachability. |
| GR-002 | No VNet check is supplied. This module does not configure encryption or TLS. AzureRM 4.81.0 exposes a VNet `encryption` block; Microsoft documents [VNet encryption](https://learn.microsoft.com/azure/virtual-network/virtual-network-encryption-overview), but it has workload/SKU restrictions and permits unencrypted traffic with the currently supported GA enforcement. Its policy alias has not been verified. This is not a general encrypted-transport or TLS check. Owners must assess compatibility and verify actual paths and endpoints. |
| GR-003 | `CKV_AAC_VNET_003`, OPA `GR-003` denials, and `azure-policy/vnet/GR-003-vnet-tags.json` check four required tag values are present and non-empty. They do not prove approved, meaningful, non-sensitive values or cost attribution. Checkov, OPA and the Terraform module reject whitespace-only values; the Azure definition does not. |

Terraform and OPA use exact case-sensitive tag keys; Azure tag key operations
are [case-insensitive](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources).
Review effective tags, exact spelling, all other taggable resources and
cost allocation separately. Checkov conservatively rejects strings containing
`${` as unresolved; OPA treats known strings literally. Unknown or absent
tags fail these checks. Checkov cannot resolve `var.tags` from module source
alone; scan a resolved plan. OPA expects Terraform **show plan JSON** and
walks nested `planned_values` modules. Ensure the plan is valid and complete
and independently check the expected VNet count; empty or malformed input can
produce no denials. Protect plan files and JSON as sensitive.

## What each control matches

| Control | GR-001 subnets | GR-003 VNet tags |
| --- | --- | --- |
| Checkov | `azapi_resource` and `azapi_update_resource` of type `Microsoft.Network/virtualNetworks/subnets@...`, and subnets inline in their VNet bodies | `azurerm_virtual_network`, and `azapi_resource` and `azapi_update_resource` of type `Microsoft.Network/virtualNetworks@...` |
| OPA | The same, read from `resource_changes` | The same, read from `planned_values`, and updates from `resource_changes` |
| Azure Policy | `Microsoft.Network/virtualNetworks` inline subnets and `virtualNetworks/subnets` | `Microsoft.Network/virtualNetworks` |

Not matched by the Terraform-side GR-001 controls: `azurerm_subnet`, inline
`subnet` blocks on `azurerm_virtual_network`, `azapi_resource_action`, and
other templates or tools. A clean result for those is not evidence of
compliance. The same applies to GR-003 for `azapi_resource_action`.

Differences between the controls:

- OPA counts an NSG ID that is unknown until apply as associated, using
  `after_unknown`. A wholly unknown `networkSecurityGroup` object fails,
  because it could resolve to nothing. Checkov cannot see `after_unknown`, so
  in a plan an NSG with no visible ID is neither passed nor failed (`UNKNOWN`).
  This includes a literal empty object. Run OPA on the plan; a Checkov run
  alone does not decide it.
- A resource whose type is a variable or unknown fails Checkov and OPA, because
  it could be a virtual network or subnet.
- In a plan, Checkov reports `UNKNOWN` for a VNet with no visible inline subnet
  list, because it cannot tell an unknown list from no list. It can pass a list
  in which one entry is unknown. OPA fails both unknown cases.
- OPA checks an update to a subnet only for what it sets or cannot know. A
  subnet listed inline in a VNet update must be complete, because the entry can
  add a subnet. Checkov fails a subnet update that does not state the checked
  values, and a VNet update that does not state the required tags. An update
  that names its target only by `resource_id` gets no reserved subnet
  exemption.
- A Checkov source scan only shows that an NSG expression is present, not that
  it resolves to a value. In a source scan it fails a `body` it cannot resolve.
  Scan a plan.
- Reserved subnet names match exactly in Checkov and OPA. Azure Policy string
  conditions are not case-sensitive.
- The controls check association only, not that the NSG exists or has rules.

### Reserved subnets exempt from the NSG requirement

| Subnet | Source |
| --- | --- |
| `GatewaySubnet` | Microsoft Learn: NSGs are [not supported](https://learn.microsoft.com/azure/vpn-gateway/vpn-gateway-about-vpn-gateway-settings). |
| `RouteServerSubnet` | Microsoft Learn: association is [not supported](https://learn.microsoft.com/azure/route-server/route-server-faq). |
| `AzureFirewallSubnet` | Microsoft Learn: subnet NSGs are [not required and are disabled](https://learn.microsoft.com/azure/firewall/firewall-faq). |
| `AzureFirewallManagementSubnet` | No Microsoft Learn statement found. It is in the default exclusions of Microsoft's [Azure Landing Zones policy](https://github.com/Azure/Azure-Landing-Zones-Library/blob/main/platform/alz/policy_definitions/Deny-Subnet-Without-Nsg.alz_policy_definition.json). |

The exemption covers the NSG requirement only. Whether Azure accepts
`defaultOutboundAccess = false` on each reserved or service-managed subnet is
unverified; Microsoft states that
[private subnets are not applicable](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)
to delegated or managed subnets that host PaaS services.

## Hub-spoke platform plan

The [reference landing zone](../terraform/environments/reference-landing-zone/README.md)
plans the VNet module once for the hub and once for each spoke, plus two
`azurerm_virtual_network_peering` resources for each spoke.

- **VNets and subnets.** The existing GR-001 and GR-003 controls above already
  match the resource types the VNet module creates. No new check was needed
  for them. GR-001 does not read the peerings.
- **Peerings.** No guardrail covers a peering property. No GR file exists for
  it, and none was created for this change. The controls below trace to
  requirements in the hub-spoke platform standard, in the same way as the
  `KV_STD_*` controls for Key Vault. They are OPA only, with no Checkov check
  or Azure Policy definition.

| Control | Requirement | Denies a planned peering when | Exception |
| --- | --- | --- | --- |
| `HUB_STD_002.rego` | HUB-STD-002 | `allow_virtual_network_access` is not `true` | None |
| `HUB_STD_007.rego` | HUB-STD-007 | `allow_forwarded_traffic` is not `false` | The standard allows a recorded path. No route is built, so that plan is denied |
| `HUB_STD_008.rego` | HUB-STD-008 | `allow_gateway_transit` or `use_remote_gateways` is not `false` | The standard allows a recorded design. No route is built, so that plan is denied |

The root sets these from `peering_allow_forwarded_traffic`,
`peering_allow_gateway_transit` and `peering_use_remote_gateways`. Setting any
of them to `true` therefore fails these controls. Treat that failure as the
prompt to record the path or design, then decide how to accept it. A value the
plan cannot show is denied. A peering that the plan only deletes is not judged.

Not checked: that each peering has a partner in the other direction
(HUB-STD-002), `peeringState`, address overlap, spoke-to-spoke paths, route
tables, DNS and NSG rules (HUB-STD-001 and 003 to 006). Only
`azurerm_virtual_network_peering` is matched. A peering declared another way,
such as `azapi_resource`, is not. These controls pass a plan that has no
peering, so confirm the expected peerings are in the plan. Run:

```sh
opa test infra/policy-as-code/opa/vnet -v
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/vnet --fail-defined 'data.vnet.guardrails.deny[_]'
```

A clean `opa eval` prints nothing and exits 0. A denial prints the message
that starts with the requirement ID and exits nonzero. The `opa test` unit
tests use hand-written plan fragments. No real plan was scanned in this change.

## Test fixtures

`plan-avm-pass.json` and `plan-avm-fail.json` are trimmed from a real
`terraform show -json` plan (Terraform 1.17.3) that called the Azure Verified
Module 0.23.0 directly with placeholder IDs and made no Azure deployment. They
were not produced through this repository's module. The `azapi-pass` and
`azapi-fail` source fixtures and the OPA unit test inputs are hand-written.

## Local checks

From the repository root, with Checkov and OPA installed:

```sh
python -m unittest discover -s infra/policy-as-code/checkov/vnet/tests -v
checkov -d infra/policy-as-code/checkov/vnet/tests/fixtures/pass --framework terraform --external-checks-dir infra/policy-as-code/checkov/vnet/checks --check CKV_AAC_VNET_003 --skip-download
checkov -f infra/policy-as-code/checkov/vnet/tests/fixtures/plan-pass.json --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/vnet/checks --check CKV_AAC_VNET_003 --skip-download
checkov -f infra/policy-as-code/checkov/vnet/tests/fixtures/plan-avm-pass.json --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/vnet/checks --check CKV_AAC_VNET_001,CKV_AAC_VNET_003 --skip-download
opa test infra/policy-as-code/opa/vnet -v
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/vnet --fail-defined 'data.vnet.guardrails.deny[_]'
```

The `fail` Checkov fixture is expected to return a nonzero result when
substituted for `pass`. Scan an actual resolved plan with Checkov's
`terraform_plan` framework and the same external check. Fixtures use only
RFC 5737 documentation prefixes and are not deployable inputs.

## Azure Policy evidence and limitations

The GR-001 definition uses `All` mode so that child subnets are evaluated. Its
aliases are those used by Microsoft's built-in
[Subnets should be private](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Network/PrivateSubnetOnly_Audit.json)
policy and the Azure Landing Zones NSG policy linked above. Consider those
before assigning this custom definition.

Both definitions have a configurable Audit/Deny/Disabled effect, default
Audit. The GR-003 definition uses `Indexed` mode. Neither is deployed, assigned, schema-validated or
tested in Azure. The owner must review scope, effects, exceptions and
non-production evaluation before relying on them; default Audit does not
prevent creation. The following paragraph is about the GR-003 definition.

The [ARM VNet reference](https://learn.microsoft.com/azure/templates/microsoft.network/virtualnetworks)
documents the resource type. The [Azure Policy rule documentation](https://learn.microsoft.com/azure/governance/policy/concepts/definition-structure-policy-rule)
documents `tags['<tagName>']`, `exists` and `equals`; Microsoft's
[built-in tag policy](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Tags/RequireTag_Deny.json)
uses tag fields for existence. These are generic fields, not VNet property
aliases; no VNet-specific alias is asserted here. The combined custom rule,
empty strings, case behaviour and applicable API versions remain unverified
in Azure. Verify current aliases and product behaviour for any future
VNet encryption control rather than inferring an alias from a REST property.
