# VNet-scoped guardrail coverage

These are partial controls for managed `azurerm_virtual_network` resources,
not full implementations of the guardrails or other resources. No Azure
Policy assignment is created.

| Guardrail | Coverage and gap |
| --- | --- |
| GR-001 | No VNet-only check can establish approved flows, isolation or default deny. Owners must independently design and test subnets, NSGs, routes, peering, DNS and connectivity. |
| GR-002 | No VNet check is supplied. This module does not configure encryption or TLS. AzureRM 4.81.0 exposes a VNet `encryption` block; Microsoft documents [VNet encryption](https://learn.microsoft.com/azure/virtual-network/virtual-network-encryption-overview), but it has workload/SKU restrictions and permits unencrypted traffic with the currently supported GA enforcement. Its policy alias has not been verified. This is not a general encrypted-transport or TLS check. Owners must assess compatibility and verify actual paths and endpoints. |
| GR-003 | `CKV_AAC_VNET_003`, OPA `GR-003` denials, and `azure-policy/vnet/GR-003-vnet-tags.json` check four required tag values are present and non-empty. They do not prove approved, meaningful, non-sensitive values or cost attribution. They treat whitespace-only values as non-empty; the Terraform module rejects them. |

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

## Local checks

From the repository root, with Checkov and OPA installed:

```sh
python -m unittest discover -s infra/policy-as-code/checkov/vnet/tests -v
checkov -d infra/policy-as-code/checkov/vnet/tests/fixtures/pass --framework terraform --external-checks-dir infra/policy-as-code/checkov/vnet/checks --check CKV_AAC_VNET_003 --skip-download
checkov -f infra/policy-as-code/checkov/vnet/tests/fixtures/plan-pass.json --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/vnet/checks --check CKV_AAC_VNET_003 --skip-download
opa test infra/policy-as-code/opa/vnet -v
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/vnet --fail-defined 'data.vnet.guardrails.deny[_]'
```

The `fail` Checkov fixture is expected to return a nonzero result when
substituted for `pass`. Scan an actual resolved plan with Checkov's
`terraform_plan` framework and the same external check. Fixtures use only
RFC 5737 documentation prefixes and are not deployable inputs.

## Azure Policy evidence and limitations

The definition uses `Indexed` mode and configurable Audit/Deny/Disabled
effect, default Audit. It is not deployed, assigned, schema-validated or
tested in Azure. The owner must review scope, effects, exceptions and
non-production evaluation before relying on it; default Audit does not
prevent creation.

The [ARM VNet reference](https://learn.microsoft.com/azure/templates/microsoft.network/virtualnetworks)
documents the resource type. The [Azure Policy rule documentation](https://learn.microsoft.com/azure/governance/policy/concepts/definition-structure-policy-rule)
documents `tags['<tagName>']`, `exists` and `equals`; Microsoft's
[built-in tag policy](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Tags/RequireTag_Deny.json)
uses tag fields for existence. These are generic fields, not VNet property
aliases; no VNet-specific alias is asserted here. The combined custom rule,
empty strings, case behaviour and applicable API versions remain unverified
in Azure. Verify current aliases and product behaviour for any future
VNet encryption control rather than inferring an alias from a REST property.
