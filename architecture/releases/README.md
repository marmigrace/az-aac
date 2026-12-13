# Releases

Read the [test matrix](azure-foundation/test-matrix.md) before relying on any Azure Foundation result.

The 0.1.0 hub-spoke slice uses synthetic values. Nobody has run the
[live test plan](azure-foundation-live-test-plan.md) with those values.
Do not deploy the fixture. Replacing a peering can interrupt traffic.

## Maturity levels

Read each requirement's maturity alongside its current result. The lowest
level among mandatory requirements describes the weakest part of the design.
A passing component cannot certify the deployment.

| Maturity | What the record establishes |
| --- | --- |
| Guidance | The requirement has no linked implementation or test. |
| Implemented | A module, design check or policy covers at least part of the requirement. Review the stated limits. |
| Test present | A linked test exists, including named module runs and tests for shared guardrails. |
| Passed offline | A matching run passed an identified test or check for the listed targets. |
| Observed in Azure | A matching run and separate observation record cover the targets by readback. |
| Verified end to end | A matching run and separate observation record cover a traffic or recovery test for that requirement. |

The old generator counted 14 requirements as offline validated from file
presence and three as Azure tested from earlier kit runs. It called two
buildable and six guidance. Of the 25 assigned requirements, the review found
11 with tests, eight implemented and six guidance. None has a current passing
run. The [manifest](azure-foundation/manifest.json) retains the historical
references. The model lists 24 exclusions separately. The synthetic
organisation rule also sits outside these counts. No historical result changed.

A missing result means there is no matching run. Unknown means the evidence
cannot establish a current result. Stale means a relevant input changed.
Failed and skipped describe what the run reported. An exception records a
decision and expiry. It grants no pass. The manifest keeps the original run
result alongside the assessment, including when an exception applies.
The [pattern catalogue](../patterns/README.md) has its own maturity rules.

## How the Azure Foundation slice is composed

```mermaid
flowchart LR
  accTitle: Azure Foundation hub-spoke slice composition
  accDescr: The architecture model and an overlay give the effective design. The reference landing zone root builds it from the VNet module, which wraps an Azure Verified Module. The report lists tests and historical kit observations separately.
  M["Model: hub-spoke-foundation"] --> E["Effective design"]
  O["Overlay"] --> E
  E --> R["Root: reference-landing-zone"]
  R --> V["Module: networking/virtual-network"]
  V --> A["AVM avm-res-network-virtualnetwork"]
  E --> X["Release manifest and test matrix"]
  K["Historical kit records"] --> X
  T["Reviewed run records, if supplied"] --> X
```

| Part | Owner | Source |
| --- | --- | --- |
| Model and release definition | Solution architect | `architecture/models/`, `architecture/releases/` |
| Overlay values, decisions, exceptions | Adopting organisation | `overlay/<name>/` |
| Root and module | Terraform engineer | `infra/terraform/environments/reference-landing-zone`, `infra/terraform/modules/networking/virtual-network` |
| Policy assignment and exemptions | Adopting organisation | Definitions in `infra/policy-as-code/azure-policy/vnet/`. This repository assigns nothing. |
| Live tests | Repository owner, with authorisation | `infra/tests/azure/` |

## Trace a peering from design to observation

Follow one repository choice, `HUB-STD-002`, across the hub and two spokes.

| Record | What to check |
| --- | --- |
| [Standard](../standards/hub-spoke-platform.yaml) and [pattern](../patterns/networking/hub-spoke-platform.md) | Create both directions. Check `Connected` on both ends and allow access on both sides for approved flows. |
| [Model](../models/hub-spoke-foundation.yaml) and [effective design](../../overlay/synthetic/generated/effective-design.json) | The two relationships `hub-spoke-a` and `hub-spoke-b` each represent a pair. |
| [Logical diagram](../diagrams/hub-spoke-platform-logical.mmd) and [reference architecture](../reference-architectures/networking/hub-spoke-platform.md) | Compare four directional arrows with two labelled pairs. A reviewer must confirm endpoints, directions and trust boundaries. |
| [Terraform](../../infra/terraform/environments/reference-landing-zone/main.tf) and [mock test](../../infra/terraform/environments/reference-landing-zone/tests/hub_spoke.tftest.hcl) | Check `hub_to_spoke` and `spoke_to_hub`. The named test counts both sets and checks the access flags. |
| [Policy](../../infra/policy-as-code/opa/vnet/HUB_STD_002.rego) | The rule checks access on existing peerings. It cannot establish that every reverse peering exists or that traffic flows. |
| [Runbook](../runbooks/hub-spoke-platform.md) and [kit record](../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md) | The runbook calls for both sides. Step 5 reports both sides. The as-built row covers the hub side. Step 6 skipped the lock check. The kit sent no traffic. |

The kit used three subnets. The overlay has none, so its subnet controls
have no targets. The kit names commit `3e43832`, which lacks the kit files.
The record shows creation and deletion. It does not establish a recovery rebuild.
The virtual network kit built a different Terraform root. Neither record
identifies a run of this release with its inputs.

The generator compares identifiers, target lists, files and hashes. A
reviewer still needs to read the assertions and assess coverage, intent and
applicability. The `source.documents` keys use the exact claim index paths.
A linked facts file leaves quotations unchecked here. An unmatched document
has no unique mapping. Neither state establishes source availability,
quotation accuracy, meaning, applicability or human approval.

## Supply a run record

By default the generator reads no run index. An independent reviewer must
check the producer, the original output and the sanitised record. Supply
`--runs <index.json> --runs-sha256 <reviewed-digest>` together. The digest
must come from the review. Rehashing an untrusted file cannot authenticate it.

Use one JSON entry per requirement ID. Each entry contains `evidence` and
`sha256` for the run record. Use repository-relative paths for evidence and
lowercase SHA-256 digests of exact bytes. Keep credentials, account details,
raw plans and private values out. The [tests](../../scripts/tests/test_release_manifest.py)
build disposable examples. They supply no release evidence.

| Run record fields | Required value |
| --- | --- |
| `schema`, `requirement`, `release`, `root`, `applies_to` | `az-aac/requirement-run/v1`, the exact ID, `id@version`, Terraform root and sorted target IDs. |
| `tested_revision`, `date`, `source`, `requirement_sha256` | Full Git commit, run date in YYYY-MM-DD, standard path and digest of the matching rule. The generator hashes a YAML row as sorted JSON or a Markdown guardrail as bytes. |
| `inputs`, `dependencies`, `controls` | Path-to-digest maps from `binding()` in the [generator](../../scripts/release_manifest.py). Include the model, overlay, linked tests, root, modules, lock, Python pins and applicable control files including shared helpers. |
| `inventory`, `inventory_sha256` | Exact [dependency inventory](../../docs/architecture/dependency-inventory.md) v1 report and its digest including the final newline. The selected root, lock and relevant input hashes must agree. |
| `scope`, `check` | For `offline`, name the linked executable check. For `azure`, use `readback`. For `end_to_end`, use `traffic` or `recovery`. |
| `result`, `cases`, `observations` | A `passed` run covers every target once. Map each ID to `test` offline or the live check name. Count successful targets. Use zero and an empty map for `failed` or `skipped`. |

For a live pass, the index also needs a separate `observation` object with
`evidence` and `sha256`. Its file uses `schema` of `az-aac/observation/v1`,
`receipt_sha256` for the run bytes, the same `check` and a `targets` map
with `passed` for each ID. Synthetic deployments cannot claim a live pass.

The verifier rejects contradictory records. It checks ancestry, compares
scoped files and checks the individual standard row. A same-day edit can
invalidate a run. Unrelated standard rows do not invalidate it. Shared
inputs affect every requirement that uses them. Missing or shallow history
leaves the comparison unknown.

A passing run needs a complete inventory. The current verifier reads the
tested commit's input files in a temporary directory and compares the exact
report digest. It never runs code from the old commit. An unrelated change
to another module therefore leaves the comparison intact.
The current inventory still reports gaps. The owner must decide
which producer and evidence to trust before accepting real records.
Issue #48 covers harness output and #79 covers deployed drift. No script
here signs a record, approves a source or authorises a deployment.

## Test the release report

Run these commands from the repository root. Use the fixed date for
regression checks. Omit it for today's review and exception expiry checks.

```bash
python3 -m pytest -q scripts/tests/test_release_manifest.py scripts/tests/test_check_stale_proof.py
python3 scripts/release_manifest.py architecture/releases/azure-foundation.yaml --as-of 2026-12-12 --check
python3 scripts/release_manifest.py architecture/releases/azure-foundation.yaml --check
python3 scripts/check_stale_proof.py
```

`VALID` means the report agrees with its inputs. Check the run results
separately. The design review falls due on 8 June 2027. The synthetic
exception for `HUB-STD-020` runs to 30 June 2027. The earlier date governs.
With owner approval, replace `--check` with `--write` twice and compare
the hashes of `manifest.json` and `test-matrix.md`. They must match across
the two runs. Keep historical kit records unchanged.

## Use it

1. Check your overlay: `python3 scripts/check_overlay.py overlay/<your-name>`.
   It must print VALID.
2. Copy `azure-foundation.yaml`, point `overlay` at your overlay and run
   `python3 scripts/release_manifest.py <your copy> --write`.
3. Read the generated `test-matrix.md`. Each GAP and NOT RUN is work your
   organisation owns before production.
4. Assign the Azure Policy definitions the policy manifest lists, at your
   scope. Create an exemption only for an approved, in-date exception, and give
   it the same expiry. [Enterprise Policy as Code](https://github.com/Azure/enterprise-azure-policy-as-code)
   is one way to manage assignments and exemptions as files.
5. Plan and apply with the generated variables file as
   [architecture/models/README.md](../models/README.md) describes.

## Upgrade and roll back

- The manifest pins provider versions from the root's lock file and the AVM
  module version from the module. CI runs `scripts/check.py`, which includes
  `release_manifest.py --check`, so an upgrade fails CI until someone
  regenerates the manifest and reviews the change.
- Run `python3 scripts/check_stale_proof.py` to see changed inputs and
  unknown comparisons. A date alone cannot identify the tested revision.
- To roll back, check out the earlier release commit and plan. Terraform shows
  what reverts. Review the plan for destructive changes and traffic disruption.
  Changing a network's address space can need its peerings rebuilt,
  as the [hub-spoke runbook](../runbooks/hub-spoke-platform.md) explains.

## Known limits

- Guardrail coverage is partial. The policy manifest lists each control's gaps.
- A policy can find no violations when a plan has no matching resource. The synthetic
  inputs define no subnets, so GR-001 has no subnet result here.
- The release is checked with the synthetic overlay. No organisation's values
  have been tested in Azure.
- Only the hub-spoke network slice exists. It has no firewall, gateway, DNS,
  diagnostics or identity resources.

## Roadmap

These are plans, not releases. Issue #140 ranks module work.

1. Azure Foundation, next slices: private DNS (#109), diagnostics to a central
   workspace (#118), Key Vault and managed identity as shared services.
2. Container hosting: AKS and Container Registry, which have modules and kits.
3. Enterprise integration: Service Bus and Event Hubs, which have modules.
4. Data platform: PostgreSQL and Blob Storage, which have modules.
5. Enterprise AI platform. Foundry, AI Search and AI gateway have modules.
   The [coverage register](../resource-coverage.yaml) lists no Azure kit for them.

Each later pack depends on the foundation's network, DNS and identity slices.
