# ACR-scoped guardrail checks

These controls are **partial**, independent ACR controls, not implementations
of the entire guardrails. They target managed `azurerm_container_registry`
resources in Terraform/plan JSON and `Microsoft.ContainerRegistry/registries`
in Azure Policy. They do not scan other services. No policy is assigned here.
Checkov and OPA do not match registries declared with `azapi` or other tools.

| Guardrail | Checkov ID | OPA denial | Azure definition | Checked aspect only |
| --- | --- | --- | --- | --- |
| GR-001 | `CKV_AAC_ACR_001` | `GR-001` | `GR-001-acr-public-access.json` | Public network access disabled. |
| GR-002 | `CKV_AAC_ACR_002` | `GR-002` | `GR-002-acr-admin.json` | Local admin account disabled, supporting identity-based access. |
| GR-003 | `CKV_AAC_ACR_003` | `GR-003` | `GR-003-acr-tags.json` | Four required tag keys and values; whitespace-only values are checked only by Terraform, Checkov and OPA. |

GR-001 does not verify private endpoint existence, connection approval,
private DNS, routing, firewall rules, ingress, egress, access paths or
reachability. Microsoft’s built-in private endpoint policy checks approved
connections, not end-to-end DNS/routing. The module deliberately disables
trusted-services bypass; ACR import to or from a network-restricted registry
requires trusted services on the restricted source and/or target and will
fail until an authorised change or alternative is assessed. See
[Microsoft import guidance](https://learn.microsoft.com/azure/container-registry/container-registry-import-images).

GR-002's admin check does **not** check TLS, minimum TLS version, ciphers,
encryption at rest, CMK, managed identity, role assignments, tokens or all
authentication methods. HTTPS support is not evidence that a TLS 1.2 minimum
is configured or enforceable here; the TLS version setting/alias has not been
verified. Verify service encryption, client paths, compliance and, if CMK is
required, key ownership, rotation, recovery and availability before creating
the registry. See [ACR encryption](https://learn.microsoft.com/azure/container-registry/container-registry-customer-managed-keys)
and [authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication).

GR-003 checks neither approved values nor sensitive contents. The module,
Checkov and OPA reject values consisting only of Unicode whitespace, but
accept non-blank values with surrounding whitespace. This is not a meaningful
value or content-quality check: for example, a zero-width space alone is not
Unicode whitespace. The Azure definition checks missing and empty values
only; it does not explicitly reject whitespace-only values. Its actual
evaluation, including whitespace behaviour, has not been verified in Azure.
Terraform checks use exact, case-sensitive keys; Azure tag key matching is
case-insensitive and preserves key casing. Operators must enforce the approved
spelling and value catalogue, address the Azure whitespace gap separately,
and check all other taggable resources.

## Inputs and operation

Checkov external Python checks require the `acr` directory and its
`__init__.py`. They fail on missing, unresolved or unknown values, even where
a provider might default to a safe value. Checkov also conservatively rejects
tag strings containing `${` as potentially unresolved; OPA treats known
strings literally. Scanning the module's source alone
fails GR-003 because `var.tags` is unresolved. Use the plan scan below or
inspect input validation separately. The supplied ACR plan JSON fixture is
synthetic.

### Mandatory plan scan

For an ACR plan scan, use `acr/scan_plan.py` **before either engine**. Do not
invoke either engine directly on a plan as a compliance check: empty input
can return a successful exit without checking any resource. The scanner
invokes a trusted `terraform show -json` on the saved plan and refuses a
failed show, invalid JSON, duplicate keys, missing or incomplete plan metadata,
or an inventory mismatch. It also rejects an `azapi_resource` or
`azapi_update_resource` registry, and an `azapi` resource of unknown type,
because neither engine checks them. It checks managed ACRs in nested planned modules
against the corresponding resource changes, including known, consistent
policy values. Only after validation does it run both engines on the same
private temporary snapshot. It requires all three Checkov checks to pass
for every expected ACR, no skipped or failed checks, and no OPA denials.
It exits non-zero if a tool is unavailable, reports an error, or gives an
unexpected result. Checkov uses `--skip-download`.

In particular, direct evaluation of `data.acr.guardrails.deny` can produce
an empty denial set for a missing or empty registry inventory, malformed
resource list, or a plan containing only data sources. It does not validate
inventory completeness. An empty denial set is not proof that any registry
was checked. The scanner rejects these cases when a managed registry is
expected; supplying the independent inventory remains the operator's
responsibility.

The operator must independently supply the **complete set of exact managed
ACR instance addresses expected in this plan**, using a separate `--expected`
for each. An empty inventory, duplicates, unknown or additional ACRs, and
missing addresses are rejected. This is not an inventory discovery mechanism.
The supported address subset uses ASCII Terraform identifiers, including
indexed module and resource instances; unsupported names fail closed. Only
Terraform show JSON format 1.2 with explicit `complete: true` and
`errored: false` is supported. Targeted, deferred, errored, ACR deletion-only,
and plans with unknown or inconsistent ACR policy fields are rejected.
No-op plans are allowed. A different Terraform version or plan shape may
require an explicitly tested scanner update; do not bypass the checks.

From the repository root, with Terraform, Checkov and OPA installed:

```sh
python3 infra/policy-as-code/acr/scan_plan.py /protected/path/acr.tfplan \
  --expected 'module.registry.azurerm_container_registry.this'
```

Replace the example address with the independently verified inventory.
For multiple registries, repeat `--expected`. Use `--terraform`, `--checkov`
and `--opa` to select trusted executables outside `PATH` when needed. Run from
an appropriately initialised Terraform working directory so `terraform show`
can load the locked provider schemas. Protect the binary plan and temporary
directory: plan content can be sensitive. The scanner validates the
policy-relevant structure of Terraform's output, not every provider field or
the authenticity of an arbitrary Terraform executable. It cannot verify plan
provenance, state/backend identity, target subscription or Azure deployment.
In particular, the Terragrunt backend hook does not check the backend embedded
in a saved plan; see the [root's saved-plan limitation](../terraform/examples/container-registry/README.md).
Operators must independently verify provenance and the backend before use.

For local unit and source-fixture checks, separately run:

```sh
python3 -m unittest discover -s infra/policy-as-code/acr/tests -v
python -m unittest discover -s infra/policy-as-code/checkov/tests -v
checkov -d infra/policy-as-code/checkov/tests/fixtures/pass --framework terraform --external-checks-dir infra/policy-as-code/checkov/acr --check CKV_AAC_ACR_001,CKV_AAC_ACR_002,CKV_AAC_ACR_003 --skip-download
opa test infra/policy-as-code/opa/acr -v
```

The Checkov `fail` fixture intentionally returns a non-zero status. Run with
the same source-fixture command and substitute its path. The `whitespace`
fixture also intentionally fails GR-003. These controls are not integrated
into a workflow.

## Azure Policy status and evidence

The definition JSON uses the standard `properties` envelope, `Indexed` mode
and configurable Audit/Deny/Disabled effect (default Audit). These files are
definitions only: an authorised owner must independently review, deploy,
scope and assign them, manage exceptions, and test actual behaviour before
relying on them. There has been no Azure deployment or evaluation.

Microsoft's built-ins verify the
[`publicNetworkAccess` alias and Disabled comparison](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Container%20Registry/ACR_PublicNetworkAccess_AuditDeny.json)
and the [`adminUserEnabled` alias](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Container%20Registry/ACR_AdminAccountDisabled_AuditDeny.json).
Our admin definition uses `notEquals false` to also address absent values;
Microsoft's built-in uses `equals true`. Missing-property behaviour of this
custom expression is **unverified in Azure**. The
[policy rule documentation](https://learn.microsoft.com/azure/governance/policy/concepts/definition-structure-policy-rule)
documents tag field syntax, `exists`, `equals` and `notEquals`, but evaluation
of these specific tag expressions, empty strings, casing, and API versions
has not been verified in Azure. The custom definitions have not been
validated against an Azure Policy service/schema. Consult the
[ACR policy reference](https://learn.microsoft.com/azure/container-registry/policy-reference)
and current aliases and run non-production tests before assignment.

## Decisions needed for further enforcement

The owner needs to decide how to establish and evidence the required private
connection, DNS and reachability (GR-001); which service capabilities, client
paths and identity controls to verify for encryption and TLS (GR-002); and
who owns the approved tag-value catalogue and its enforcement (GR-003).
GR-003 also needs authorised Azure testing of tag expression and whitespace
behaviour before choosing a runtime control. Those decisions and verification
are not supplied by these partial checks.
