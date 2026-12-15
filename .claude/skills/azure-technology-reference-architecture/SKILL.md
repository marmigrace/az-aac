---
name: azure-technology-reference-architecture
description: Use when drafting or updating an Azure technology-platform reference architecture, its platform service contract, requirements or pattern mappings.
---

# Azure technology reference architecture

Use this skill to describe a reusable Azure technology capability and its
platform design. It takes a Technology Architecture viewpoint informed by
TOGAF: technology services, building blocks, interfaces, standards and their
relationships. Business, application and data concerns are context and
dependencies, not complete designs here. This is an adaptation, not a claim
of formal TOGAF conformance or certification.

Do not use it to create a workload solution design, resource standard, selection
guide, golden pattern, Terraform or policy implementation. Link to
those artefacts and hand implementation work to its owner. Use
`azure-architecture-diagrams` for figures and
`architecture-delivery-evaluation` for a separate readiness assessment.

## Inputs and boundaries

1. Establish the Azure technology, platform capability, audience, intended
   consumers, scope and excluded concerns. Read `AGENTS.md`,
   `template/reference-architecture-template.md`,
   `architecture/resource-coverage.yaml` and
   existing related architectures, decisions, resource standards, patterns and
   guardrails.
2. Obtain requirements, baseline and target information, architecture
   decisions, operating responsibilities and acceptance criteria where
   available. Record missing inputs, sources, owners and impacts as open
   items. Ask the owner when a missing decision materially changes the design.
   Never invent an organisation's requirements, approvals, targets or costs.
3. Use current primary Microsoft Learn sources for Azure product behaviour.
   Open each source before relying on it, record its checked date and mark
   unsupported claims as unverified. Check service capabilities, limits,
   SKU and regional availability for the intended context. Use generic,
   public-safe examples.

## Authoring

4. Start from the repository template and place the document in the relevant
   `architecture/reference-architectures/<domain>/` directory. Describe the
   reusable platform service, applicability, architecture boundaries,
   technology components and interfaces, trust and operational dependencies.
   Identify baseline and target where evidence exists, gaps and transition
   considerations. Do not claim a target has been implemented.
5. Give requirements stable document identifiers, cite their actual sources
   and trace them to design decisions, patterns, guardrails and validation.
   Mark unknown sources and acceptance criteria unverified. Never invent a
   regulatory clause or associate an unrelated guardrail. Do not weaken a
   requirement or mark a proposal, exception or architecture approved without
   the accountable owner's decision and evidence.
6. Describe options and rationale, technical standards and interfaces,
   shared-service ownership, workload onboarding and offboarding, monitoring,
   recovery, cost and capacity assumptions. Assess all five Azure
   Well-Architected pillars as a platform design lens, including trade-offs
   and unresolved workload-specific decisions. This is not a compliance
   certification.
   Define the platform service contract: consumers, offered interfaces and
   supported variants, prerequisites, responsibilities and measurable service
   expectations where agreed. Mark missing targets and owners unverified.
7. Map each applicable platform requirement to existing patterns and their
   status, supported variants and golden Terraform components. Identify
   runnable Terraform roots, state and dependency
   responsibilities where known. A module or diagram is not deployment
   evidence. Keep modules flat. Cross-domain composition belongs only in
   `infra/terraform/environments/reference-landing-zone/`.
8. For each applicable guardrail, trace its intent to Checkov, OPA with tests,
   and Azure Policy, recording scope and actual evidence or a gap. Do not
   infer equivalence, assignment or enforcement from matching names. Assign
   missing implementation and verification to the responsible roles.
9. Specify the required architecture views and use the diagram skill when
   requested or needed. Show platform and external boundaries, flows,
   dependencies and implemented versus proposed elements. Link editable
   source and rendered diagrams when available, and record missing figures.
10. Identify assets, trust boundaries and flows, then link an existing threat
    model or record the missing assessment. Trace relevant threats to
    mitigations, guardrails, verification, residual risks and owners. Do not
    substitute policy file existence for a security review.
11. Record enterprise integration and lifecycle dependencies: landing-zone
    and policy scopes, identity, network, telemetry, external services,
    version compatibility, change impact, migration, rollback, recovery,
    exceptions and retirement. Separate operator-provided dependencies from
    implemented capabilities.
12. Record the canonical source, version and provenance of each requirement,
    decision, pattern, implementation, control and evidence link. Reuse an
    existing machine-readable model where available. Otherwise record the
    gap rather than inventing a schema or claiming automated traceability.
    Define proposed promotion gates and accountable reviewers with the owner:
    architecture, security, engineering and operational acceptance are
    separate from actual Azure deployment. Do not record approval or
    deployability without the relevant evidence.

## Repository contract

- Front matter: `type: reference-architecture`, `maturity`, `sources_checked`,
  `review_by`. Use the values in [the document schema](../../../schemas/doc-frontmatter.schema.json).
  Keep readiness separate from maturity. Set `sources_checked` only when every cited source was opened
  and supports its claim (see `source-review`). A new document uses `null`.
- Platform requirements live in `architecture/standards/<slug>.yaml`
  (see `resource-standard`). Do not keep a second list in the document.
- Choose "Platform design" subsections to suit the technology.
- Provide the diagrams the template requires, with source under
  `architecture/diagrams/`.
- Run `python scripts/validate_docs.py`, `python scripts/check_resource_standards.py`
  and `python scripts/check_links.py`.

## Handover

Check source and requirement traceability, decision status, link validity,
open items, role boundaries and all five WAF pillars. Record actual test and
review results, tested revision and missing evidence. Distinguish local
validation from Azure verification and operational approval. Report the
architecture path, decisions, figures, open issues and next owner. Do not
deploy, migrate state or claim formal framework conformance or production
readiness without evidence and authorisation.

## Example checks

- Given a named Azure technology and sourced platform requirements, produce a
  draft showing the platform building blocks, decisions, dependencies,
  pattern mappings and evidence gaps.
- Given a mandatory control without a source or acceptance criteria, do not
  invent either. Mark them unverified and ask the owner if the missing
  information changes the design.
- Given a documented design without security or operational acceptance,
  record the missing evidence and leave the relevant promotion gate open.

## External context

- [The Open Group: TOGAF Standard overview](https://www.opengroup.org/togaf)
- [Microsoft: Azure Well-Architected Framework pillars](https://learn.microsoft.com/azure/well-architected/pillars)
- [Microsoft: Azure landing zones](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/)

The detailed TOGAF publication requires access. Verify any detailed
methodology or conformance claim against an authorised edition separately.
