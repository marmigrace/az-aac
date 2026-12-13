# Compute architecture review checkpoint

Candidate fixes for [issue 176](https://github.com/marmigrace/az-aac/issues/176) against [the starting revision](https://github.com/marmigrace/az-aac/tree/a3caf17e0513c93a8b2411da088669d99c9a762a), 12 December 2026.

This is a partial guidance change, not an acceptance or a deployment result. High-impact source checks targeted the findings in the issue. No Azure tests or independent review were performed.

| Design | Candidate correction | Remaining proof |
| --- | --- | --- |
| App Service | Windows worker destination overlap and multi-plan subnet sizing | Test selected SKU, scaling and private dependencies |
| Functions | Worker-only preview distinction and rolling update bounds | Test triggers, version compatibility and replay |
| Virtual Machines | Delete options and portal-specific defaults | Test restore and retained-resource costs |
| VM Scale Sets | Distinguish model rollout from OS image and guest patching | Test health, draining and replacement |
| Virtual Desktop | Optional UDP transport and TCP fallback | Prove private baseline and selected transport |
| Azure Batch | Separate private endpoint and task storage checks | Prove account and node DNS and durable task output |
| VM Image Builder | Explicit staging, network and cleanup checks | Resolve product-source conflict for chosen topology |
| DevTest Labs | Current shared storage quota and lab capacity limitation | Confirm actual quota and public IP controls |

Eight logical views have editable Mermaid sources matching the document blocks. Existing Image Builder and DevTest Labs sources were updated rather than recreated. These are conceptual views, not deployment topology. Eight focused deployment-path views now have native Draw.io and companion SVG files. They embed Microsoft catalogue SVGs without recolouring, cropping or distortion. The native model is embedded in each companion SVG. Both are generated from the same labels, relationships and geometry. Automated construction checks cover unique node IDs, valid edge references, approximate text bounds and page geometry. The companion SVGs are programmatically generated, not independently exported through the Draw.io application. Actual visual inspection, full source and traceability checks, independent assurance and `python3 scripts/check.py` remain NOT RUN. Do not mark these gates complete. Source approval and maturity are unchanged.

No infrastructure, policy, workflow, dependency or settings changes. Existing drawing guidance disagrees about native source packaging and location. Keep the existing architecture location and obtain the owner's decision before changing the rules.

## Diagram review notes

The diagrams use focused lanes for the principal paths instead of duplicating a complete topology in each lane. Repeated service names identify the same conceptual resource, not additional deployments. Region, subscription, tier and recovery choices remain adopter inputs. Complete deployment-specific network, trust and ownership boundaries during adoption. The drawing standard remains authoritative. The source packaging discrepancy is not resolved by this change.

## Repeatable documentation completeness measure

The same five binary checks were applied to the starting and candidate documents: inline logical Mermaid, linked editable logical source, linked native deployment drawing, embedded companion SVG, and a description above plus explanation below the deployment view. Each is worth 20 points. This is artefact completeness, **not** an architecture quality or visual assurance score.

| Service | Before | After |
| --- | ---: | ---: |
| App Service | 0 | 100 |
| Functions | 20 | 100 |
| Virtual Machines | 0 | 100 |
| VM Scale Sets | 0 | 100 |
| Virtual Desktop | 20 | 100 |
| Azure Batch | 20 | 100 |
| VM Image Builder | 40 | 100 |
| DevTest Labs | 40 | 100 |
| Mean | 17.5 | 100 |

## Second-pass construction review

All eight candidate native models matched their companion SVG embedded models, had unique IDs and resolved every edge reference. The App Service view now repeats the same slot private endpoint for app and SCM paths rather than implying two endpoints are necessary. See [Microsoft private endpoint and SCM DNS guidance](https://learn.microsoft.com/en-us/azure/app-service/overview-private-endpoint). Native multiline labels now use XML character references so parsing preserves their line breaks. The review did not visually inspect the rendered images and was performed by the authoring assistant, not an independent reviewer. The proposed 95/100 visual acceptance threshold cannot be scored from these results. Full checks, visual inspection and independent assurance remain outstanding. No human approval or live service testing is recorded.
