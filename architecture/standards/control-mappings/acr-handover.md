# Container Registry policy handover for issue #228

Use [the five checks](../../../infra/policy-as-code/ACR.md) on every planned Azure Container Registry (ACR) instance.
They cover public access, two identity settings and tags. The administrator flag has two IDs during migration.
The [pilot mapping](pilot.yaml) retains all 59 decisions from #225. A passing rule cannot establish full NIST compliance.

## Preserve the transition

The change starts with the #228 revision recorded on [the issue](https://github.com/marmigrace/az-aac/issues/228).
The original 31 module directories grew to 60 at integrated base `5970160` after #233.
The pilot adds no global guardrail. It changes only the registry GR-002 coverage entry.
The [standard](../container-registry.yaml) uses `checked_by` for global guardrails and `proven_by` for requirement-specific checks.

| Current ID | Earlier ID | What the operator can conclude |
| --- | --- | --- |
| ACR-STD-002 | ACR-REQ-002 | The registry example has no endpoint. ACR-REQ-012 still needs private DNS evidence. |
| ACR-STD-003 | ACR-REQ-008 | GR-001 requires public access disabled. Selected public addresses require separate exception handling. |
| ACR-STD-004 | ACR-REQ-009 | Require both the new identity result and the legacy GR-002 result for the same administrator flag. Preserve older findings under their original ID. |
| ACR-STD-005 | ACR-REQ-020 | Require its own anonymous-pull result. A disabled administrator account cannot establish this. |
| ACR-STD-006 | No replacement | Check diagnostic settings and actual event delivery separately. The example has no diagnostic wiring. |

[Coverage](../all-resources/coverage.yaml) retains the GR-002 files for traceability with zero registry encryption coverage.
Leave ACR-REQ-003 and ACR-REQ-013 open. Never count administrator evidence towards SC-8.
Keep both administrator IDs active until consumers migrate and the owner reviews separate retirement evidence.
Stop if the results diverge. For rollback, restore the previous scanner, fixtures and rules together.
Retain the legacy check and report anonymous-pull coverage as missing on the earlier revision.

## Compare Microsoft's definitions

This comparison uses the [Azure Policy source revision](https://github.com/Azure/azure-policy/tree/f00a11fea9d0ed9db48f9eed7d1fa04ff7a9810e/built-in-policies)
and the registry policy reference in the [source catalogue](pilot.yaml).
Find the first five files under `policyDefinitions/Container Registry/` and the last under `policyDefinitions/Monitoring/`.
All six use `Indexed` mode for `Microsoft.ContainerRegistry/registries`. Recheck aliases, API versions and omitted values before relying on the comparison.

| File and version | Default and condition | Pilot decision |
| --- | --- | --- |
| `ACR_PublicNetworkAccess_AuditDeny.json` 1.0.0 | Audit if `publicNetworkAccess` differs from `Disabled`. | Reuse this condition. Prefer the built-in for a future assignment after scope and omission tests. Keep GR-001 as the repository comparison. |
| `ACR_NetworkRulesExist_AuditDeny.json` 2.0.0 | Audit when public access is enabled or absent and the network default is Allow or missing. | Reject as a substitute. It can permit selected public access. |
| `ACR_AdminAccountDisabled_AuditDeny.json` 1.0.1 | Audit when `adminUserEnabled` equals true. | Preserve the repository's `notEquals false` predicate. The expressions differ for potentially absent values. Test Azure semantics later. |
| `ACR_AnonymousPullDisabled_AuditDeny.json` 1.0.0 | Audit when `anonymousPullEnabled` equals true. | Use the custom audit-only `notEquals false` condition to express the explicit-false rule. Verify omissions in Azure. |
| `ACR_PrivateEndpointEnabled_Audit.json` 1.0.1 | Audit when fewer than one private endpoint connection has status Approved. | Candidate for connection status only. Verify the intended endpoint, DNS and path independently. |
| `DS_LA_containerregistry-registries_DINE.json` 1.1.0 | Defaults to DeployIfNotExists and the audit category group. Filters locations and checks both category group counts and workspace. | Exclude deployment. Compare explicit AuditIfNotExists with `allLogs`, target workspace and individual category settings. Check mode and actual rows separately. |

Compare these snapshots under `policySetDefinitions/Regulatory Compliance/` at the same revision.

- `NIST_SP_800-53_R5.json` 14.21.0 associates the network rules and approved connection checks with SC-7.
- `NIST_SP_800-53_R5.1.1.json` 1.9.0 associates the disabled public access check with SC.7.
- `NIST_CSF_v2.0.json` 1.7.0 contains none of these six exact definition IDs.

Initiative membership changes. The Learn catalogue also lists Microsoft cloud security benchmark 57.60.0 and its separate v2 initiative 1.8.0.
These are initiative versions. Confirm definition references, parameters, exemptions, ownership and evaluation scope for each adoption.

The [ACR policy reference](https://learn.microsoft.com/azure/container-registry/policy-reference) lists the built-ins.
The three flag aliases use the prefix `Microsoft.ContainerRegistry/registries/`.
The versioned definitions above establish their spelling. Only live tests can establish API coverage and defaulting.
The proposed identity rules use literal Audit. The public and legacy rules retain their Audit default.
Do not assign both the built-in and its mirror as independent evidence.

## Reproduce the offline comparison

Run these from the repository root with the repository dependencies, Checkov and Open Policy Agent (OPA).

```sh
python3 -m pytest -q infra/policy-as-code/acr/tests infra/policy-as-code/checkov/tests/test_acr.py
python3 -m pytest -q scripts/tests/test_check_overlay.py -k acr
opa test infra/policy-as-code/opa
python3 scripts/check_guardrail_coverage.py
python3 scripts/check_control_mappings.py
python3 scripts/check.py
```

The [comparison](../../../infra/policy-as-code/acr/tests/test_policy_comparison.py) runs both engines on the same synthetic snapshot.
Its 11 targets give 55 expected results per engine. The mandatory scanner rejects incomplete inputs before either engine runs.
Only the comparison deliberately bypasses that precondition to expose the limits below.

| Input | Checkov and OPA on the raw fixture | Scanner or separate disposition |
| --- | --- | --- |
| Safe registry | All five IDs pass. | Accept only exact inventory and complete reports. |
| Public access enabled or absent | GR-001 fails. | Reject. Missing input stops before evaluation. |
| Administrator enabled or absent | GR-002 and ACR-STD-004 fail together. | Reject. Keep both results and count one failed setting. |
| Anonymous pulls enabled or absent | Only ACR-STD-005 fails. | Reject. |
| Wrong provider or a false value contradicted by an unknown marker | Both engines can pass all five IDs. | Reject in preflight. Neither raw result detects these two fixture defects. |
| Empty or partial inventory, duplicate or missing evaluations, skip or error | No trustworthy complete result. | Reject. Never use an empty denial list as proof. |
| Current or expired synthetic exception for anonymous pulls | Both raw checks still flag the unsafe setting. Neither consumes approval records. | A separate [overlay test](../../../scripts/tests/test_check_overlay.py) checks requirement membership and expiry at 2026-12-12. A current record remains visible. An expired record fails. |

The operator supplies the complete expected inventory separately from the plan.
Record the owner, reason, scope, compensation, approval evidence and expiry.
The operator verifies that the approval covers the exact registry. The overlay cannot match free-text scope to a resource address.
Review a current exception separately from a failed scan.
A scope mismatch or expiry leaves the requirement in force. No rule here creates an exemption or permits a skip.

## Live acceptance remains open

Each live kit needs separate authorisation. Stay within its $20 limit.
Record the revision, tested target, time window, expected and observed result, cost and cleanup evidence without credentials or raw plans.
Stop on unexpected scope or cost. Restore safe values and remove temporary resources even after failure.

| Owner and boundary | Acceptance case | Failure and rollback |
| --- | --- | --- |
| Policy owner, [#108](https://github.com/marmigrace/az-aac/issues/108) | In an isolated group evaluate the existing GR-001, legacy GR-002 and GR-003 definitions under Audit. First verify the safe registry. Then vary public access, admin or a missing tag individually. Record the matching finding, definition version, scope and evaluation delay for each target. | Audit should report an unsafe resource without denying its creation. Missing state is inconclusive. Restore safe settings, remove test assignments and definitions, then delete the group. |
| Additional policy cases outside #108 | Obtain approval before testing new definitions. Compare each identity built-in and proposal independently on omitted, false and true values per API version. Include selected public addresses, an applicable exemption and expiry. | Record requests rejected by the service separately from policy findings. Preserve differences, remove temporary exemptions and assignments, then restore and clean up. |
| Network owner, [#109](https://github.com/marmigrace/az-aac/issues/109) | Verify the approved connection and compare each registry and data DNS record with its corresponding private endpoint address from the same run. | Reject a missing or mismatched record. Capture the mismatch and remove temporary links, records and endpoint. Keep public access disabled. |
| Additional client cases outside #109 | From a permitted private client resolve registry and data names. Pull a known digest with an authorised identity. From the same reachable path verify anonymous and local-admin denial separately. Verify network refusal from an excluded client with otherwise valid access. | Distinguish network refusal from authentication denial. Stop on unexpected access. Remove test grants, credentials and clients. |
| Logging owner, [#156](https://github.com/marmigrace/az-aac/issues/156) | Read back the resource, categories, destination and table mode. Generate a permitted login and repository operation. Query the intended workspace for matching resource, time, operation and outcome. For resource-specific tables use `ContainerRegistryLoginEvents` and `ContainerRegistryRepositoryEvents`. | A configured destination or refused login cannot prove arrival. Preserve the earlier blocked result. Investigate missing rows before credit. Remove temporary settings and grants. Preserve the shared workspace. |

For a later Key Vault pilot, compare the AzAPI vault body, public access, role assignments and purge settings independently.
For Blob Storage, separate AzureRM public access, Shared Key and anonymous access.
Test the Azure minimum TLS comparison against the offline allow-list, including missing and unrecognised values.
Both services remain outside this implementation.
