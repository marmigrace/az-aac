---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# AI gateway platform on Azure API Management

This design puts one controlled gateway between your applications and the AI
models they call. The gateway is Azure API Management (APIM).
The wider design calls for identity checks, token limits, routing to reviewed models and usage records.

Use it if several teams need shared, controlled access to approved model
endpoints. The [AI gateway pattern](../../patterns/ai/gateway-standard.md)
limits requests for one application on one existing API. Token metering and
spend controls remain separate. The wider platform has no Azure test evidence.
To begin, follow [Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Offline API policy only. Azure tests NOT RUN |
| Version | 0.1 |
| Domain | AI and integration, with security, networking, governance and management dependencies |
| Owner | An AI gateway service owner is recommended. The appointment and shared APIM ownership are unverified |
| Last reviewed | 2026-12-08. Repository context and source status are in the [appendix](#appendix-sources-and-provenance) |

## Start here

Your organisation supplies these inputs. This design does not choose them.

| Input | Who supplies it |
| --- | --- |
| Consumers, models, API versions, demand and safety test needs | Consumer owners |
| Data classification, permitted processing locations and log retention | Data owner |
| Provider endpoint, access, terms and model retirement dates | Provider owner |
| Caller identity method and access rules | Identity and security owners |
| Network paths and DNS (Domain Name System) | Network owner |
| Budget, cost allocation and tag values | FinOps (cloud financial management) owner |

Work in this order. Each step depends on the ones before it.

1. Name the gateway, APIM, provider, data and security owners
   ([AIG-O01](#open-items)). Done when each role has a named person.
2. Choose a shared or isolated APIM instance, then its tier and units
   (AIG-D01, AIG-D05). Done when the choice and its reasons are recorded.
3. Choose each provider, model, API schema and deployment type. Decide on
   instant access and the version upgrade setting (AIG-D04). Done when the data
   and provider owners accept each mapping. Real data is blocked until
   [AIG-O03](#open-items) closes.
4. Choose how callers sign in and how the gateway signs in to each provider
   (AIG-D02). Done when no consumer holds a provider role or key.
5. Choose token limits, budgets and alerts (AIG-D03). No hard spend cap is
   verified ([AIG-O06](#open-items)).
6. Choose what is logged (AIG-D02). Default to operational metadata only. Done
   when the data owner has recorded the decision.
7. Prepare a separately authorised trial with synthetic data.
   1. Ask the APIM owner for an existing internal classic instance and an
      isolated API with one HTTPS POST operation and no API-level policy.
      Confirm the [APIM platform design](../integration/azure-api-management-platform.md).
   2. Block the route independently. Grant the gateway identity access to the
      approved deployment and close direct access to the provider.
   3. Inspect inherited rules and compare the [example](../../../infra/terraform/examples/ai-gateway/README.md)
      with the [AI gateway standard](../../standards/ai-gateway.md).
   4. Check the effective policy with the [runbook](../../runbooks/ai-gateway.md).
      Confirm the logging settings. Test any additional token limits and
      token metrics separately before releasing the route.
8. Run the [acceptance checks](#acceptance-checks). The trial works when every
   check passes.

Production use is blocked. All [promotion gates](#promotion-gates-and-acceptance)
and [open items](#open-items) are still open.

## Business need and platform outcome

The [program](../../../COVERAGE.md) includes an AI gateway platform (AIG-S01). This
design recommends a reusable interface and operational control boundary between
authorised AI consumers and model providers.

Microsoft describes AI gateway capabilities in APIM (AIG-S03). **AI gateway is
APIM capabilities, not a separately deployed Azure service.** Features vary and
must be checked.

The [APIM platform design](../integration/azure-api-management-platform.md) owns
the general gateway foundation. This design adds AI-specific provider, usage,
data-handling and assurance boundaries. Sharing an APIM deployment is an option.
It is not an existing or mandated arrangement.

The sponsor, estate, measurable outcome and requirements baseline are
unverified.

## Applicability and boundaries

Consider this design for teams that need controlled access to approved model
endpoints through a common gateway interface. It is not:

- a model host or application
- prompt design or agent orchestration
- a safety certification
- a substitute for provider and consumer responsibilities

The [Foundry platform design](microsoft-foundry-platform.md) describes a
separate possible backend. No provider has been chosen.

| Role | Owns |
| --- | --- |
| Consumers | Prompts, output use, application safety evaluation and business outcomes |
| Provider owners | Model endpoint and service terms |
| Gateway operators | Agreed control configuration and operational telemetry, subject to confirmed feature support |

This design assumes that others supply identity, DNS, connectivity, monitoring,
data governance and provider access. Their ownership and compatibility are
unverified.

These can materially change the design and need owner decisions: provider
contract, API version, region, classification, residency, retention, streaming,
token accounting and failure behaviour. No estate, target or deployment is
known.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised application teams call a versioned gateway-facing model API. Operators manage provider mappings and controls. Protocol, API schema, streaming and error contracts are to be decided (TBD). | Gateway, provider and consumer owners. Agreement missing. |
| Variants and prerequisites | One provider or several assessed providers, on a shared or isolated APIM deployment. Each consumer supplies owner, data classification, traffic, budget and model needs. Support, parity and compatibility are unverified. | Platform, data and provider owners. No supported variant agreed. |
| Service expectations | Availability, latency, throughput, token budget, support, retention, recovery time objective (RTO) and recovery point objective (RPO) are TBD. There is no service commitment. | Service owner. Agreement missing. |
| Ownership and boundaries | The APIM owner operates the foundation. The AI gateway owner recommends AI controls and provider configuration. Consumers and providers own their data and services. Hand-offs and escalation are TBD. | Recommended roles, not assigned or accepted. |

## Requirements and traceability

These local requirements are design needs derived from the program. They are not
independently approved organisational obligations. Source IDs (`AIG-S`) are
listed in the [appendix](#appendix-sources-and-provenance). `GR` means an
architecture guardrail in this repository.

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| AIG-R01 | Offer versioned AI consumer and provider interfaces (AIG-S01, AIG-S03, AIG-S04) | Schema, models, provider and compatibility criteria TBD | AIG-D01. [One model route](../../patterns/ai/gateway-standard.md) | Contract and provider interoperability tests missing. Gateway owner. |
| AIG-R02 | Bound access, network paths and data exposure (AIG-S02) | GR-001 and GR-002 by scope. Identity, data and transport criteria TBD | AIG-D02. [Caller and backend checks](../../runbooks/ai-gateway.md#verify-identity-and-routing) | Allowed and denied access, data-flow and TLS (Transport Layer Security) tests missing. Security and data owners. |
| AIG-R03 | Govern demand, token usage and cost (AIG-S01, AIG-S02) | Budgets, attribution, enforcement and GR-003 values TBD | AIG-D03, AIG-D05. [Request limits](../../patterns/ai/gateway-standard.md) for one application | Token accounting, load and billing reconciliation missing. FinOps owner. |
| AIG-R04 | Manage provider failure, recovery and change (AIG-S01) | Service level objective (SLO), RTO, RPO, failover and compatibility criteria TBD | AIG-D04. [Rollback](../../runbooks/ai-gateway.md#rollback) for one route | Provider failure, rollback and recovery exercises missing. Operations owner. |
| AIG-R05 | Monitor AI-specific controls without uncontrolled content disclosure (AIG-S01, AIG-S02) | Signal coverage, classification, retention and response TBD | AIG-D02, AIG-D03. [Usage and error checks](../../runbooks/ai-gateway.md#check-usage-and-failures) | Log inspection and incident tests missing. Security and operations owners. |

## Platform architecture

### Topology and flows

This logical view shows the recommended request path. It does not show a
deployed system, a region or network placement. Guidance, 2026-12-12,
owner unassigned. Editable source:
[azure-ai-gateway-platform-logical.mmd](../../diagrams/azure-ai-gateway-platform-logical.mmd).

```mermaid
flowchart LR
    accTitle: AI gateway request and response flows
    accDescr: Consumer requests pass through APIM to a provider, and responses return through APIM. Identity, operator configuration and telemetry are separate.
    consumer["Consumer application (external)"]
    operator["Gateway operator"]
    identity["Enterprise identity (external)"]
    subgraph apim["API Management: gateway boundary"]
        profile["AI control profile (recommended)"]
    end
    provider["Model provider endpoint (separately owned)"]
    monitor["Enterprise monitoring (external)"]

    consumer -->|"1. Model request"| profile
    consumer -->|"Request token"| identity
    profile -->|"2. Call as gateway identity"| provider
    provider -->|"3. Model response"| profile
    profile -->|"4. Model response"| consumer
    operator -->|"Configure routing"| profile
    profile -->|"Permitted signals only"| monitor
```

1. A consumer sends a model request across the gateway ingress and
   authorisation boundary.
2. The AI control profile checks access, usage and routing rules. It then calls
   the provider over a separately authorised connection.
3. The response returns through the gateway to the consumer. Test that the
   consumer cannot bypass the gateway and call the provider directly.

Operators change provider mappings and controls across the management boundary.
Only permitted operational signals cross to monitoring. Control execution,
supported policies, streaming behaviour and provider integration are
unverified. Nothing here says these features are configured or available
everywhere.

See the focused deployment paths below. Full data classification, actual
visual inspection and configuration evidence remain open ([AIG-O05](#open-items)).

### Deployment paths

This view shows a candidate private ingress and approved provider route, separate from administrative changes and operational metering. Network support is tier- and provider-specific.

![AI gateway paths for private ingress, provider routing, optional fallback and usage reporting. Tier and provider support remain unverified.](../../diagrams/azure-ai-gateway-platform-deployment.drawio.svg)

Authenticate the consumer and derive its counter key at the gateway. Provider-side permissions and network rules deny bypass. Do not silently substitute a model or fall back to a different data boundary. Provider usage remains the billing reference.

[Editable Draw.io source](../../diagrams/azure-ai-gateway-platform-deployment.drawio). This is guidance,
not evidence of deployment. Actual visual inspection and configuration
validation remain open.

### Components, standards and interfaces

| Building block | Role and requirements | Interface and dependency | Owner and evidence |
| --- | --- | --- | --- |
| APIM foundation | General gateway, management and network controls (AIG-R01 to AIG-R05) | [APIM design](../integration/azure-api-management-platform.md). Version and deployment choice TBD | APIM owner supplies the existing service and verifies the target scope. |
| AI control profile | Recommended model API exposure, provider mapping, usage controls and telemetry (AIG-R01 to AIG-R05) | Policy support, execution order, scope and versions need verification | AI gateway owner. AIG-S03 describes the capabilities, not a tested configuration. |
| Model provider | External inference endpoint and account (AIG-R01 to AIG-R04) | Provider API, model and version, credentials, region and terms. Compatibility TBD | Provider and data owners. |
| Identity, network and monitoring | Authorise paths and operate the service (AIG-R02 to AIG-R05) | Enterprise identity, DNS, certificates, logging and incident interfaces | Enterprise owners. Support and integration missing. |

[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) requires approved
encrypted transport and prefers managed identity where supported.
[GR-001](../../standards/all-resources/GR-001-network-isolation.md) supplies conditional
private-access defaults. Verify support separately for the consumer-to-gateway
and gateway-to-provider paths.

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | The enterprise owner supplies placement and scopes. APIM and AI owners agree shared failure and administration boundaries. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) runs a documented networking subset. It does not compose the AI gateway. |
| Identity | The identity owner supplies the identity lifecycle. Gateway and provider owners authorise identities separately. | Caller and backend identity methods and permission scopes unverified. |
| Networking | The network owner supplies approved routes and DNS for each direction. The provider owner validates the destination. | Private and public support, egress and tier constraints unverified. |
| Governance | Data and governance owners agree classification, provider terms, region, exceptions and tags. | Residency, retention and assignment unverified. |
| Monitoring | The monitoring owner provides approved collection and incident routing. The gateway owner minimises content and investigates abuse. | Signal contents, retention and access missing. |

## Technical design and decisions

All decisions are recommendations. None is accepted.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| AIG-D01: gateway shape | AIG-R01, AIG-R04 | Treat AI as an APIM control profile with explicit provider and version contracts. Sharing a foundation reduces duplication but couples change and failure domains. | Recommended. APIM and AI owners unassigned. AIG-S03. |
| AIG-D02: access and data | AIG-R02, AIG-R05 | Separate caller, administrator and provider permissions. Make the gateway the only path to each provider it serves. Protect transport and minimise request and response content in logs. Review data transfers and provider terms before use. Privacy controls can reduce diagnostic detail. | Recommended. Security and data owners. |
| AIG-D03: usage and cost | AIG-R03, AIG-R05 | Assess per-consumer admission, token usage and cost attribution, with alerts and budgets. Verify how each policy behaves instead of assuming hard caps or billing equivalence. Limits can reject legitimate demand. | Recommended. Gateway and FinOps owners. |
| AIG-D04: routing and failure | AIG-R01, AIG-R04 | Default to explicit provider and model mapping with a documented failure response. Assess fallback only after compatibility, privacy and residency review. Avoid silent substitution. Resilience may cost more and alter responses. | Recommended. Provider and operations owners. |
| AIG-D05: tier and capacity | AIG-R01 to AIG-R04 | Choose APIM tier, units and gateway topology before onboarding any consumer. The tier limits which controls and network options exist. A larger tier or more gateways can cost more. | Recommended. APIM, gateway and FinOps owners. |

### Close direct access to providers

Usage limits, routing rules, logging rules and cost attribution only work if the
gateway is the only path. A consumer with a provider key, role or network route
can bypass all of them. For each provider served by the gateway:

- Allow only the gateway identity to call the model. Consumers hold no provider
  role or key.
- Use managed identity from the gateway to the provider where supported. For
  models in Microsoft Foundry, APIM can authenticate this way (AIG-S11). Grant
  only the role it needs.
- Disable key authentication where supported. For Foundry resources, set
  `disableLocalAuth` to `true` or use Azure Policy (AIG-S10). Old keys can keep
  working for up to several hours after the change.
- Limit provider network access to the gateway path where the provider supports
  it.
- Where managed identity is not supported, keep the provider key in an approved
  secret store such as Key Vault. The gateway can read it through a named value
  that references the vault (AIG-S11). Restrict who can read it, rotate and
  monitor it, and never put it in policy text or logs
  ([GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md)).
- Record a gap, with an accountable owner, where a provider cannot do one of
  these.

Test that a direct call fails ([acceptance checks](#acceptance-checks)).
Include alternate project and provider endpoints, instant model names, Auto,
and unapproved header-selected guardrails. Restrict routes and forwarded
headers to the reviewed API contract. A gateway policy only governs traffic
that actually traverses that policy. Keep the provider-side controls in the
[Foundry design](microsoft-foundry-platform.md) and the delegated-user access
contract in the [Search design](azure-ai-search-platform.md).
Approved direct access is an exception, recorded as described below.

### AI-specific controls

These are control design candidates. They do not claim that a particular APIM
policy or tier implements them.

| Control boundary | Recommended operating control and verification |
| --- | --- |
| Provider and model routing | Allow only reviewed destinations and API versions. Test unsupported versions, provider errors, timeouts and any fallback before enabling it. Check data transfer and model equivalence separately. |
| Token and request usage | Set up per-consumer attribution and a budget response. Compare gateway measurements with provider records. Test concurrent requests, estimated against actual usage, and streaming before relying on any limit. |
| Content and telemetry | Default to minimal operational metadata, not prompt or response capture. The data owner must approve any content logging, access, retention and deletion. Check failure paths and debugging as well as normal operation. |
| Caching and safety | Treat caching as optional until tenant isolation, authorisation context, model and version, semantic equivalence, staleness and data retention are assessed. Test that a consumer cannot receive another consumer's cached content. Content filtering or safety integration needs separate support and effectiveness evidence. Consumers remain accountable for safe use. |

### Documented behaviour that limits these controls

**Token limits (AIG-S05).**

- Each regional or workspace gateway tracks its own `llm-token-limit` counter.
  A consumer that can reach several gateways can use an allowance at each.
- Within one gateway, scopes that share a `counter-key` share a counter. Use
  different keys for independent limits. On v2 tiers, keep `tokens-per-minute`
  consistent wherever the same key applies.
- Streaming estimates both prompt and completion tokens, even when
  `estimate-prompt-tokens` is false. Compare streamed requests with provider
  usage records before using gateway totals to allocate costs.
- Concurrent calls can temporarily exceed the limit. The count includes input
  and output tokens. Estimation can overcount image inputs. Fixed quota windows
  start on the corresponding UTC boundary. The remaining-quota value can be
  missing or optimistic. A rate breach returns 429, a quota breach returns 403
  (AIG-S05).
- Derive the counter key from a trusted, authenticated consumer identity or
  subscription, not a caller-selected header. Test shared keys, distinct keys,
  spoofed attribution and concurrent requests across each reachable gateway.
- The policy page does not list the Consumption tier as applicable.
- The policy works with these API schemas: OpenAI Chat Completions or Responses,
  Anthropic Messages and Google Vertex AI. Anthropic Messages is currently
  supported only in APIM v2 tiers.

Do not treat the policy as a spend cap. This design has not verified any control
that caps spend. Use budgets and alerts, reconcile against provider billing, and
see [AIG-O06](#open-items).

**Where prompts are processed (AIG-S06, AIG-S09).**

- The deployment type, not the region alone, decides where prompts are
  processed. Data at rest stays in the geography. Global types may process in
  any Azure region.
- The data owner must choose the permitted types before a provider mapping is
  approved. Restrict the others with Azure Policy.
- A deployment type policy does not cover instant access (preview). Instant
  access calls a model by name with no deployment and draws on global quota.
  Microsoft recommends a deployment where you need data residency.
- Where processing location matters, turn instant access off. Administrators can
  do this for a subscription through Azure Policy.
- During preview, instant access needs a project in West US 3. The `Auto` model
  router option without a deployment works in every model router region.

**Model retirement (AIG-S07).**

- Retired models return `410 Gone`.
- Microsoft automatically upgrades Global Standard, Data Zone Standard and
  Standard deployments at retirement. An explicit gateway mapping (AIG-D04)
  cannot by itself prevent substitution.
- Provisioned deployments are not upgraded. Provisioned and Batch deployments
  need manual migration.
- Preview model deployments are upgraded or terminated. Do not use preview
  models in production.

For each standard deployment, set `versionUpgradeOption` through the REST API,
Azure PowerShell or the Foundry portal. The provider and operations owners
choose the value.

| Value | Effect | When to pick it |
| --- | --- | --- |
| `NoAutoUpgrade` | Never upgrades. The deployment stops working at retirement. | A silent model change is unacceptable, and a named owner will migrate before retirement. Otherwise you cause an outage. |
| `OnceCurrentVersionExpired` | Upgrades only at retirement. | Staying available matters more than a model change at a known date. Test the replacement first. |
| `OnceNewDefaultVersionAvailable` | Upgrades when a new default version is set. | Not recommended for gateway mappings, because it conflicts with AIG-D04. |

Record retirement dates in the service contract.

### Choose the APIM tier

Check every control and network path against the tier before you choose it.

- The token limit policy page does not list Consumption (AIG-S05).
- Anthropic Messages needs a v2 tier (AIG-S05).
- Microsoft describes classic Premium for private backends and multi-region
  deployments. Standard v2 and Premium v2 support virtual network integration.
  Premium v2 also supports virtual network injection (AIG-S12).
- Built-in analytics dashboards on classic tiers are retiring (see
  [operations](#operating-model-and-consumer-lifecycle)).

| Cost driver | Billed while idle? |
| --- | --- |
| APIM tier and units, including extra regional gateways | Consumption bills per execution (AIG-S12). Check pricing for other tiers. |
| Model tokens on standard deployments | Pay-per-token (AIG-S06). |
| Provisioned throughput units | Reserved capacity (AIG-S06). Expect a charge while idle and confirm pricing. |
| Fallback deployment or second provider | Depends on its billing type. |
| External cache for semantic caching (optional) | Not verified here. |
| Log ingestion and retention | Not verified here. |
| Private networking | Not verified here. |

### Failure behaviour

These responses are design recommendations. None is tested. The operations owner
agrees them and names one layer, gateway or consumer, that retries. Retries in
both layers multiply load and token spend.

| Failure | Recommended response |
| --- | --- |
| Provider throttles the request | Honour `Retry-After`. The retrying layer uses a fixed maximum number of attempts. APIM backend circuit breakers can use `Retry-After` (AIG-S03). |
| Request times out | Set a timeout. Return a documented error. Retry only within the limit, because the provider may already have used tokens. |
| Provider is down | Return the documented error. Use a fallback only if it passed review (AIG-D04). |
| Stream stops part way | Tell the consumer the answer is incomplete. Do not retry automatically or join two answers. |
| Gateway is down | Consumers follow their own degraded mode. Do not open direct provider access as an unreviewed workaround. |
| Bad mapping or policy change | Redeploy the last good version from version control, then rerun the acceptance checks. |

Keep provider mappings and AI policies in version control. Use that copy to
restore them after a bad change or gateway loss. RTO and RPO are TBD.

### Decision records and exceptions

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), an
architecture decision record (ADR), is Recommended. It does not establish
service support. Major provider, isolation and failover decisions may need an ADR
in the [catalogue](../../standards/decisions/README.md).

Each exception needs scope, risk, compensating controls, approver, review or
expiry date and dated approval. None is evidenced.

### Alternatives and variants

| Alternative | Related IDs | Fit and trade-off |
| --- | --- | --- |
| Shared APIM with AI profile | AIG-R01 to AIG-R05, AIG-D01 to AIG-D03 | Common governance. Contention, policy scope and shared failure risks need tests. |
| Isolated APIM for AI | AIG-R02 to AIG-R05, AIG-D01 | Candidate for distinct data, administration or capacity boundaries. Duplicates operating and capacity costs. Not selected. |
| One provider, explicit failure | AIG-R01, AIG-R04, AIG-D04 | Simpler contracts and data boundary. A provider outage directly affects consumers. |
| Several providers with fallback | AIG-R01 to AIG-R04, AIG-D04 | Candidate for resilience. Model behaviour, API compatibility, cost and data transfer can differ. Feature and policy support unverified. |
| Direct provider access | AIG-R01 to AIG-R05, AIG-D01 | Avoids depending on the gateway. The consumer must provide equivalent governance and accept split control and telemetry, after review. |
| AI gateway in Microsoft Foundry (preview) | AIG-D01, AIG-D03 | Token quotas and rate limits are configured in Foundry, on a new or existing APIM instance (AIG-S03). Not selected. The gateway owner decides whether Foundry-side configuration is permitted. |
| Unified model API (preview) | AIG-D01, AIG-D04 | One OpenAI-compatible endpoint over several backends, with format translation (AIG-S03). Not selected. |

## Security and threat model

The assets are prompts, outputs, provider credentials, model mappings,
configuration, usage records and logs. Trust boundaries are consumer to APIM,
APIM to provider, administration and telemetry.

A formal threat model and risk acceptance are missing. The security owner leads
this work with data, provider and consumer owners. No gateway control is assumed
to make model outputs safe.

| Risk ID | Requirement and guardrail | Recommended mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| AIG-T01: unauthorised model access, gateway bypass or credential misuse | AIG-R02. GR-001, GR-002 | Separate scoped caller and provider identities. [Close direct access](#close-direct-access-to-providers). Store and rotate any provider key. Security and provider owners. | Allowed, denied, direct-call and rotation tests missing. | Misconfiguration or compromised identity. Acceptance unverified. |
| AIG-T02: prompt, output or telemetry crosses an unauthorised data boundary | AIG-R02, AIG-R05. GR-002 | Classify data, collect minimal content, restrict log access, and review provider terms, retention and region. Data owner. | Flow, log and provider terms review missing. | Exposure and residency risk unaccepted. |
| AIG-T03: usage abuse, quota exhaustion or wrong token accounting | AIG-R03 to AIG-R05. No specific guardrail identified | Assess admission, quotas and alerts. Reconcile gateway usage with provider billing. Gateway and FinOps owners. | Concurrent and streaming limit tests and usage reconciliation missing. | Limits may not be exact or available. Financial risk unaccepted. |
| AIG-T04: unsafe output, prompt injection or unapproved provider fallback | AIG-R01, AIG-R02, AIG-R04. No specific guardrail identified | The consumer evaluates model safety and tool permissions. Provider changes need data and security review. | Adversarial evaluation and failure tests missing. | The gateway alone cannot establish output safety. Acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Fit, dependencies and gap |
| --- | --- | --- |
| AIG-R01 to AIG-R05 | [API policy](../../patterns/ai/gateway-standard.md) in the [AI pattern index](../../patterns/ai/README.md) | One approved client and one Azure OpenAI deployment. Requires a managed identity, private backend path and external telemetry. |
| AIG-R01 to AIG-R05 | [Integration pattern index](../../patterns/integration/README.md) and [API Management standard](../../standards/api-management.md) | The APIM owner provides the service ID and isolated API. Verify the tier, network controls and policy inheritance separately. |

## Well-Architected Framework and evidence

This applies the Azure Well-Architected Framework (WAF) as a platform lens, not
a certification. The [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
were checked on 2026-12-08. They do not verify any specific recommendation here.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | AIG-R04, AIG-D04 | Provider and gateway failures can coincide. Fallback changes model and data boundary. Recovery is untested. |
| Security | AIG-R02, AIG-R05, AIG-D02 | Less logging protects content but limits diagnosis. Identity, privacy and threat assessment missing. |
| Cost Optimization | AIG-R03, AIG-D03, AIG-D05 | A shared gateway and usage controls can support allocation. Token pricing, overhead and reconciliation unverified. |
| Operational Excellence | AIG-R04, AIG-R05, AIG-D02 to AIG-D04 | Coordinated provider, gateway and consumer changes need runbooks, version ownership and incident routes. |
| Performance Efficiency | AIG-R01, AIG-R03, AIG-D03, AIG-D05 | Gateway controls and provider limits affect latency and concurrency. Streaming and representative load evidence missing. |

Before selecting, ask an evidence verifier to review each AI policy, tier,
region, API version and provider. Include authentication, security,
availability, token and streaming behaviour. No independent review is claimed.

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Review provider mapping, caller access, budget, controls and telemetry. | Supply owner, classification, model and API version, demand and safety test needs. The provider owner approves access. | Contract, support and data approval missing. |
| Operations | Monitor availability, errors, usage, abuse and cost. Coordinate provider incidents and credential lifecycle without exposing content. | Consumers handle application and output incidents. The provider owns backend health. | Use the [runbook](../../runbooks/ai-gateway.md). Agree signals, escalation and retention. On classic tiers, plan Azure Monitor workbooks. The built-in analytics dashboard and reports retire on 15 March 2027 (AIG-S08). |
| Change and transition | Assess provider, model, API and policy version impacts. Communicate and stage change with rollback triggers. | Consumers test compatibility and safety. The data owner reviews new destinations. | Migration and approval missing. Where rollback cannot restore earlier model behaviour, agree forward recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review or expiry date and notice. | The risk owner accepts explicitly. Consumers migrate. | No exception or notice period approved. |
| Offboarding | Revoke gateway and provider access, remove mappings and retire allocations after retention review. | Consumer and data owners authorise export, retention or disposal. | Follow the [policy rollback procedure](../../runbooks/ai-gateway.md#rollback) under an independent access block. Full offboarding evidence remains open. |

## Deployment and guardrails

| Requirement | Pattern or component | Root, inputs and dependencies | Evidence and owner |
| --- | --- | --- | --- |
| AIG-R01 to AIG-R05 | [API policy module](../../../infra/terraform/modules/ai/ai-gateway/README.md) on an existing service | The [example](../../../infra/terraform/examples/ai-gateway/README.md) takes the parent ID, API name, caller, model route and request limits. The owners supply the identity, private paths and telemetry. | Engineering reviews the [mock plans](../../../infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl) and [XML tests](../../../infra/terraform/modules/ai/ai-gateway/tests/check_policy.py). Effective policy and runtime behaviour remain unverified. |

Use a separate state key for the child policy. Cross-domain composition belongs in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md).
The [policy inventory](../../../infra/policy-as-code/README.md) and the
[guardrail register](../../standards/all-resources/coverage.yaml) distinguish
service checks from the API policy itself.

| Requirement and guardrail intent | Checkov | Open Policy Agent (OPA) and unit tests | Azure Policy and assignment | Coverage and action |
| --- | --- | --- | --- | --- |
| AIG-R02, GR-001: approved network paths | No gateway-specific check identified. | No gateway-specific policy or tests identified. | No gateway-specific definition or assignment evidence identified. | Network owner tests consumer and provider paths, DNS and denials. |
| AIG-R02, AIG-R05, GR-002: encryption, TLS and identity | No gateway-specific check identified. | No gateway-specific policy or tests identified. | No gateway-specific definition or assignment evidence identified. | Security and policy owners verify each path, credentials and data handling. |
| AIG-R03, GR-003: cost tags | No gateway-specific check identified. | No gateway-specific policy or tests identified. | No gateway-specific definition or assignment evidence identified. | FinOps and policy owners verify tag support and allocation. Tags alone do not account for tokens. |

The offline tests cover the child policy only. The gateway and security owners
must verify the inherited rules, role scope, denied requests and all log destinations.
No live assignment or gateway enforcement evidence is available.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) and the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| AIG-R02, AIG-T01 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) and [GR-005](../../standards/all-resources/GR-005-least-privilege.md), AIG-STD-001–003/008 | Verify inherited APIM policy, backend grants and direct-provider denial. Child XML alone cannot close bypass. |
| AIG-R02/05, AIG-T02 | [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md), [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) and [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md), AIG-STD-003/004/007 | Inspect credentials, all log destinations, classification, retention and model processing locations. |
| AIG-R01/04/05, AIG-T04 | [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md), AIG-STD-005/006/009/010 | Review supported policies, approved models and exact change. Verify effective routing, override denial and drift. |
| AIG-R04 | [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), AIG-STD-006 | Rehearse policy/mapping recovery. [Offline evidence](../../../docs/architecture/connectivity-desktop-ai/validation.md) and [source review](../../../docs/architecture/connectivity-desktop-ai/evidence-review.md) do not prove runtime enforcement. |

## Promotion gates and acceptance

These recommended gates need repository owner agreement. All remain open.

| Gate | Evidence prompt | Accountable reviewers and outcome |
| --- | --- | --- |
| Design review | Scope, requirements, provider boundary, contract and risks reviewed. | Architect and gateway owner. Unverified. |
| Architecture approval | Provider terms, threat model, choices, exceptions and responsibilities separately accepted. | Architecture, security, data, engineering and operations. No acceptance. |
| Deployable | Versioned component, entrypoint, controls, tests and runbooks verified. | Engineering, security and operations. No acceptance. |
| Environment authorisation | Live configuration, assignments, provider connectivity and operational handover verified separately. | Environment, provider, security and operations owners. No authorisation. |

Architecture approval, deployability and environment deployment are distinct.

## Validation checklist

### Acceptance checks

Run these checks in each authorised environment. Record a gap for each missing control.
The single-API example counts requests. It cannot satisfy the token limit or token usage
checks on its own. Verify those separately before accepting the wider design.

- [ ] An authorised caller gets a model response through the gateway.
- [ ] A call with no credential, or an unauthorised one, is rejected.
- [ ] A direct call to the provider fails with a consumer identity, with an old
  key and from a consumer network. Record a gap where one cannot be blocked.
- [ ] A request for an unreviewed model or destination is rejected.
- [ ] After a caller passes the token rate limit, a later call returns `429`.
  After it passes a token quota, a later call returns `403` (AIG-S05).
- [ ] Token usage appears against the calling consumer.
- [ ] No prompt or response content appears in logs, including after an error,
  unless the data owner approved it.
- [ ] A rotated provider key works and the old one fails, where keys are used.

### Design and evidence checks

- [ ] Agree sourced requirements, criteria, provenance and service contract.
- [ ] Review provider, consumer, data and APIM ownership and trust boundaries.
- [ ] Verify the threat model, all WAF pillars and product claims.
- [ ] Verify patterns, entrypoints, controls and revision-specific tests.
- [ ] Accept lifecycle, recovery, gates and environment-specific evidence.

The logical view was rendered for review. Runtime controls and model calls still need deployment evidence.

## Open items

| ID | Related IDs | Gap and action | Owner | Evidence and status |
| --- | --- | --- | --- | --- |
| AIG-O01 | AIG-R01 to AIG-R05 | Agree consumers, provider and model contracts, service owners, baseline and targets. | Gateway and provider owners | Contract and requirements. Open. |
| AIG-O02 | AIG-R01 to AIG-R05, AIG-D01 to AIG-D05 | Verify APIM AI feature, policy, tier, region, limits, streaming and identity support for each provider and version. | Evidence verifier and platform owner | Primary-source review and compatibility tests. Open. |
| AIG-O03 | AIG-R02, AIG-R05 | Agree classification, provider terms, residency, retention, telemetry and threat model. | Data and security owners | Reviewed flows and risk acceptance. Open. |
| AIG-O04 | AIG-R03 to AIG-R05 | Establish accounting, controls, implementation, state, incidents and recovery. | Engineering, operations, policy and FinOps owners | Versioned tests, reconciliation and runbooks. Open. |
| AIG-O05 | AIG-R01 to AIG-R05 | Agree promotion gates, source of truth and shared APIM hand-offs. Add context and data classification views and rendered diagrams, following the [diagram standard](../../diagrams/README.md). | Repository owner and architect | Review records and figures. Open. |
| AIG-O06 | AIG-R03, AIG-D03 | No control that caps spend is verified. Find one or accept the financial risk. | FinOps and gateway owners | Source and test, or recorded risk acceptance. Open. |

## Related artefacts and sources

- [APIM platform](../integration/azure-api-management-platform.md) and
  [Foundry platform](microsoft-foundry-platform.md): related designs, not
  deployments.
- [AI patterns](../../patterns/ai/README.md) and
  [integration patterns](../../patterns/integration/README.md).
  The [gateway runbook](../../runbooks/ai-gateway.md) covers the isolated API policy.
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md).
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), Recommended.
- [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).

## Appendix: sources and provenance

All checks below are dated 2026-12-08. They confirm documented behaviour only,
not security, availability or a working configuration.

| Source ID | Source | What it was checked for |
| --- | --- | --- |
| AIG-S01 | [Program](../../../COVERAGE.md), agreed for delivery 2026-12-08, and task request | Scope only. Approval record and versioned service requirements not supplied. |
| AIG-S02 | GR-001, GR-002 and GR-003 | Repository files read. |
| AIG-S03 | [AI gateway capabilities](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities) | AI gateway as APIM capabilities, feature variation, circuit breaker and preview options. |
| AIG-S04 | [APIM platform design](../integration/azure-api-management-platform.md), [AI pattern index](../../patterns/ai/README.md) and ADR-0001 | Related design and repository index. |
| AIG-S05 | [LLM (large language model) token limit policy](https://learn.microsoft.com/en-us/azure/api-management/llm-token-limit-policy) | Counter scope, concurrency overshoot, applicable tiers, API schemas and response codes. |
| AIG-S06 | [Model deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) | Processing location, billing type and restriction with Azure Policy. |
| AIG-S07 | [Model retirements](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) | Retired model errors, upgrades at retirement and `versionUpgradeOption`. |
| AIG-S08 | [Analytics dashboard retirement](https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/analytics-dashboard-retirement-march-2027) | Retirement on 15 March 2027 for classic tiers. |
| AIG-S09 | [Instant access to models (preview)](https://learn.microsoft.com/en-us/azure/foundry/concepts/instant-models) | Calls without a deployment, global quota, residency advice, regions and turning it off. |
| AIG-S10 | [Disable local authentication](https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth) | Turning off keys and the delay before it takes effect. |
| AIG-S11 | [Authenticate to LLM APIs](https://learn.microsoft.com/en-us/azure/api-management/api-management-authenticate-authorize-ai-apis) | Managed identity and key vault reference options. |
| AIG-S12 | [APIM key concepts](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts) | Tier groups, network options and Consumption billing. |

| Artefact or record | Revision and source of truth | Related IDs and action |
| --- | --- | --- |
| AIG-R01 to AIG-R05, AIG-D01 to AIG-D05 | This design v0.1, local recommendations only | Gateway owner to agree requirements and decisions. |
| APIM foundation and ADR-0001 | AIG-S04: APIM design v0.1. ADR Recommended, repository revision unrecorded | AIG-R01 to AIG-R05. Both platform owners resolve control ownership. |
| GR-001 to GR-003 and patterns | AIG-S02 guardrail files, AIG-S04 pattern index. See the [AI gateway standard](../../standards/ai-gateway.md) | AIG-R02, AIG-R03. Policy and engineering owners establish coverage. |
| Deployment, tests and evidence | [Policy example](../../../infra/terraform/examples/ai-gateway/README.md) and [offline checks](../../../docs/architecture/connectivity-desktop-ai/validation.md). Azure tests NOT RUN | AIG-R01 to AIG-R05. Engineering and operations to supply versioned evidence. |

The [requirement trace](../../../docs/architecture/connectivity-desktop-ai/requirements.md#ai-gateway)
links the service standard to the policy checks and operating procedures.
Record the exact configuration and test revision for each authorised trial.
