# Integration record and independent review

This repair registers the six services delivered in [PR #214](https://github.com/marmigrace/az-aac/pull/214).
The [comparison base at 287ae91](https://github.com/marmigrace/az-aac/commit/287ae91851182251bb84e140ca455f4098c6b24b) also includes the separate workload changes in PR #212.
The [field list](register-changes.yaml) records this batch. Use the shared registers for subsequent changes. Do not apply the list a second time.

## Integrated changes

| Register | Change and evidence boundary |
| --- | --- |
| [Resource coverage](../../../architecture/resource-coverage.yaml) | Six pattern, module and runbook links. No kit, priority, approval or Azure proof was added. |
| [Pattern catalogue](../../../architecture/pattern-catalogue.yaml) | Six existing entries now link to scoped examples. Each retains guidance maturity. The gateway policy depends on the existing API Management service. |
| [Guardrail coverage](../../../architecture/standards/all-resources/coverage.yaml) | Eighteen entries. GR-001 checks only public access on Foundry and Search. Sixteen entries have no dedicated policy check. |
| [Standards](../../../architecture/standards/README.md) | All 79 requirements link to their pattern and runbook. Sixteen configured aspects have positive plan assertions. The [trace](requirements.md) separates implementation from operator evidence. |
| [Source register](../../../sources/registry.yaml) | Extended 28 existing citation lists and added 39 candidates. Approval status, previous dates and existing references are unchanged. |

Each example owns settings in its primary standard. Even the policy-only module remains in the traceability check.
Selecting a safety policy does not approve a model change. An empty deployment inventory does not attribute costs.
The API admission counter still needs independent latency, error and consumer telemetry.

## Reference architectures and variants

| Reference architecture under `architecture/reference-architectures/` | Link to this variant |
| --- | --- |
| `networking/hybrid-connectivity-platform.md` | [Active-active gateway only](../../../architecture/patterns/networking/hybrid-standard.md) |
| `networking/edge-connectivity-traffic-management-platform.md` | [Traffic Manager priority DNS](../../../architecture/patterns/networking/edge-global.md) |
| `compute/azure-virtual-desktop-platform.md` | [Pooled desktop control plane](../../../architecture/patterns/compute/virtualdesktop-standard.md) |
| `ai/microsoft-foundry-platform.md` | [Account and project](../../../architecture/patterns/ai/foundry-standard.md) |
| `ai/azure-ai-search-platform.md` | [Search service for push ingestion](../../../architecture/patterns/ai/search-standard.md) |
| `ai/azure-ai-gateway-platform.md` | [Policy on one existing API](../../../architecture/patterns/ai/gateway-standard.md) |

## Review required before merge

The reviewer needs to compare the wording, inheritance, resource settings, positive and negative tests, runbook checks and exclusions for each service.
Use the three linked artefacts in each row. Check against the integrated commit. Record unresolved findings before accepting any item.

| Standard | Pattern | Module | Runbook |
| --- | --- | --- | --- |
| [Hybrid VPN gateway](../../../architecture/standards/hybrid-connectivity.yaml) | [Pattern](../../../architecture/patterns/networking/hybrid-standard.md) | [Module](../../../infra/terraform/modules/networking/hybrid-connectivity/README.md) | [Runbook](../../../architecture/runbooks/hybrid-connectivity.md) |
| [Edge DNS traffic management](../../../architecture/standards/edge-traffic-management.yaml) | [Pattern](../../../architecture/patterns/networking/edge-global.md) | [Module](../../../infra/terraform/modules/networking/edge-traffic-management/README.md) | [Runbook](../../../architecture/runbooks/edge-traffic-management.md) |
| [Azure Virtual Desktop](../../../architecture/standards/virtual-desktop.yaml) | [Pattern](../../../architecture/patterns/compute/virtualdesktop-standard.md) | [Module](../../../infra/terraform/modules/compute/virtual-desktop/README.md) | [Runbook](../../../architecture/runbooks/virtual-desktop.md) |
| [Microsoft Foundry](../../../architecture/standards/microsoft-foundry.yaml) | [Pattern](../../../architecture/patterns/ai/foundry-standard.md) | [Module](../../../infra/terraform/modules/ai/microsoft-foundry/README.md) | [Runbook](../../../architecture/runbooks/microsoft-foundry.md) |
| [AI Search](../../../architecture/standards/ai-search.yaml) | [Pattern](../../../architecture/patterns/ai/search-standard.md) | [Module](../../../infra/terraform/modules/ai/ai-search/README.md) | [Runbook](../../../architecture/runbooks/ai-search.md) |
| [AI gateway policy](../../../architecture/standards/ai-gateway.yaml) | [Pattern](../../../architecture/patterns/ai/gateway-standard.md) | [Module](../../../infra/terraform/modules/ai/ai-gateway/README.md) | [Runbook](../../../architecture/runbooks/ai-gateway.md) |

The six pattern reviews and twelve module and runbook reviews remain open.
No review fingerprint, pending list, control rule, CI workflow or live deployment was changed.
After independent review, follow the repository process for each reviewed path in `scripts/requirements_reviewed.json`.
Check for intervening changes before recording an acceptance.

## Reproduce the integration checks

Regenerate only after changing a register. Review the resulting pages and the coverage charts before running the checks.

```sh
python3 scripts/check_resource_standards.py --write
python3 scripts/check_pattern_catalogue.py --write
python3 scripts/check_resource_coverage.py --write
python3 scripts/check_guardrail_coverage.py
python3 scripts/check_pattern_standards.py
python3 scripts/check_traceability.py
```

Keep the landing zone, Azure test harness, workflow choices and proof fields unchanged.
Each future kit needs separate scope, a safe teardown and owner agreement.
Use the [read-back drafts](readback/) and the [deployment handover](claude-handover.md) to identify remaining work.
