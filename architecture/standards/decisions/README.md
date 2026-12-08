# Architecture decision records

An architecture decision record (ADR) says why one option was chosen over other
real options. Each record holds one decision: context, options, decision and
consequences.

An ADR is not a list of settings. What each resource must have lives in the
[resource standards](../README.md).

## When to write one

Write an ADR when a choice has real alternatives and at least one of these:

- it affects structure or a key quality, such as security or reliability
- it is hard to reverse
- it affects several teams or sets a lasting constraint
- people will need the reason later

Routine configuration stays in its standard or owning document. Ideas not yet
decided stay in the candidate list below. Start from the
[ADR template](0000-adr-template.md).

## Existing records

These are repository recommendations, even where they use directive wording.
They are not accepted decisions or evidence that controls exist. Microsoft does
not mandate them. The adopting organisation decides whether to accept or adapt
them. Confirm decision-makers and status before you rely on them.

| ADR | Status | Decision |
| --- | --- | --- |
| [ADR-0001: Hub-spoke and Private Link networking](0001-hub-spoke-private-link-networking.md) | Recommended | Hub-spoke topology, with private endpoints, private DNS and recorded exceptions. Examine it before you propose a new platform-wide network decision. |
| [ADR-0002: Immutable container promotion with Azure Container Registry](0002-immutable-container-promotion-acr.md) | Recommended | Build once, then promote and deploy by digest, with locks where suitable. Do not duplicate it in release lifecycle choices. |
| [ADR-0003: Private, Entra-only Azure Database for PostgreSQL baseline](0003-private-entra-only-postgresql-baseline.md) | Recommended | Private endpoint and Microsoft Entra authentication only for a flexible server. |

The [ACR workload reference](../../reference-architectures/containers/private-acr-image-release.md)
and [ACR pattern](../../patterns/containers/private-acr.md) describe one example and
its Terraform backend precautions. They do not set an enterprise state strategy.
The example root uses local state by default. Its documented Terragrunt approach
uses an AzureRM backend that the operator provides. Backend access and
deployment remain subject to the evidence and gaps in those documents.

## Candidate decisions

None of these is decided. The order is a suggested discussion order, not a
dependency or approval gate. They assume a shared Azure platform for several
workloads, with separate platform and workload responsibilities. The estate,
regulations, service targets, budget and operating capacity are unverified.
Change the order or direction if the assumptions do not hold.

Before you write one, confirm requirements, constraints, risk appetite and
owners. The owner roles are suggestions, and named people are to be decided
(TBD). The links give context. They do not validate the suggested default.

### 1. Landing-zone hierarchy and ownership

- **Default:** Set management group and subscription boundaries by governance,
  billing, lifecycle and accountable team, with placement criteria.
- **Vary:** A small, single-owner platform can be flatter. More isolation helps
  delegation but adds administration.
- **Owners:** Platform architecture decides. Landing-zone platform operates.
- **Confirm:** Who owns the hierarchy and subscription vending? Which boundaries
  and exceptions are required? Who pays for shared services?
- **Context:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas).

### 2. Identity and privileged access

- **Default:** Individual accountability, least privilege, time-bound privileged
  access where feasible and tested emergency access. For workloads, prefer
  managed identities or workload identity federation, after checking support and
  trust configuration.
- **Vary:** If neither is supported, use an approved alternative with access
  limits, credential rotation and monitoring. Standing access increases
  exposure. Central access can slow delivery.
- **Owners:** Security and identity architecture decides. Identity platform
  operates.
- **Confirm:** Who grants roles and owns emergency access? Which identities,
  trusts, approval paths and review intervals are required?
- **Sources:** [Identity and access](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access),
  [managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview).

### 3. Policy, exceptions and control assurance

- **Default:** Scoped baselines, progressive rollout, time-bound exceptions, and
  evidence of both pre-deployment checks and live assignment.
- **Vary:** Manual review can suit a narrow or unsupported control but is less
  consistent. Immediate broad denial can disrupt workloads.
- **Owners:** Governance and security decide. Policy platform operates, with
  engineering for pre-deployment controls.
- **Confirm:** Who owns scope, effects, exceptions and remediation? Which
  requirements need preventive or detective controls?
- **Source:** [Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview).

### 4. Terraform state and backend

- **Default:** An existing Azure Storage backend that the operator provides,
  with Microsoft Entra data-plane authentication. Define state boundaries and
  keys, least privilege, locking, backup, and tested recovery and migration.
  This is not an Azure or Terraform default.
- **Vary:** Local state can suit isolated experiments. Other backends or
  authentication need a risk review. A central backend is easier to oversee but
  is a shared dependency. The ACR example is not evidence for other examples.
- **Owners:** Platform engineering decides. Backend platform operates, and state
  consumers own their deployments.
- **Confirm:** Who provisions backends, grants access and tests restores? What
  isolation, retention, migration and break-glass rules apply?
- **Source:** [AzureRM backend](https://developer.hashicorp.com/terraform/language/backend/azurerm).
  Verify the chosen backend and procedures for your environment.

### 5. Reliability and recovery tiers

- **Default:** Tiers with agreed availability and recovery objectives, mapped
  dependencies and regular recovery exercises.
- **Vary:** One tier is simpler but can protect too much or too little. Higher
  resilience costs more and adds complexity.
- **Owners:** Platform service and risk owners decide. Service operations and
  recovery owners operate.
- **Confirm:** Who sets and funds targets and accepts residual risk? Which
  dependency failures and exercise intervals matter?
- **Context:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas).

### 6. Observability and incident ownership

- **Default:** A shared telemetry baseline, actionable alerts, clear escalation
  between platform and workload, and retention based on need.
- **Vary:** Decentralised collection can suit independent teams but fragments
  response. Central collection adds cost and access concerns.
- **Owners:** Platform service decides. Monitoring and incident response operate.
- **Confirm:** Who owns alert routing, telemetry access and retention? What
  support hours and incident evidence are needed?
- **Context:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas).

### 7. Secrets, keys and data protection

- **Default:** Before choosing service controls, list and assign owners for
  secrets, keys and sensitive data. Limit access and document rotation, recovery
  and key lifecycle.
- **Vary:** Distributed management suits autonomous or isolated teams but
  increases drift. Central management concentrates dependencies.
- **Owners:** Security and data protection decide. The secrets and key service
  operates, with data owners.
- **Confirm:** Which classification, key control and retention requirements
  apply? Who rotates, restores and audits secrets and keys?
- **Sources:** [Identity and access](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access),
  [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas).

### 8. Deployment lifecycle and change control

- **Default:** Versioned, repeatable, reviewed deployment, with separate
  validation, environment authorisation, rollback and handover.
- **Vary:** Direct changes can be necessary in an incident but risk drift. Rigid
  gates can slow low-risk work. ADR-0002 already covers container promotion.
- **Owners:** Platform engineering and change owners decide. Deployment and
  service operations operate.
- **Confirm:** Who approves normal and emergency changes? What evidence, drift
  handling and rollback criteria are required?
- **Context:** [Landing-zone design areas](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-areas).

### 9. Cost allocation and capacity

- **Default:** Agreed ownership tags, budgets, cost review and capacity
  forecasts, including how shared costs are split.
- **Vary:** Broad shared budgets are simpler but hide usage. Detailed allocation
  adds maintenance.
- **Owners:** Platform and finance decide. Service cost and capacity owners
  operate.
- **Confirm:** Who owns tag quality, shared-cost allocation and budget response?
  What reporting cadence and capacity thresholds are useful?
- **Source:** [Cost optimisation](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/).

## Lifecycle and authority

- Give a record its number and filename only when you create it. Use the
  [front matter schema](../../../schemas/adr-frontmatter.schema.json).
- Status is Recommended, Accepted, Deprecated or Superseded. Recommended means
  the repository advises it and your organisation has not accepted it.
- Record the date and decision-making roles. Named people and the authority
  model are TBD with the repository owner.
- Only an authorised, accountable decision-maker can accept a decision. Keep
  dated approval evidence and security, engineering and operations input.
- A pull request, test pass or automation is not approval. Acceptance is not
  implementation, live enforcement or operational acceptance.
- Review on the owner's cadence, and when requirements, product behaviour, risks
  or dependencies change. Record reviewer, date, evidence and next review or gap.
- To replace a decision, write a new Recommended ADR with `supersedes`. After
  authorised acceptance, mark the old one Superseded and link the replacement.
  Keep its rationale.
- Deprecate only with authority, rationale and the transition or retirement
  impact recorded.
- Trace requirements through the ADR to the
  [reference architecture](../../reference-architectures/README.md),
  [patterns](../../patterns/README.md), [guardrails](../all-resources/), deployment
  entrypoints, tests, evidence, owners and runbooks. Use stable identifiers,
  record revision and scope, and mark gaps.
- For each guardrail, trace to Checkov, OPA and unit tests, and the Azure Policy
  definition and live assignment evidence. Matching files prove neither coverage
  nor enforcement. Raise engineering and control gaps with the repository owner.

See Microsoft's [ADR guidance](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record)
and the independent [MADR method](https://adr.github.io/madr/). The repository
schema and the owner's authority rules take precedence as local conventions.
