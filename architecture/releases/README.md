# Releases

A release says exactly what a composed platform capability is, which versions
it pins and how far each requirement is proven. The manifest is generated from
existing records. Nobody writes it by hand.

| Release | Version | Maturity | Live test with its values |
| --- | --- | --- | --- |
| [Azure Foundation, hub-spoke network slice](azure-foundation/test-matrix.md) | 0.1.0 | Lowest must: guidance. 3 Azure tested, 14 offline validated. | [NOT RUN](azure-foundation-live-test-plan.md) |

## Maturity levels

Each requirement gets one level, at the scope stated. A higher level is never
inferred from a lower one.

| Level | Means | Does not mean |
| --- | --- | --- |
| Guidance | A runbook or document covers it | Anything is built or checked |
| Buildable | The root or a module it uses sets it, with no test | It is tested or checked |
| Offline validated | A design check, Terraform mock test or policy control exists for it. CI runs them. | Azure behaves that way, or that this release's run passed |
| Azure tested | A passed run of a kit that builds this release's root read it back in Azure | It holds for your values or after later changes |
| End-to-end verified | Traffic or a failure was tested through the composed design | No requirement has this yet |

A skipped step, a missing evidence file, a run without `RESULT: PASS`, a kit
that builds a different root or a row the as-built table does not list is
never counted as Azure tested. The manifest reports the lowest level among the
must requirements, not the highest.

Patterns use a shorter ladder: guidance, buildable and verified (see the
[pattern catalogue](../patterns/README.md)). Offline validated sits inside
buildable. Verified in a pattern means Azure tested here. The hub-spoke pattern
still says guidance. It needs the pattern workflow to update.

## How the Azure Foundation slice is composed

```mermaid
flowchart LR
  accTitle: Azure Foundation hub-spoke slice composition
  accDescr: The architecture model and an overlay give the effective design. The reference landing zone root builds it from the VNet module, which wraps an Azure Verified Module. Evidence comes from offline checks and the hub-spoke and VNet test kits.
  M["Model: hub-spoke-foundation"] --> E["Effective design"]
  O["Overlay"] --> E
  E --> R["Root: reference-landing-zone"]
  R --> V["Module: networking/virtual-network"]
  V --> A["AVM avm-res-network-virtualnetwork"]
  E --> X["Release manifest and test matrix"]
  K["Kits: hub-spoke-platform, virtual-network"] --> X
```

| Part | Owner | Source |
| --- | --- | --- |
| Model and release definition | Solution architect | `architecture/models/`, `architecture/releases/` |
| Overlay values, decisions, exceptions | Adopting organisation | `overlay/<name>/` |
| Root and module | Terraform engineer | `infra/terraform/environments/reference-landing-zone`, `infra/terraform/modules/networking/virtual-network` |
| Policy assignment and exemptions | Adopting organisation | Definitions in `infra/policy-as-code/azure-policy/vnet/`. This repository assigns nothing. |
| Live tests | Repository owner, with authorisation | `infra/tests/azure/` |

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
- A newer Azure proof does not cover a change made after its date. Run
  `python3 scripts/check_stale_proof.py`, which warns when that happens.
- To roll back, check out the earlier release commit and plan. Terraform shows
  what reverts. Replacing a peering interrupts that spoke's traffic but loses
  no data. Changing a network's address space can need its peerings rebuilt,
  as the [hub-spoke runbook](../runbooks/hub-spoke-platform.md) explains.

## Known limits

- Guardrail coverage is partial. The policy manifest lists each control's gaps.
- A policy control passes a plan that has no matching resource. The synthetic
  inputs define no subnets, so GR-001's subnet checks pass with nothing to check.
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
5. Enterprise AI platform: no module or kit yet.

Each later pack depends on the foundation's network, DNS and identity slices.
