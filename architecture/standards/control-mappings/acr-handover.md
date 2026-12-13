# Container Registry policy handover for issue #228

Keep the existing local administrator protection active. It checks identity and gives no encryption or TLS evidence.
Keep public access disabled under GR-001. Separate anonymous pulls from the administrator account.
No policy, assignment, enforcement or exception has changed.

## Before starting

1. Confirm the owner has reviewed the [mapping](pilot.yaml) and accepted the revision linked from issue #225.
   Confirm the integrated register from #222 and obtain approval for protected policy, identity and infrastructure paths.
   Leave #228 blocked until its prerequisites are met.
2. Compare current [requirements](../container-registry.yaml), [guardrail coverage](../all-resources/coverage.yaml)
   and the [scanner contract](../../../infra/policy-as-code/ACR.md) with the [mapping report](guide.md#run-the-offline-checks).
   Recheck aliases ACR-REQ-002, 008, 009 and 020 against the current standard.
3. Ask the owner to choose the identity guardrail identifier, history transition and built-in or custom definitions.
   Make assignment, deny and remediation separate later decisions. Keep the pilot in audit mode.
4. Recount `infra/terraform/modules/*/*/` on integrated main. There were 31 module directories at `0d64bd1`.
   For each approved global guardrail, cover every module or record a reasoned gap.
   Agree edits with #108 and #109. Preserve #140 delivery order.

## Preserve the current protection

| Requirement | Current boundary | Decision for the implementer |
| --- | --- | --- |
| ACR-STD-002 and ACR-REQ-012 | The registry example has no endpoint. The separate private endpoint module tests a request and zone group. | Leave approval, DNS and client tests to #109. Never infer them from GR-001. |
| ACR-STD-003 | `CKV_AAC_ACR_001`, Open Policy Agent (OPA) GR-001 and Azure definition GR-001 check public exposure. | Require explicit `public_network_access_enabled = false`. Keep selected addresses as a separate approved exception case. |
| ACR-STD-004 | `CKV_AAC_ACR_002`, OPA GR-002 and Azure definition GR-002 inspect only `admin_enabled` or `adminUserEnabled`. | Preserve the exact false test. Record the old ID, replacement, effective revision and covered aspect in the transition. Reject SC-8 credit. |
| ACR-STD-005 | Terraform sets `anonymous_pull_enabled = false`. The mock and historical drift test do not provide a policy check. | Add a separate identity check and distinct expected IDs for all engines. Never infer it from the administrator setting. |
| ACR-STD-006 | The example has no diagnostic wiring. The temporary test could not establish delivery. | Assess the target, destination and categories separately. Leave event proof to #156. |

Keep the historical GR-002 label on earlier findings. Add parallel assertions for the replacement before retiring any old association.
Run both identifiers against the same safe and unsafe fixtures. Reconcile the standard, scanner, Checkov, OPA tests, Azure definition, guardrail text and coverage together.
Retain the old path if outcomes differ. Keep ACR-REQ-003 and ACR-REQ-013 open for actual encryption and transport evidence.

## Compare Microsoft's definitions

This comparison uses the [Azure Policy source revision](https://github.com/Azure/azure-policy/tree/f00a11fea9d0ed9db48f9eed7d1fa04ff7a9810e/built-in-policies)
and the registry policy reference in the [source catalogue](pilot.yaml).
Find the first five files under `policyDefinitions/Container Registry/` and the last under `policyDefinitions/Monitoring/`.
All six use `Indexed` mode for `Microsoft.ContainerRegistry/registries`. Recheck aliases, API versions and omitted values before relying on the comparison.

| File and version | Default and condition | Proposed disposition |
| --- | --- | --- |
| `ACR_PublicNetworkAccess_AuditDeny.json` 1.0.0 | Audit if `publicNetworkAccess` differs from `Disabled`. | Closest match. Prefer reuse after verifying scope and missing-value behaviour. |
| `ACR_NetworkRulesExist_AuditDeny.json` 2.0.0 | Audit when public access is enabled or absent and the network default is Allow or missing. | Reject as a substitute. It can permit selected public access. |
| `ACR_AdminAccountDisabled_AuditDeny.json` 1.0.1 | Audit when `adminUserEnabled` equals true. | Preserve the repository's `notEquals false` predicate. The expressions differ for potentially absent values. Test Azure semantics later. |
| `ACR_AnonymousPullDisabled_AuditDeny.json` 1.0.0 | Audit when `anonymousPullEnabled` equals true. | Require explicit false offline. Compare an audit-only custom predicate if the built-in leaves omissions unresolved. |
| `ACR_PrivateEndpointEnabled_Audit.json` 1.0.1 | Audit when fewer than one private endpoint connection has status Approved. | Candidate for connection status only. Verify the intended endpoint, DNS and path independently. |
| `DS_LA_containerregistry-registries_DINE.json` 1.1.0 | Defaults to DeployIfNotExists and the audit category group. Filters locations and checks both category group counts and workspace. | Exclude deployment. Compare explicit AuditIfNotExists with `allLogs`, target workspace and individual category settings. Check mode and actual rows separately. |

Compare these snapshots under `policySetDefinitions/Regulatory Compliance/` at the same revision.

- `NIST_SP_800-53_R5.json` 14.21.0 associates the network rules and approved connection checks with SC-7.
- `NIST_SP_800-53_R5.1.1.json` 1.9.0 associates the disabled public access check with SC.7.
- `NIST_CSF_v2.0.json` 1.7.0 contains none of these six exact definition IDs.

Initiative membership changes. The Learn catalogue also lists Microsoft cloud security benchmark 57.60.0 and its separate v2 initiative 1.8.0.
These are initiative versions. Confirm definition references, parameters, exemptions, ownership and evaluation scope for each adoption.

## Prove equivalent coverage offline

Use [the scanner](../../../infra/policy-as-code/acr/scan_plan.py) before interpreting either engine.
Supply independent expected addresses for managed `azurerm_container_registry` instances, including nested modules.
Keep the scanner's complete-plan, provider and duplicate-key checks. Use a single validated snapshot for both engines.

Extend `FIELDS`, both plan views, unknown checks, boolean type checks and `CHECKS` for anonymous pull.
Preserve `CKV_AAC_ACR_003` for tags. Require exactly one Checkov result for each expected address and ID.
OPA currently returns denials. Require evidence of each expected evaluation before treating an empty denial list as success.

| Synthetic case | Expected offline response | Azure question for later |
| --- | --- | --- |
| All three flags explicitly false, valid tags, full inventory | All expected IDs per target. No denial. | Does the intended definition apply to each resource? |
| Set one flag true at a time | Fail exactly the matching identity or network check. Preserve the other results. | Which definition flags each unsafe setting? |
| Missing, null, string, unknown, deferred or conflicting values | Reject incomplete input before credit. Test the direct engines separately and record differences. | Does the API omit, normalise or default the field? |
| Wrong provider, empty inventory, missing nested target or extra address | Fail the scan. An unmatched engine result cannot pass. | Is resource type or mode excluding a target? |
| Partial, duplicated, skipped or undefined result, tool error | Reject any incomplete set. Retain per-engine diagnostics. | Is the result missing, stale or outside scope? |
| Approved, scoped, current exception | Report separately with owner, reason, compensation and expiry. The current scanner rejects skips. | What exact exemption and evaluation scope would apply? |
| Expired, absent or mismatched exception | Fail the unsafe fixture at a fixed evaluation date. | Does evaluation resume after expiry? |

Run `python3 -m pytest -q infra/policy-as-code/acr/tests infra/policy-as-code/checkov/tests/test_acr.py`,
`opa test infra/policy-as-code/opa`, the new comparison tests, both mapping and guardrail validators and `python3 scripts/check.py`.
Capture expected and observed IDs per engine, address, input and revision. Record Azure as unevaluated.

## Reserve live tests for separate authorisation

| Issue | Required observation | Stop and restore |
| --- | --- | --- |
| #108 | In an isolated approved kit compare safe and one-flag unsafe resources under Audit. Capture evaluation time, scope, definition version and results for every target. Expect an unsafe finding, with no policy denial under Audit. | Stop on unexpected scope or missing state. Remove test assignments and definitions, restore safe values and confirm cleanup. |
| #109 | Verify the approved connection and private records for registry and data names against the same endpoint. Resolve from intended clients. Pull a known digest with the permitted identity. Expect denial from an excluded network. On a reachable path, separately verify anonymous and local-admin denial. | Distinguish network refusal from failed authentication. Keep the public path disabled. Remove temporary clients, grants, links and test resources. |
| #156 | Verify settings first. Generate a permitted private login and repository action. Query `ContainerRegistryLoginEvents` and `ContainerRegistryRepositoryEvents` by resource, operation and time. Check the relevant category and table mode. | Record missing rows as inconclusive until the event, route and query are verified. Remove temporary settings and access. Keep the existing evidence of the blocked attempt. |

Use the approved cost and teardown limits for each kit. Record cleanup even after failure.
For a later service pilot, compare Key Vault's AzAPI vault shape, public flag and standalone role and purge rules.
Then compare Blob's AzureRM account checks, separate Shared Key and anonymous access, and the two TLS predicates.
The Blob Azure definition uses a less-than comparison. Checkov and OPA use an explicit allow-list.
Keep both services outside the #228 implementation.
