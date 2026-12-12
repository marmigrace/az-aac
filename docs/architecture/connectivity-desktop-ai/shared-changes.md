# Shared changes for the integration owner

The [field proposals](register-changes.yaml) describe additions to existing rows on `de64718`. This file is a change list only.
Read the [results](validation.md) before integrating. No shared file has changed in this draft.
Reconcile other branches against current main first. Stop on changed meanings, existing values that differ or a missing key.
Keep comments, aliases, approval records, exception text, review dates and the existing order.

## Register edits

| Destination | Select | Proposed change |
| --- | --- | --- |
| `architecture/resource-coverage.yaml` | `resources[].name` | Union the pattern paths, set the matching module and runbook. Keep current priorities, groups, `kit` and `azure_proof`. |
| `architecture/pattern-catalogue.yaml` | `patterns[].name` | Set the four listed fields. Use `guidance` while verification remains open. Explain the optional Foundry model and existing API parent in the catalogue context. |
| `architecture/standards/all-resources/coverage.yaml` | `services[domain/slug][GR-ID]` | Add the six module keys from the proposal under `services`. Two GR-001 entries are partial. The other 16 entries record missing checks. |
| `architecture/standards/<slug>.yaml` | `requirements[].id` under each path in `standards` | Union `proven_by` links with current artefacts. Set `set_by` for 19 configured aspects only. Set `checked_by` to GR-001 for FND-STD-001 and SEA-STD-001 only. Keep the remaining operator checks. |
| `sources/registry.yaml` | Match the normalised URL in `sources` and `candidates` | Extend `cited_in` for 28 existing entries. Add 39 missing entries under `candidates`, with `url` and `cited_in` only. Recheck for duplicates before adding. Only a person can approve a source. |

Use `module` for all six proposed entries. Each module owns settings in its primary standard, including the AI policy on an existing API.
The newer `supporting_module` field is for a component that does not own the service standard. The traceability check skips those components.

The artefact links identify where to inspect an implementation. They carry no execution or acceptance status.
Compare each row with the [requirement trace](requirements.md), including its operating procedure and pattern exclusions.
The private access controls check a public access setting. Private endpoint approval, DNS and client reachability still need proof.

## Navigation and generated pages

1. Add the proposed pattern links in `architecture/patterns/networking/README.md`, `architecture/patterns/compute/README.md` and `architecture/patterns/ai/README.md`. Add the corresponding entries in `architecture/runbooks/README.md` and `infra/terraform/modules/README.md`.
2. In `architecture/reference-architectures/`, review each introduction and implementation link against the narrow variants below. Keep maturity and proof separate.
3. Regenerate once after combining batches. Run the three commands below from the repository root. Check the six service pages in `architecture/standards/`, `architecture/pattern-catalogue.md`, `COVERAGE.md`, the root `README.md` and the four summary and domain charts under `assets/coverage/`.

| Reference architecture below that directory | Link to this variant |
| --- | --- |
| `networking/hybrid-connectivity-platform.md` | [Active-active gateway only](../../../architecture/patterns/networking/hybrid-standard.md) |
| `networking/edge-connectivity-traffic-management-platform.md` | [Traffic Manager priority DNS](../../../architecture/patterns/networking/edge-global.md) |
| `compute/azure-virtual-desktop-platform.md` | [Pooled desktop control plane](../../../architecture/patterns/compute/virtualdesktop-standard.md) |
| `ai/microsoft-foundry-platform.md` | [Account and project](../../../architecture/patterns/ai/foundry-standard.md) |
| `ai/azure-ai-search-platform.md` | [Search service for push ingestion](../../../architecture/patterns/ai/search-standard.md) |
| `ai/azure-ai-gateway-platform.md` | [Policy on one existing API](../../../architecture/patterns/ai/gateway-standard.md) |

```sh
python3 scripts/check_resource_standards.py --write
python3 scripts/check_pattern_catalogue.py --write
python3 scripts/check_resource_coverage.py --write
```

## Reviews and later proof

- Use the exact pattern, module and runbook paths in the first section of the proposal as the 18 review targets in `scripts/requirements_reviewed.json`. Have an independent reviewer compare each with the wording on the integrated commit and follow the repository review process. Do not copy hashes or add exclusions.
- Keep `infra/tests/azure/lib.sh` and its `SERVICES` list, `config.sh`, `run.sh`, workflow choices and proof fields unchanged. No automated Azure kit is ready. A later approved kit needs its own `infra/tests/azure/<slug>/service.sh`, isolated inputs, scoped teardown and evidence checks. Review the [read-back mappings](readback/) before installing any as `as-built.yaml`. Keep API policy evidence manual.
- Leave `infra/terraform/environments/reference-landing-zone/` unchanged. Only that composition may later connect the approved subnet, addresses, private network, host IDs or API parent to these modules. Never create a second shared service. Confirm interfaces and ownership with the foundation, APIM and VM owners before wiring.
- Run the repository checks again, including the two wording checks and all native Terraform tests. Resolve outstanding items in the [deployment handover](claude-handover.md) before seeking live approval.
