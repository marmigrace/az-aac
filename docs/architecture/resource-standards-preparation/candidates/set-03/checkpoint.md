# Set 3 resource-standard candidates

Status: historical authoring evidence. Canonical placement proposed in issue #200, pending independent review and owner acceptance. Baseline: `bac0c26a9d2ce71d7662245e75b915c82f6e9d1a` (main). [Issue #196](https://github.com/marmigrace/az-aac/issues/196).

## Delivered

| Batch | Register entry | Must | Should | Sampled claims |
| --- | --- | ---: | ---: | ---: |
| RS-05 | Network security and inspection (incl. NSG) | 15 | 2 | 4 |
| RS-05 | Private connectivity (Private Link, DNS) | 14 | 2 | 3 |
| RS-05 | Bastion | 13 | 3 | 7 |
| RS-05 | NAT Gateway | 12 | 2 | 5 |
| RS-06 | Hybrid connectivity (incl. ExpressRoute) | 13 | 2 | 4 |
| RS-06 | Edge traffic management | 14 | 1 | 4 |
| RS-06 | Regional traffic management | 14 | 2 | 3 |
| RS-06 | Virtual WAN | 14 | 1 | 4 |
| Total | Eight candidates | 109 | 15 | 34 |

Eight YAML candidates and eight companion claims files were staged with their future target paths in PR #197. These files are historical inputs. The canonical copies and derived views are proposed in issue #200. The author read the corresponding reference architectures, existing standards and shared guardrails. Each scope is proposed. Requirements are repository choices unless explicitly attributed. No new external control identifiers are asserted.

## Source and design reconciliation

The author opened the cited Microsoft Learn pages and all five Well-Architected Framework checklist pages on 2026-12-13. This was a sampled review, not full G1 source assurance. The schema requires a source date. Each candidate expressly labels that date as sampled only. Do not treat it as acceptance. No complete Microsoft recommendations comparison is asserted.

| Candidate | Reference architecture | Unresolved evidence |
| --- | --- | --- |
| network-security-inspection | `architecture/reference-architectures/networking/network-security-inspection-platform.md` | No complete inspection module or live route and traffic evidence established. Verify firewall SKU-specific threat features, zones, limits and log categories. |
| private-connectivity | `architecture/reference-architectures/networking/private-service-connectivity-platform.md` | The existing private-link pattern is guidance, not a general implementation. Verify service-specific zones, forwarding, target support and resolver limits. Key Vault component evidence is not proof of generic DNS or client connectivity. |
| bastion | `architecture/reference-architectures/networking/azure-bastion-platform.md` | Verify recording exclusions, including portal Entra RDP and storage immutability and versioning, subnet route restrictions, SKU and zone changes and audit categories. Private-only native access must not be represented as recorded. No deployment or recording test established. |
| nat-gateway | `architecture/reference-architectures/networking/nat-gateway-platform.md` | Verify regional exclusions, supported subnet types, SKU limitations, zone characteristics, port and connection limits and metric names. No gateway module or end-to-end egress evidence established. |
| hybrid-connectivity | `architecture/reference-architectures/networking/hybrid-connectivity-platform.md` | Verify retirement paths, ExpressRoute Direct MACsec scope, IPsec over private peering constraints, BGP and route preference and provider limits. Existing VNet code does not implement a tested hybrid path. |
| edge-traffic-management | `architecture/reference-architectures/networking/edge-connectivity-traffic-management-platform.md` | Verify tier and private-origin eligibility, WAF policies, TLS property names, DNS TTL defaults and pricing. Traffic Manager supplies neither TLS termination nor proxy inspection. No edge module or bypass tests established. |
| regional-traffic-management | `architecture/reference-architectures/networking/regional-traffic-management-platform.md` | Verify current private deployment constraints, required probe sources, Standard Load Balancer outbound rules, zone support and ruleset lifecycle. No equivalent module or live tests established. |
| virtual-wan | `architecture/reference-architectures/networking/virtual-wan-platform.md` | Verify hub sizing, limits, inter-hub inspection, storage endpoint bypass, routing intent prerequisites and DDoS eligibility. The attempted disaster recovery page was inaccessible. No deployed managed hub or path tests established. |

VNet and hub-spoke retain address-space and peering requirements. Network inspection owns the inspection path. Private connectivity owns endpoint policy and DNS. Bastion owns administration. NAT Gateway owns address translation, not filtering. Hybrid owns external transport. Edge owns global proxy or DNS routing. Regional ingress owns the selected frontend. Virtual WAN owns managed hub transit. Private paths alone do not establish authorisation, encryption or effective filtering.

## Validation actually performed

Author-side JavaScript construction checks passed for 124 unique identifiers, all ten required topics and five pillar prefixes per candidate, approved statement verbs, sentence length, banned terms, source keys, WAF ranges and unique default inputs. These checks are not the repository JSON Schema or validation suite.

Local GitHub checkout failed with `Could not resolve host: github.com`. The native generator, live claim checker, offline checks, full schema validation and generated Markdown have not run. No independent agent invocation, Azure deployment, Terraform or OPA validation occurred. Review perspectives were applied by one author, not separate autonomous agents. No assurance score or acceptance is claimed.

## Original promotion plan (historical)

1. Review the eight resource scopes and close or explicitly revise the outstanding foundation and workflow acceptance gates.
2. Independently complete product, domain/WAF, security and engineering reviews, including the full recommendation comparison where applicable. Repair all high and medium findings.
3. Inspect actual implementation, controls and tests before recording any proof. Keep gaps visible.
4. Move the reviewed YAML and facts to canonical paths. Generate Markdown using the existing generator, run the per-resource checks, then register verified entries serially and regenerate the shared catalogue and coverage.
5. Run the full existing checks. Record command outputs and reviewed revision. Owner accepts and merges.

Potential future simplification: shared role and change requirements could be consolidated into an approved common control after confirming applicability and actual guardrail coverage. Keep explicit variant-specific networking and recovery outcomes.

## Canonical catalogue reconciliation (2026-12-13)

The owner approved canonical placement in a draft pull request as the review boundary. The eight historical YAML files and facts here are retained unchanged. Review and maintain the [canonical standards index](../../../../../architecture/standards/README.md) and `sources/claims/` instead. All 124 requirement identifiers are preserved. Twenty-six sampled product source pages were reopened. The private endpoint network-policy enum quote was aligned with the source. EDGE-STD-002 and RT-STD-004 were clarified to avoid blocking required platform traffic. Scope and pending assurance are visible in the first evidence row of each page.

Connector-side checks validate the version 2 schema constraints, statement rules, ten topics, five pillars, unique new requirement identifiers, default inputs, YAML round-trip and resource counts. The eight Markdown pages reproduce the pinned generator's rendering logic. The standards index, resource register, coverage view, root count and charts use the existing coverage formulas. Native Python generation, live claim checking, repository validation and independent assurance have not run in this session because the local runner cannot resolve github.com. Do not merge until the native checks and owner review pass. No policy, deployment, implementation or source approval is inferred. Outstanding verification from the original checkpoint remains applicable.
