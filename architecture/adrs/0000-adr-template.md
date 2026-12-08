---
title: "ADR-NNNN: <decision title>"
status: Recommended
date: "2026-12-07"
decision-makers:
  - "<accountable decision-making role>"
related: []
---

# ADR-NNNN: <decision title>

> Template: replace the example metadata and prompts before submitting an ADR.
> Use a numbered filename and stable identifiers. Do not mark a decision
> Accepted until the accountable decision-makers approve it. See the
> [catalogue and lifecycle](README.md). Update the date; use only the
> frontmatter fields and status values (Recommended, Accepted, Deprecated,
> Superseded) in the
> [schema](../../schemas/adr-frontmatter.schema.json). If replacing an ADR,
> add `supersedes: "ADR-NNNN"` to frontmatter and link its historical record.

## Context

Describe the problem, scope, relevant requirements, and current state. Separate
verified facts from assumptions and link the capability register or other
requirements where available.

## Decision drivers

- <Requirement or constraint, with its source>
- <Operational, security, cost, or delivery consideration>

## Decision

State the chosen option precisely, including its scope and conditions. Link
related ADRs, guardrails, patterns, and capability register entries using
their stable identifiers. For a Recommended ADR, describe the recommended
choice, not an accepted or implemented mandate.

## Alternatives considered

| Option | Benefits | Trade-offs and reason not selected |
| --- | --- | --- |
| <Option> | <Benefits> | <Trade-offs> |
| <Option> | <Benefits> | <Trade-offs> |

## Consequences

### Positive

- <Expected benefit>

### Negative and risks

- <Cost, limitation, dependency, or risk>

## Follow-up

- [ ] <Action, accountable role, due or review date, and completion evidence>

## Traceability and operations

Trace each sourced requirement to the decision and downstream artefacts.
Link existing paths and reuse stable IDs; mark missing artefacts, coverage,
owners and evidence as gaps. Record versions or revisions and scope; a link
alone is not proof of implementation or enforcement.

| Requirement and source | Reference architecture and pattern | Guardrail and lifecycle controls | Deployment, tests and evidence | Owner and operations |
| --- | --- | --- | --- | --- |
| <ID and source or unverified> | <Existing links and status or gap> | <ID, Checkov, OPA and unit tests, Azure Policy definition and assignment evidence or gap> | <Entrypoint, test result, revision and date or gap> | <Accountable role, runbook, monitoring, recovery, exceptions and gap> |

## Authority and review

- Decision-makers and authority: <Roles and named people TBD until confirmed>
- Acceptance: <Dated evidence or outstanding; no automated approval>
- Review: <Owner, trigger or agreed cadence, last and next review or TBD>
- Supersession or deprecation: <Related ADR, transition impact and evidence
  or not applicable; retain the historical rationale>

Acceptance of architecture is separate from implementation, deployment,
control enforcement and operational acceptance. Record each separately.

## Assumptions and constraints

- <Assumption and how it should be verified>
- <Constraint that affects applicability>

## Sources

- <Primary source, such as the relevant Microsoft Learn page, for product-specific claims>
