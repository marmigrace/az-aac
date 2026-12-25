# Azure Container Registry plan checks

Run [the scanner](acr/scan_plan.py) against the complete, independently expected
Azure Container Registry (ACR) inventory. It requires **five results per registry
from each engine**. Two results cover the same administrator flag during migration.
No Azure policy is assigned or evaluated here.

Checkov and Open Policy Agent (OPA) target managed `azurerm_container_registry` instances.
The Azure definitions target `Microsoft.ContainerRegistry/registries`.
The scanner rejects unsupported AzAPI registries. Neither engine verifies external deployments.

| Requirement | Checkov ID | OPA result | Azure definition | Checked aspect only |
| --- | --- | --- | --- | --- |
| ACR-STD-003 | `CKV_AAC_ACR_001` | `GR-001` | [Public access](azure-policy/acr/GR-001-acr-public-access.json) | Public access explicitly disabled, even when selected networks are configured. |
| ACR-STD-004 | `CKV_AAC_ACR_STD_004` | `ACR-STD-004` | [Administrator](azure-policy-requirements/acr/ACR-STD-004-admin.json) | Local administrator explicitly disabled. |
| ACR-STD-004, historical alias | `CKV_AAC_ACR_002` | `GR-002` | [Legacy administrator](azure-policy/acr/GR-002-acr-admin.json) | Same flag. Preserve prior findings. Count the objective once. |
| ACR-STD-005 | `CKV_AAC_ACR_STD_005` | `ACR-STD-005` | [Anonymous pull](azure-policy-requirements/acr/ACR-STD-005-anonymous-pull.json) | Anonymous pulls explicitly disabled, independent of the administrator flag. |
| ACR-STD-008 | `CKV_AAC_ACR_003` | `GR-003` | [Tags](azure-policy/acr/GR-003-acr-tags.json) | Four required tag keys and values. Only Terraform, Checkov and OPA check whitespace-only values. |

## What the checks leave open

GR-001 does not verify private endpoint existence, connection approval,
private DNS, routing, firewall rules, ingress, egress, access paths or
reachability. Microsoft's built-in private endpoint policy checks approved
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
only; it does not explicitly reject whitespace-only values. Azure
[evaluated it](../tests/azure/evidence-2026-12-25-policy.md) with missing tags.
Whitespace behaviour has not been verified in Azure.
Terraform checks use exact, case-sensitive keys; Azure tag key matching is
case-insensitive and preserves key casing. Operators must enforce the approved
spelling and value catalogue, address the Azure whitespace gap separately,
and check all other taggable resources.

## Inputs and operation

Checkov external Python checks require the `acr` directory and its
`__init__.py`. They require explicit false booleans.
Only the scanner checks that both views agree and rejects a conflicting
`after_unknown` flag even if a raw engine sees a safe value. Checkov also conservatively rejects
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
private temporary snapshot. Both plan views must agree on tags and the three
boolean flags `public_network_access_enabled`, `admin_enabled` and `anonymous_pull_enabled`.
The scanner refuses unknown values, including flags marked in `after_unknown`.

Checkov runs first with `--skip-download`. A failed process stops the scan.
The scanner checks the Terraform plan report, parsing diagnostics, counts
and exact address and ID pairs. OPA must return one
`data.acr.guardrails.decision` with no denials. Every rule supplies its own
address, ID and boolean result from its evaluation. Each expected address
and ID pair must appear once and pass. Missing, duplicate, unexpected,
failed or skipped results stop the scan.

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
In particular, the backend guard does not check the backend embedded
in a saved plan; see the [root's saved-plan limitation](../terraform/examples/container-registry/README.md).
Operators must independently verify provenance and the backend before use.

For local unit and source-fixture checks, separately run:

```sh
python3 -m unittest discover -s infra/policy-as-code/acr/tests -v
python -m unittest discover -s infra/policy-as-code/checkov/tests -v
checkov -d infra/policy-as-code/checkov/tests/fixtures/pass --framework terraform --external-checks-dir infra/policy-as-code/checkov/acr --check CKV_AAC_ACR_001,CKV_AAC_ACR_002,CKV_AAC_ACR_003,CKV_AAC_ACR_STD_004,CKV_AAC_ACR_STD_005 --skip-download
opa test infra/policy-as-code/opa/acr -v
```

The Checkov `fail` fixture intentionally returns a non-zero status. Run with
the same source-fixture command and substitute its path. The `whitespace`
fixture also intentionally fails GR-003. The pull request workflow runs the
synthetic checks through `scripts/check.py`. They provide no decision for a
real deployment plan.

## Exceptions and live verification

Keep approved, scoped exceptions in a separate record with the requirement,
resource, reason, owner, approval evidence, compensation and expiry.
The scanner accepts no exception input. A skip or an unsafe flag fails the
scan even with a current exception. Escalate to the policy owner for a
separate disposition. Expired or mismatched exceptions confer no relief.
Never change a finding to a pass. The [Azure exemption process](https://learn.microsoft.com/azure/governance/policy/concepts/exemption-structure)
is separate and needs its own authorisation.

The three legacy definitions use `Indexed` mode and default to Audit.
The two new identity definitions use `Indexed` mode and allow only Audit.
The [policy handover](../../architecture/standards/control-mappings/acr-handover.md)
compares Microsoft predicates, explains the GR-002 transition and lists
the live tests. The comparison suite runs both engines independently so
a Checkov failure cannot hide OPA results. Its Azure assertions compare
JSON structure only. The service has yet to validate the definitions,
aliases, API versions and omitted values.

The [Azure kit](../tests/azure/run.sh) uses a separate scan with aggregate
counts and OPA denials. Its historical results cannot establish all five
evaluations per registry. The kit owner must address that gap separately.
Policy owners retain scope, exemption, rollout and rollback decisions.
No offline result establishes enforcement, client behaviour or NIST compliance.
