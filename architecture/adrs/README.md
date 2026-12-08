# Architecture decision records

This catalogue helps platform owners prioritise decisions. The directions
below are opinionated repository defaults **recommended for discussion**, not
accepted enterprise decisions, requirements or evidence that controls exist.
They are original recommendations informed by industry practice and the linked
guidance; Microsoft does not mandate these repository choices. Consumers can
adapt them after reviewing impact and risk. Confirm requirements, constraints,
risk appetite and accountable owners before writing an ADR.

Assume a shared Azure platform serving more than one workload, with separate
platform and workload responsibilities. The actual estate, regulatory
obligations, service targets, budget and operating capacity are unverified.
Change the priority or direction if those assumptions do not hold.

## Existing records

| ADR | Status | Scope and overlap |
| --- | --- | --- |
| [ADR-0001: Hub-spoke and Private Link networking](0001-hub-spoke-private-link-networking.md) | Recommended | Reference topology, private access, DNS and network exceptions. Do not recast these as a new platform-wide decision without examining this record. |
| [ADR-0002: Immutable container promotion with Azure Container Registry](0002-immutable-container-promotion-acr.md) | Recommended | Build once, promote and deploy by digest, with controlled locking where suitable. Release lifecycle choices below must not duplicate or imply acceptance of this record. |
| [ADR-0003: Private, Entra-only Azure Database for PostgreSQL baseline](0003-private-entra-only-postgresql-baseline.md) | Recommended | Private endpoint, Microsoft Entra only, high availability, key mode and geo-redundant backup for one flexible server. |

These records describe recommended choices, even where their decision sections
use directive language. The adopting organisation decides whether to accept
them. Confirm their decision-makers and status before relying on them. The
older [ACR workload reference](../reference-architectures/containers/private-acr-image-release.md)
and [ACR pattern](../patterns/containers/private-acr.md) describe a specific
example and its backend precautions; they do not establish an enterprise
state strategy. The example root defaults to local state, while its documented
Terragrunt approach uses an operator-provided AzureRM backend. Backend access
and deployment remain subject to the evidence and gaps in those documents.

## Prioritised candidates

Priority is a suggested discussion order, not a dependency or approval gate.
The source links provide guidance or product context, not validation of the
specific default. Decision and operational roles below are suggested; named
people and authority are TBD.

1. **Landing-zone hierarchy and ownership**
   - **Default and scope:** For shared platform and workload subscriptions,
     define management and subscription boundaries around governance, billing,
     lifecycle and accountable teams, with documented placement criteria.
     This makes delegation and cost responsibility explicit.
   - **Vary:** A flatter estate may suit a small, single-owner platform;
     additional isolation can improve delegation but adds administration.
   - **Owners:** Decision: platform architecture owner. Operations: landing-zone
     platform owner.
   - **Confirm:** Who owns hierarchy and subscription vending? Which boundaries
     and exceptions are required, and who pays for shared services?
   - **Context only:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas)
     lists topics to consider; the default above is a repository recommendation.
2. **Identity and privileged access**
   - **Default and scope:** For platform administrators and workload identities,
     use individual accountability, least privilege and time-bounded privileged
     access where feasible, with tested emergency access. For workloads, prefer
     managed identities or workload identity federation where supported; verify
     support and trust configuration for each integration. This limits
     persistent credentials and supports accountability.
   - **Vary:** Where neither workload option is supported, use an approved
     alternative with access restrictions, credential rotation and monitoring.
     Standing privileged access may suit a justified operational constraint
     but increases exposure; centralised access can slow delivery.
   - **Owners:** Decision: security and identity architecture owner. Operations:
     identity platform owner.
   - **Confirm:** Who grants roles and owns emergency access? Which identities,
     federation trusts, approval paths and access-review intervals are required?
   - **Sources:** [Identity and access guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access)
     and [managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview).
3. **Policy, exceptions and control assurance**
   - **Default and scope:** For platform guardrails, use scoped baselines,
     progressive rollout, time-bound exceptions and evidence of both
     pre-deployment checks and live assignment. This makes coverage and
     change impact visible.
   - **Vary:** Manual review may suit a narrow or unsupported control but is
     less consistent; immediate broad denial can disrupt workloads.
   - **Owners:** Decision: governance and security owner. Operations: policy
     platform owner, with engineering for pre-deployment controls.
   - **Confirm:** Who owns policy scope, effects, exceptions and remediation?
     Which requirements need preventive versus detective controls?
   - **Source:** [Azure Policy overview](https://learn.microsoft.com/en-us/azure/governance/policy/overview).
4. **Terraform state and backend strategy**
   - **Default and scope:** For shared Azure examples, use an operator-provided
     existing Azure Storage backend with Microsoft Entra data-plane
     authentication. Define distinct state boundaries and keys, least-privilege
     access, locking, backup and tested recovery and migration procedures.
     This supports coordinated change and limits state exposure. This is a
     repository recommendation, not an Azure or Terraform default.
   - **Vary:** Local state may suit isolated experiments; other backends or
     authentication may suit different requirements after risk review. A
     central backend simplifies oversight but creates a shared dependency.
     The ACR-specific evidence above does not establish implementation or
     verification for other examples or an enterprise decision.
   - **Owners:** Decision: platform engineering owner. Operations: backend
     platform owner, with state consumers responsible for their deployments.
   - **Confirm:** Who provisions backends, grants access and tests restoration?
     What isolation, retention, migration and break-glass rules apply?
   - **Source:** [AzureRM backend documentation](https://developer.hashicorp.com/terraform/language/backend/azurerm);
     verify the chosen backend and operating procedures for the environment.
5. **Reliability and recovery tiers**
   - **Default and scope:** For shared platform services, define tiers with
     agreed availability and recovery objectives, dependency mapping and
     regular recovery exercises. This aligns protection with service impact.
   - **Vary:** One tier is simpler for a small estate but can over- or
     under-protect services; higher resilience costs more and adds complexity.
   - **Owners:** Decision: platform service owner with risk owner. Operations:
     service operations and recovery owners.
   - **Confirm:** Who sets and funds targets and accepts residual risk? Which
     dependency failures and exercise intervals matter?
   - **Context only:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas)
     lists topics to consider; the default above is a repository recommendation.
6. **Observability and incident ownership**
   - **Default and scope:** For platform services and their consumer
     interfaces, use a shared telemetry baseline, actionable alerts, clear
     platform-to-workload escalation and retention based on need. This supports
     a coherent response across boundaries.
   - **Vary:** Decentralised collection may fit independent teams but can
     fragment response; central collection adds cost and access concerns.
   - **Owners:** Decision: platform service owner. Operations: monitoring and
     incident response owners.
   - **Confirm:** Who owns alert routing, telemetry access and retention? What
     support hours and incident evidence are needed?
   - **Context only:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas)
     lists topics to consider; the default above is a repository recommendation.
7. **Secrets, keys and data protection**
   - **Default and scope:** For platform-managed secrets, keys and sensitive
     data, inventory and assign ownership, limit access and document rotation,
     recovery and key lifecycle before selecting service-specific controls.
     This exposes dependencies and recovery risks.
   - **Vary:** Distributed management may suit autonomous or isolated teams
     but increases drift; central management concentrates dependencies.
   - **Owners:** Decision: security and data protection owner. Operations:
     secrets and key service owner, with data owners.
   - **Confirm:** Which classifications, key-control and retention requirements
     apply? Who rotates, restores and audits secrets and keys?
   - **Source:** [Identity and access guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access)
     and [landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas).
8. **Deployment lifecycle and change control**
   - **Default and scope:** For platform infrastructure, use versioned,
     repeatable deployment through reviewed changes, with separate validation,
     environment authorisation, rollback and operational handover. This
     preserves traceability and separates design from deployment authority.
   - **Vary:** Direct changes may be necessary in an incident but risk drift;
     rigid gates can slow low-risk work. Container artifact promotion is
     already covered by recommended ADR-0002.
   - **Owners:** Decision: platform engineering and change owner. Operations:
     deployment and service operations owners.
   - **Confirm:** Who approves normal and emergency changes? What evidence,
     drift handling and rollback criteria are required?
   - **Context only:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas)
     lists topics to consider; the default above is a repository recommendation.
9. **Cost allocation and capacity governance**
   - **Default and scope:** For platform and shared services, agree ownership
     tags, budgets, cost review and capacity forecasts, including allocation
     of shared costs. This supports accountable spending and capacity planning.
   - **Vary:** Broad shared budgets are simpler for a small estate but obscure
     usage; detailed allocation adds maintenance overhead.
   - **Owners:** Decision: platform and finance owners. Operations: service
     cost and capacity owners.
   - **Confirm:** Who owns tag quality, shared-cost allocation and budget
     response? What reporting cadence and capacity thresholds are useful?
   - **Source:** [Cost optimisation guidance](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/).

## ADR lifecycle and authority

- Use an ADR when a consequential choice has material alternatives,
  cross-team impact, lasting constraints or a need for a rationale. Routine
  configuration and unmade ideas can remain in their owning documents or this
  catalogue. Use the [ADR template](0000-adr-template.md) for a real decision.
- Assign a stable numbered filename and ADR identifier only when creating an
  actual record. Use the [frontmatter schema](../../schemas/adr-frontmatter.schema.json)
  and its status values: Recommended, Accepted, Deprecated and Superseded.
  Recommended means the repository advises the choice and the adopting
  organisation has not accepted it.
  Update the date and identify decision-making roles; named people and the
  authority model are **TBD** with the repository owner.
- An accountable decision-maker, identified and authorised by the owner, must
  explicitly accept a decision; retain dated approval evidence and relevant
  security, engineering and operations input. A pull request, test pass or
  automation is not an approval. Acceptance is not implementation, live
  enforcement or operational acceptance.
- Review on a cadence agreed by the owner and when requirements, product
  behaviour, risks or dependencies materially change. Record the reviewer,
  date, evidence and next review or gap. For a replacement, create a new
  Recommended ADR referencing the old identifier via `supersedes`; only after
  authorised acceptance mark the old record Superseded and link to its
  replacement. Preserve historical rationale. Deprecate a decision only with
  authority, rationale and transition or retirement impact recorded.
- Trace sourced requirements through the ADR to the
  [reference architecture](../reference-architectures/README.md), selected
  [patterns](../patterns/README.md), applicable
  [guardrails](../guardrails/), deployment entrypoints, tests, evidence,
  owners and runbooks. Reuse stable identifiers, record revision and scope,
  and mark missing links or evidence as gaps. For each applicable guardrail,
  trace its intent to Checkov, OPA and unit tests, and Azure Policy definition
  and live assignment evidence; matching files alone prove neither coverage
  nor enforcement. Coordinate engineering and control gaps with the
  repository owner.

For method, see Microsoft's [architecture decision record guidance](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record)
and the independent [MADR method](https://adr.github.io/madr/). These inform
the approach; the repository schema and owner-agreed authority remain the
local conventions.
