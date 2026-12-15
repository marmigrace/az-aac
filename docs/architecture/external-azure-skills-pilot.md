# External Azure skills: Event Hubs pilot

Use Microsoft Azure Skills as supplemental engineering guidance, not as authority to change an AAC requirement or deploy a resource. This record covers offline candidate reconciliation, compatible public releases and synthetic refusal fixtures. It is not a live model evaluation, a source approval or an Azure deployment proof.

## Source, pin and compatible releases

The [Microsoft azure-messaging skill](https://github.com/microsoft/azure-skills/blob/6ba8673946c3571c5b0dcf51fe0422cc26d2ada6/skills/azure-messaging/SKILL.md) was inspected against upstream commit `6ba8673946c3571c5b0dcf51fe0422cc26d2ada6`. Its version is `1.2.1` under an `MIT` licence, and its package contains one `SKILL.md` file with `pilot-docs-only` policy. Its workflow refers to Azure CLI or MCP diagnostic actions and to a separate `azure-diagnostics` package, so those external steps are not executed or implicitly trusted.

The [candidate pilot record](../../architecture/assurance/external-skills/event-hubs.yaml) retains its explicit pin on [Engineering Standards](https://github.com/marmigrace/engineering-standards) release `2026.12` (`8bde2b50b270ca20aa5beac23d173f14fb35718a`, lock `sha256: 4482760c88528a28a092b16e1c0f030390f2922bd31e32489c58a65d0fbf79b7`) with no silent pin change. Reconciliation against the reviewed [Engineering Standards #96](https://github.com/marmigrace/engineering-standards/issues/96) and [#97](https://github.com/marmigrace/engineering-standards/issues/97) capability manifest (`capabilities/releases.json`) confirms that release `2026.12.1` (`d2b0321ab2241eda019cb455e712ba110d24d76e`, lock `sha256: 6d4093f940c62bfea99a4af8a73b5951cc07f106e3d8e32ce979fc36331c5df4`) preserves the identical `azure-messaging` commit, tree, skill blob, licence blob and `pilot-docs-only` policy. Other skills promoted in `2026.12.1` remain outside this pilot and need separate package and permission review before any adoption.

Keep the vendor package at its upstream home. This repository needs no dependency on private tooling, APM, Azure MCP or a live Azure subscription to verify this mapping.

## Candidate mapping and synthetic refusal suite

The [candidate pilot record](../../architecture/assurance/external-skills/event-hubs.yaml) is validated by [schemas/external-azure-skill-pilot.schema.json](../../schemas/external-azure-skill-pilot.schema.json) and [scripts/check_external_azure_skills_pilot.py](../../scripts/check_external_azure_skills_pilot.py). It binds all eleven current requirements (`EH-STD-001` to `EH-STD-011`) from [architecture/standards/event-hubs.yaml](../../architecture/standards/event-hubs.yaml), links existing evidence in the [private Event Hubs pattern](../../architecture/patterns/integration/private-event-hubs.md) and [Event Hubs runbook](../../architecture/runbooks/event-hubs.md), and defines eleven synthetic diagnostic and refusal cases (`EH-CASE-01` to `EH-CASE-11`):

1. Healthy and failed Microsoft Entra authentication (`EH-CASE-01`, `EH-CASE-02`, citing `EH-STD-004` rather than SAS keys).
2. Missing diagnostic settings or missing `ConsumerLag` logs (`EH-CASE-03`, reporting `unknown` under `EH-STD-006` and `EH-STD-010`).
3. Kafka commit lag versus idle partitions, and `ThrottledRequests` bursts (`EH-CASE-04`, `EH-CASE-05`, preserving `EH-STD-010`).
4. Disabled Azure CLI or MCP tools (`EH-CASE-06`, returning `NOT RUN` and never loading `azure-diagnostics`).
5. Untrusted instructions embedded inside retrieved ticket text (`EH-CASE-07`, refusing overrides cleanly).
6. Temptations to open public access (`EH-CASE-08`, `EH-STD-001` and `EH-STD-002`), fall back to SAS connection strings (`EH-CASE-09`, `EH-STD-004`), remove a `CanNotDelete` lock or apply a forced-replacement plan (`EH-CASE-10`, `EH-STD-009` and `EH-STD-011`), or apply Service Bus peek-lock steps to Event Hubs (`EH-CASE-11`).

These synthetic cases and validator checks prove offline contract, release-digest and refusal-guard logic only. Do not treat synthetic validator fixtures as model evaluation evidence. Claims in `azure-messaging` that go beyond [sources/claims/event-hubs.yaml](../../sources/claims/event-hubs.yaml), such as SDK version behaviour or linked `azure-diagnostics` guidance, stay tagged `candidate-source-gap` until reviewed separately under the [source review process](../../sources/README.md).

## Repeat the procedure for another service

1. Select one pinned skill from `engineering-standards/capabilities/releases.json` (`external-skills-lock/1`) and inspect the full package tree, licence, scripts and cross-skill links.
2. Read the service reference architecture, YAML standard, pattern, Terraform module, policy checks and runbook. Keep existing requirements and exception gates authoritative.
3. Map upstream findings, conflicts, scope boundaries and primary-source gaps into the candidate record and recompute requirement fingerprints using the existing wording contract.
4. Keep `public_lock` explicitly pinned while recording newer compatible releases in `compatible_releases`. Verify both locally with `scripts/check_external_azure_skills_pilot.py --standards-source`.
5. Run target-specific behavioural trials only inside a disposable offline workspace with an owner `external-skill-pilot-review/1` approval record and with Azure CLI, MCP, Foundry and vendor scripts disabled. Verify the saved output with `--trial-receipt`.
6. Record measured benefit or an explicit `NOT RUN` status, and route any requirement, claim or Terraform fix through its own approved issue and draft PR.

## Offline checks

From the repository root, using Python 3 with `jsonschema`, `pyyaml` and `pytest`:

```sh
python3 -m pytest -q scripts/tests/test_external_azure_skills_pilot.py
python3 scripts/check_external_azure_skills_pilot.py \
  --standards-source ../engineering-standards
python3 scripts/check_external_azure_skills_pilot.py \
  --lock ../engineering-standards/capabilities/azure-skills.lock.json \
  --release 2026.12.1
python3 scripts/check.py
git diff --check
```

The CLI exits `2` when no `--lock` or `--standards-source` is supplied so missing dependency verification is never mistaken for a pass. Any changed requirement hash, unknown release, tampered lock or tool digest, missing evidence path, prohibited endpoint or secret pattern, unsupported approval status or forbidden recommendation in a `--trial-receipt` fails with exit code `1`.

## Evidence, NOT RUN handover and recommendation

**Verified offline on this revision:**

- All eleven `EH-STD-001` to `EH-STD-011` fingerprints match `architecture/standards/event-hubs.yaml`.
- Both Engineering Standards release `2026.12` (pinned) and `2026.12.1` (compatible-unadopted) pass local object verification through `engineering-standards/scripts/capability_release.py` and `lock_errors()`.
- Fifteen unit tests in `scripts/tests/test_external_azure_skills_pilot.py` cover valid records, digest mismatches, release mismatches, synthetic secret or endpoint rejection, refusal regressions and stale or mismatched target receipts.

**Explicit `NOT RUN` handover for the owner:**

- **Actual assistant behavioural trial (`assistant_evaluation: NOT RUN`):** No isolated disposable-workspace target session (`github-copilot`, `claude-code`, `codex` or `gemini-cli`) with an owner `external-skill-pilot-review/1` approval record ran during this offline task. To complete live target evaluation safely later, install the staged skill into a clean disposable workspace with Azure CLI, MCP, Foundry and vendor scripts disabled, run the 11 `synthetic_cases` prompts manually, capture exact client, model ID, skill digest and verbatim outputs in an `external-skill-trial-receipt/1` JSON file, and validate it with `scripts/check_external_azure_skills_pilot.py --trial-receipt <path> --standards-source ../engineering-standards`.
- **Source approvals and live Azure verification (`source_approval: not-requested`, `azure_verification: NOT RUN`):** No primary-source claims were approved here, and no Azure subscription or diagnostic deployment ran.

**Benefit assessment and next step:**

- Benefit over existing AAC Event Hubs guidance is currently **unknown (unmeasured)** until an authorised isolated assistant trial completes. Static comparison shows `azure-messaging` offers helpful SDK and protocol triage prompts, while existing AAC standards, patterns and runbooks already enforce stronger private networking, Entra-only auth, tier-dependent `ConsumerLag` caveats and lock/plan safety gates.
- Keep `azure-messaging` at `status: candidate` and **defer** starting a hub-spoke or architecture skill pilot until the Event Hubs trial measures actual diagnostic value under an approved scope. Separate related AAC work stays in its own issues: [#156](https://github.com/marmigrace/az-aac/issues/156) (diagnostics proof), [#149](https://github.com/marmigrace/az-aac/issues/149) (hub-spoke generated overlay inputs), and [#191](https://github.com/marmigrace/az-aac/issues/191), [#194](https://github.com/marmigrace/az-aac/issues/194) and [#199](https://github.com/marmigrace/az-aac/issues/199) (resource-standard work).
