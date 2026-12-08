---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# AI gateway platform on Azure API Management

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable or verified in Azure |
| Version | 0.1 |
| Domain | AI and integration; security, networking, governance and management dependencies |
| Owner | AI gateway service owner recommended; appointment and shared APIM ownership unverified |
| Last reviewed | 2026-12-08; repository context and source status below |

## Business need and platform outcome

The [programme](../../../TODO.md) includes an AI gateway platform (AIG-S01).
This design recommends a reusable interface and operational control boundary between
authorised AI consumers and model providers. Microsoft describes AI gateway
capabilities in Azure API Management (AIG-S03): **AI gateway is APIM
capabilities, not a separately deployed Azure service**. Features vary and
must be checked. The [APIM platform design](../integration/azure-api-management-platform.md)
owns the general gateway foundation; this design adds AI-specific provider,
usage, data-handling and assurance boundaries. Shared deployment is an option,
not an assumed existing or mandated arrangement.

Sponsor, estate,
measurable outcome and requirements baseline are unverified.

## Applicability and boundaries

Consider for teams needing controlled access to approved model endpoints
through a common gateway interface. It is not a model host, application, prompt
design, agent orchestration, safety certification or a substitute for provider
and consumer responsibilities. The [Foundry platform design](microsoft-foundry-platform.md)
describes a separate possible backend; provider choice is not decided.
Consumers own prompts, output use, application safety evaluation and business
outcomes; provider owners own model endpoint and service terms. Gateway
operators own agreed control configuration and operational telemetry, subject
to confirmed feature support.

Assume identity, DNS, connectivity, monitoring, data governance and provider
access are supplied externally; ownership and compatibility are unverified.
Provider contract, API version, region, classification, residency, retention,
streaming, token accounting and failure semantics can materially change the
design and require owner decisions. No estate, target or deployment is known.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised application teams call a versioned gateway-facing model API; operators manage provider mappings and controls. Protocol, API schema, streaming and error contracts TBD. | Gateway, provider and consumer owners; agreement missing. |
| Variants and prerequisites | Single provider or assessed multiple providers; shared or isolated APIM deployment. Consumer supplies owner, data classification, traffic, budget and provider/model needs. Support, parity and compatibility unverified. | Platform, data and provider owners; no supported variant agreed. |
| Service expectations | Availability, latency, throughput, token budget, support, retention, RTO and RPO TBD. No service commitment. | Service owner; agreement missing. |
| Ownership and boundaries | APIM owner operates foundation; AI gateway owner recommends AI controls and provider configuration; consumers and providers own their respective data and services. Handoffs and escalation TBD. | Recommended roles, not assigned or accepted. |

## Requirements and traceability

Local requirements are programme-derived design needs, not independently
approved organisational obligations. Source suffixes below refer to AIG-S IDs.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| AIG-S01 | [Programme](../../../TODO.md), agreed for delivery 2026-12-08, and task request | Scope only; approval record and versioned service requirements not supplied. |
| AIG-S02 | [Domain register](../../capabilities/azure-domain-register.yaml) v1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository files read 2026-12-08; applicability below. |
| AIG-S03 | [AI gateway capabilities](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities); [APIM key concepts](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts) | Both checked during authoring 2026-12-08 for AI gateway as APIM capabilities and feature variation; opened and checked 2026-12-08. No specific policy, tier, security or availability claim verified. |
| AIG-S04 | [APIM platform design](../integration/azure-api-management-platform.md); [AI pattern index](../../patterns/ai/README.md); [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) | Related and repository index; no AI pattern documented or deployable. ADR Recommended. |
| AIG-S05 | [LLM token limit policy](https://learn.microsoft.com/en-us/azure/api-management/llm-token-limit-policy) | Checked 2026-12-08: counter scope, concurrency overshoot and applicable tiers. |
| AIG-S06 | [Model deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) | Checked 2026-12-08: processing location by deployment type, and restriction with Azure Policy. |
| AIG-S07 | [Model retirements](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) | Checked 2026-12-08: retired model errors and upgrades at retirement. |
| AIG-S08 | [Analytics dashboard retirement](https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/analytics-dashboard-retirement-march-2027) | Checked 2026-12-08: retirement on 15 March 2027 for classic tiers. |

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| AIG-R01 | Offer versioned AI consumer and provider interfaces (S01, S03–S04) | Schema, models, provider and compatibility criteria TBD | AIG-D01; no AI pattern | Contract and provider interoperability tests missing; gateway owner. |
| AIG-R02 | Bound access, network paths and data exposure (S02) | GR-001/002 by scope; identity, data and transport criteria TBD | AIG-D02; no AI pattern | Allowed/denied access, data-flow and TLS tests missing; security and data owners. |
| AIG-R03 | Govern demand, token usage and cost (S01, S02) | Budgets, attribution, enforcement and GR-003 values TBD | AIG-D03; no AI pattern | Token accounting, load and billing reconciliation missing; FinOps owner. |
| AIG-R04 | Manage provider failure, recovery and change (S01) | SLO, RTO/RPO, failover and compatibility criteria TBD | AIG-D04; no AI pattern | Provider failure, rollback and recovery exercises missing; operations owner. |
| AIG-R05 | Monitor AI-specific controls without uncontrolled content disclosure (S01, S02) | Signal coverage, classification, retention and response TBD | AIG-D02–D03; no AI pattern | Log inspection and incident tests missing; security and operations owners. |

| Artefact or record | Revision and source of truth | Related IDs / action |
| --- | --- | --- |
| AIG-R01–R05, AIG-D01–D04 | This design v0.1; local recommendations only | Gateway owner to agree requirements and decisions. |
| APIM foundation and ADR-0001 | AIG-S04: APIM design v0.1; ADR Recommended, repository revision unrecorded | R01–R05; both platform owners resolve control ownership. |
| GR-001–003 and patterns | AIG-S02 register v1 and guardrail files; AIG-S04 pattern index; working-tree revision unrecorded | R02–R03; policy and engineering owners establish coverage. |
| Deployment, tests and evidence | No AI gateway entrypoint, test revision or operational records identified | R01–R05; engineering and operations to supply versioned evidence. |

No shared machine-readable traceability model was identified; repository
owner to confirm provenance and revision. IDs and links are not enforcement.

## Platform architecture

### Topology and flows

**Diagram placeholders:** create a context view and an AI-specific
logical trust-boundary view for platform architects, following the
[diagram standard](../../diagrams/README.md). Show external consumers,
operators, identity and enterprise monitoring; APIM foundation with a recommended
AI control profile inside its boundary; separately owned provider/model
endpoints, optionally Foundry. Label consumer request/response, management,
provider request/response and telemetry flows, data classification and
trust/ownership transitions. Mark recommended, optional and external elements,
unknown region and placement; do not draw a separate Azure AI gateway service.
Source and render are missing.

Recommended flow: a consumer crosses the gateway ingress and authorisation
boundary with a model request; the AI control profile checks agreed access,
usage and routing rules, then crosses the provider boundary using a separately
authorised connection. The response returns to the consumer. Operators change
provider mappings and controls across the management boundary; permitted
operational signals cross to monitoring. Control execution, supported policies,
streaming behaviour and provider integration are unverified, not assertions
that these features are configured or universally available.

### Components, standards and interfaces

| Building block | Role / requirements | Interface and dependency | Owner / evidence |
| --- | --- | --- | --- |
| APIM foundation | General gateway, management and network controls, R01–R05 | [APIM design](../integration/azure-api-management-platform.md); version and deployment choice TBD | APIM owner; no implementation evidence. |
| AI control profile | Recommended model API exposure, provider mapping, usage controls and telemetry, R01–R05 | Policy support, execution order, scope and versions require verification | AI gateway owner; S03 establishes only high-level capability. |
| Model provider | External inference endpoint and account, R01–R04 | Provider API, model/version, credentials, region and terms; compatibility TBD | Provider and data owners. |
| Identity, network and monitoring | Authorise paths and operate service, R02–R05 | Enterprise identity, DNS, certificates, logging and incident interfaces | Enterprise owners; support and integration missing. |

GR-002 requires approved encrypted transport and prefers managed identity
where supported; GR-001 supplies conditional private-access defaults. Verify
support separately for consumer-to-gateway and gateway-to-provider paths.

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner supplies placement and scopes; APIM and AI owners agree shared failure and administration boundaries. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding. |
| Identity | Identity owner supplies lifecycle; gateway and provider owners separately authorise identities. | Caller/backend identity methods and permission scopes unverified. |
| Networking | Network owner supplies approved routes and DNS for each direction; provider owner validates destination. | Private/public support, egress and tier constraints unverified. |
| Governance | Data and governance owners agree classification, provider terms, region, exceptions and tags. | Residency, retention and assignment unverified. |
| Monitoring | Monitoring owner provides approved collection and incident routing; gateway owner minimises content and investigates abuse. | Signal contents, retention and access missing. |

## Technical design and decisions

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| AIG-D01 | R01, R04 | Treat AI as an APIM control profile with explicit provider and version contracts. Sharing a foundation reduces duplication but couples change and failure domains. | Recommended; APIM and AI owners unassigned; S03. |
| AIG-D02 | R02, R05 | Separate caller, administrator and provider permissions; protect transport and minimise request/response content in logs. Review data transfers and provider terms before use. Privacy controls can reduce diagnostic detail. | Recommended; security and data owners. |
| AIG-D03 | R03, R05 | Assess per-consumer admission, token usage and cost attribution with alerts and budgets; verify policy semantics rather than assume hard caps or billing equivalence. Limits can reject legitimate demand. | Recommended; gateway and FinOps owners. |
| AIG-D04 | R01, R04 | Default to explicit provider/model mapping and documented failure response; assess fallback only after compatibility, privacy and residency review. Avoid silent substitution. Resilience may cost more and alter responses. | Recommended; provider and operations owners. |

The following are control design candidates, not claims that a particular APIM
policy or tier implements them:

| AI-specific control boundary | Recommended operating control and verification |
| --- | --- |
| Provider and model routing | Allow only reviewed destinations and API versions; test unsupported versions, provider errors, timeouts and any fallback before enabling it. Check data transfer and model equivalence separately. |
| Token and request usage | Establish per-consumer attribution and budget response; compare gateway measurements with provider records. Test concurrent requests, estimated versus actual usage and streaming before relying on any limit. |
| Content and telemetry | Default to minimal operational metadata rather than prompt or response capture; data owner must approve any content logging, access, retention and deletion. Check failure paths and debugging as well as normal operation. |
| Caching and safety | Treat caching as optional until tenant isolation, semantic equivalence, staleness and data retention are assessed. Content filtering or safety integration, if recommended, needs separate support and effectiveness evidence; consumers remain accountable for safe use. |

Documented behaviour that limits these controls:

- The `llm-token-limit` policy counts separately at each gateway, not across the
  whole APIM instance, so multi-region or workspace gateways multiply a
  consumer's allowance. Concurrent calls can temporarily exceed the limit. The
  policy page does not list the Consumption tier as applicable (AIG-S05). Do not
  treat the policy as a spend cap.
- A model deployment type, not the region alone, decides where prompts are
  processed. Data at rest stays in the geography, but Global types may process
  in any Azure region (AIG-S06). The data owner must choose the permitted types
  before a provider mapping is approved; restrict the others with Azure Policy.
- Retired models return `410 Gone`. Microsoft automatically upgrades standard
  deployments at model retirement, so AIG-D04's explicit mapping cannot by
  itself prevent substitution. Provisioned deployments are not upgraded
  (AIG-S07). Record retirement dates in the service contract, choose
  `versionUpgradeOption` for each deployment and plan manual migration for
  provisioned ones.

These choices are not accepted ADRs. [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
is Recommended and does not establish service support. Consequential provider,
isolation and failover decisions may require an ADR in the
[catalogue](../../adrs/README.md). Exceptions need scope, risk, compensating
controls, approver, review or expiry and dated approval; none is evidenced.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared APIM with AI profile | R01–R05, D01–D03 | Common governance; contention, policy scope and shared failure risks need tests. |
| Isolated APIM for AI | R02–R05, D01 | Candidate for distinct data, administration or capacity boundaries; duplicated operating and capacity costs. No selection. |
| Single provider, explicit failure | R01, R04, D04 | Simpler contracts and data boundary, but provider outage directly affects consumers. |
| Multiple providers / fallback | R01–R04, D04 | Candidate for resilience; model behaviour, API compatibility, cost and data transfer can differ. Feature and policy support unverified. |
| Direct provider access | R01–R05, D01 | May avoid gateway dependency; consumer must provide equivalent governance and accept fragmented control and telemetry after review. |

## Security and threat model

Assets include prompts, outputs, provider credentials, model mappings,
configuration, usage records and logs. Trust boundaries are consumer/APIM,
APIM/provider, administration and telemetry. Formal threat model and risk
acceptance are missing; security owner to lead with data, provider and consumer
owners. No gateway control is assumed to make model outputs safe.

| Risk ID | Requirement / control | Recommended mitigation and owner | Tests / evidence | Residual risk |
| --- | --- | --- | --- | --- |
| AIG-T01: unauthorised model access or credential misuse | R02; GR-001/002 | Separate scoped caller and provider identities; restrict paths and rotate fallback credentials; security and provider owners. | Positive/negative access and rotation tests missing. | Misconfiguration or compromised identity; acceptance unverified. |
| AIG-T02: prompt, output or telemetry crosses an unauthorised data boundary | R02, R05; GR-002 | Classify data, minimise content collection, restrict log access and review provider terms, retention and region; data owner. | Flow, log and provider terms review missing. | Exposure and residency risk unaccepted. |
| AIG-T03: usage abuse, quota exhaustion or inaccurate token accounting | R03–R05; no specific guardrail identified | Assess admission, quotas and alerts; reconcile gateway usage with provider billing; gateway and FinOps owners. | Concurrent and streaming limit tests, usage reconciliation missing. | Limits may not be exact or available; financial risk unaccepted. |
| AIG-T04: unsafe output, prompt injection or unapproved provider fallback | R01–R02, R04; no specific guardrail identified | Consumer evaluates model safety and tool permissions; provider changes require data and security review. | Adversarial evaluation and failure tests missing. | Gateway alone cannot establish output safety; acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Fit, dependencies and gap |
| --- | --- | --- |
| R01–R05 | [AI pattern index](../../patterns/ai/README.md): none documented or deployable | No AI gateway golden component; engineering to define provider, policy, identity and telemetry parameters. |
| R01–R05 | [Integration pattern index](../../patterns/integration/README.md): no pattern for this service; none deployable | No APIM foundation pattern. The APIM is an architecture, not a deployment pattern. |

## Well-Architected Framework and evidence

Platform lens, not certification. [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
were opened and checked 2026-12-08. S03 supports
the APIM capability relationship, not any specific operational recommendation.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | R04, D04 | Provider and gateway failure can coincide; fallback changes model and data boundary, and recovery is untested. |
| Security | R02, R05, D02 | Reduced logging protects content but limits diagnosis; identity, privacy and threat assessment missing. |
| Cost Optimization | R03, D03 | Shared gateway and usage controls can support allocation; token pricing, overhead and reconciliation unverified. |
| Operational Excellence | R04–R05, D02–D04 | Coordinated provider, gateway and consumer changes need runbooks, version ownership and incident routes. |
| Performance Efficiency | R01, R03, D03 | Gateway controls and provider limits affect latency and concurrency; streaming and representative load evidence missing. |

Request evidence-verifier review of each AI policy, tier, region, API version,
provider, authentication, security, availability, token and streaming behaviour
before selection. No independent review is claimed.

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence / action |
| --- | --- | --- | --- |
| Onboarding | Review provider mapping, caller access, budget, controls and telemetry. | Supply owner, classification, model/API version, demand and safety test needs; provider owner approves access. | Contract, support and data approval missing. |
| Operations | Monitor availability, errors, usage, abuse and cost; coordinate provider incidents and credential lifecycle without exposing content. | Consumers handle application and output incidents; provider owns backend health. | Signals, escalation, retention and runbooks TBD. On classic tiers, plan Azure Monitor workbooks: the built-in analytics dashboard and reports retire on 15 March 2027 (AIG-S08). |
| Change and transition | Assess provider, model, API and policy version impacts; communicate and stage change with rollback triggers. | Consumers test compatibility and safety; data owner reviews new destinations. | Migration and approval missing; where rollback cannot restore prior model behaviour, agree forward recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry and notice. | Risk owner accepts explicitly; consumers migrate. | No exception or notice period approved. |
| Offboarding | Revoke gateway and provider access, remove mappings and retire allocations after retention review. | Consumer and data owners authorise export, retention or disposal. | Evidence and runbook missing. |

## Deployment and guardrails

| Requirement | Pattern / component | Root, inputs and dependencies | Evidence / owner |
| --- | --- | --- | --- |
| R01–R05 | No AI gateway or APIM pattern/module identified. The register's Azure OpenAI path is planned, not a gateway implementation. | No runnable gateway root or Terragrunt unit identified. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md), currently scaffolding. Provider, identity, network and telemetry are external. | Region, versions, state/backend, inputs, tests and owner TBD; engineering and repository owner. |

The AI and integration register entries list GR-002/003; GR-001 applies to
workload and shared network paths in scope. The
[policy inventory](../../../infra/policy-as-code/README.md) describes partial
ACR controls; VNet GR-003 controls also exist. Neither establishes AI gateway
or APIM coverage.

| Requirement / guardrail intent | Checkov | OPA and unit tests | Azure Policy / assignment | Coverage and action |
| --- | --- | --- | --- | --- |
| R02 / GR-001: approved network paths | No gateway-specific check identified. | No gateway-specific policy or tests identified. | No gateway-specific definition or assignment evidence identified. | Network owner tests consumer and provider paths, DNS and denials. |
| R02, R05 / GR-002: encryption, TLS and identity | No gateway-specific check identified. | No gateway-specific policy or tests identified. | No gateway-specific definition or assignment evidence identified. | Security and policy owners verify each path, credentials and data handling. |
| R03 / GR-003: cost tags | No gateway-specific check identified. | No gateway-specific policy or tests identified. | No gateway-specific definition or assignment evidence identified. | FinOps and policy owners verify resource tag support and allocation; tags alone do not account for tokens. |

No gateway control test command, result, tested revision or live assignment is
available. Policy and engineering owners must coordinate implementation
through the repository owner; matching names would not prove coverage.

## Promotion gates and acceptance

Recommended gates require repository owner agreement; all remain open.

| Gate | Evidence prompt | Accountable reviewers / outcome |
| --- | --- | --- |
| Design review | Scope, requirements, provider boundary, contract and risks reviewed. | Architect and gateway owner; unverified. |
| Architecture approval | Provider terms, threat model, choices, exceptions and responsibilities separately accepted. | Architecture, security, data, engineering and operations; no acceptance. |
| Deployable | Versioned component, entrypoint, controls, tests and runbooks verified. | Engineering, security and operations; no acceptance. |
| Environment authorisation | Separate live configuration, assignments, provider connectivity and operational handover verified. | Environment, provider, security and operations owners; no authorisation. |

Architecture approval, deployability and environment deployment are distinct.

## Validation checklist

- [ ] Agree sourced requirements, criteria, provenance and service contract.
- [ ] Review provider, consumer, data and APIM ownership and trust boundaries.
- [ ] Verify threat model, all WAF pillars and product claims.
- [ ] Verify patterns, entrypoints, controls and revision-specific tests.
- [ ] Accept lifecycle, recovery, gates and environment-specific evidence.

No product tests, live Azure checks, control tests, formal review or rendered
diagrams were run. On 2026-12-08 local Markdown targets in both new designs and
their indexes were enumerated and checked against repository views and file
listings; no automated link checker or external link check was available.
Exact tested repository revision is unrecorded.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| AIG-O01 | R01–R05 | Agree consumers, provider/model contracts, service owners, baseline and targets. | Gateway and provider owners | Contract and requirements; open. |
| AIG-O02 | R01–R05, D01–D04 | Verify APIM AI feature, policy, tier, region, limits, streaming and identity support for each provider/version. | Evidence verifier and platform owner | Primary-source review and compatibility tests; open. |
| AIG-O03 | R02, R05 | Agree classification, provider terms, residency, retention, telemetry and threat model. | Data and security owners | Reviewed flows and risk acceptance; open. |
| AIG-O04 | R03–R05 | Establish accounting, controls, implementation, state, incidents and recovery. | Engineering, operations, policy and FinOps owners | Versioned tests, reconciliation and runbooks; open. |
| AIG-O05 | R01–R05 | Agree promotion gates, source of truth, shared APIM hand-offs and diagrams. | Repository owner and architect | Review records and figures; open. |

## Related artefacts and sources

- [APIM platform](../integration/azure-api-management-platform.md) and
  [Foundry platform](microsoft-foundry-platform.md): related designs, not deployments.
- [AI patterns](../../patterns/ai/README.md) and
  [integration patterns](../../patterns/integration/README.md): no gateway pattern;
  no AI gateway service guide identified.
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md);
  [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended;
  [GR-001](../../guardrails/GR-001-network-isolation.md),
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md),
  [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- [AI gateway capabilities](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities)
  and [APIM key concepts](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts):
  checked during authoring 2026-12-08; [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars), opened and checked 2026-12-08.
