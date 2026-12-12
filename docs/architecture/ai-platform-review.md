# AI platform assurance checkpoint

Targeted guidance corrections for [issue 178](https://github.com/marmigrace/az-aac/issues/178), against [the starting revision](https://github.com/marmigrace/az-aac/tree/f1531745e3c67ab138c726b089035815c4a5200b), 12 December 2026.

This is a sampled review of material technical risks, not a complete source approval or an independent acceptance.

## Findings and fixes

| Finding | Corrected guidance | Evidence still required |
| --- | --- | --- |
| FND-01 | Deployment geography differs from one region. Data zones and managed compute have different boundaries. | Confirm approved model, deployment type, tool and processing location. |
| FND-02 | Deployment SKU controls do not establish instant access or Auto denial. Model and provider controls need scope verification. | Denied deployed and instant names, Auto, direct calls and policy bypass. |
| FND-03 | Network guardrails do not cover all agents or tool downstream requests. | New-session test, denied tool access and downstream egress. |
| FND-04 | Distinguish saved inference history, state, files and abuse monitoring from stateless inference. | Data inventory, terms, retention and deletion, and synthetic content leak checks. |
| SEA-01 | Separate inbound, ingestion, query-time and remote-source paths. | DNS and access from actual runtime, supported tier, target approval and denied outbound path. |
| SEA-02 | Separate caller authorisation from delegated user permission evaluation. | Two users, disjoint grants, revocation, missing tokens, elevated-read and direct-query denial. |
| AIG-01 | Token accounting, UTC quota periods, concurrency and remaining-quota accuracy limit admission controls. | Authenticated key derivation, cross-gateway load and provider billing reconciliation. |
| AIG-02 | Provider-side enforcement, approved routing and isolated optional cache. | Direct endpoint, alternate project, guardrail override and cache isolation tests. |
| AIS-01 | No standing Speech key exception. API-specific keyless and network testing is required. | Synthetic SDK and endpoint tests, including unsupported operations. |
| AIS-02 | Account deployment inventory is insufficient to prove no foundation model access. | Denied project, deployment, instant model and Auto calls. |

## Primary sources reviewed

- [Deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types)
- [Instant model access](https://learn.microsoft.com/en-us/azure/foundry/concepts/instant-models)
- [Guardrail configuration](https://learn.microsoft.com/en-us/azure/foundry/guardrails/how-to-create-guardrails)
- [Models sold by Azure data privacy](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy)
- [Agentic retrieval networking](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-network-security)
- [Query-time permission filtering](https://learn.microsoft.com/en-us/azure/search/search-query-access-control-rbac-enforcement)
- [LLM token-limit policy](https://learn.microsoft.com/en-us/azure/api-management/llm-token-limit-policy)
- [Speech SDK Entra authentication](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-configure-azure-ad-auth)
- [Custom subdomains](https://learn.microsoft.com/en-us/azure/ai-services/cognitive-services-custom-subdomains)

The Speech endpoint documentation conflict remains open. The instant access/Auto and guardrail override questions are not verified by a deployment. New references in the source register are candidates only. Existing source approval and document maturity fields are unchanged.

## Diagram artefact completeness

Five binary checks, each worth 20 points: inline logical diagram, linked editable logical source, linked native deployment drawing, embedded SVG, and explanation around that drawing. This measures artefact presence only, not visual or technical quality.

| Architecture | Before | Candidate |
| --- | ---: | ---: |
| Microsoft Foundry | 0 | 100 |
| Azure AI Search | 0 | 100 |
| AI gateway | 20 | 100 |
| Foundry Tools | 40 | 100 |
| Mean | 15 | 100 |

Each focused deployment-path drawing uses the repository's existing brand colours and catalogue icons, and separates labelled boundaries from Azure managed services. The SVG contains the native editable model and uses the same layout inputs. Construction checks verified geometry, node references, label bounds and embedding. Actual rendered visual inspection, Draw.io application export and independent drawing quality assessment remain open. No production placement or approved region is implied. The general drawing standard and Draw.io-specific packaging rules differ. This batch follows the existing architecture directory convention without changing the rules.

## Evidence and remaining work

All four designs retain guidance status. No Azure test, independent reviewer acceptance, complete source review, claim-file re-verification or configuration proof is recorded. The proposed validation scenarios are not tests that have passed. Verify applicable guardrails and traceability against the current repository before acceptance, and review all five Well-Architected pillars using the named service and security, privacy, reliability and FinOps reviewers.

Full repository checks are NOT RUN locally because this execution environment cannot resolve GitHub to clone the repository. CI is the available full validation route. No infrastructure, policy, workflows, dependencies or settings were changed.

Previous compute PR #177 is merged, but its review notes still disclose missing visual and independent acceptance evidence. Keep that gap visible in final programme assurance.
