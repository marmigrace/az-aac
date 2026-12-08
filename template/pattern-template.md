# <Service pattern name>

> Template: replace prompts with public-safe, verified content. This pattern
> describes a reusable service-level configuration and its golden Terraform
> component, not an end-to-end workload. Link to service guides for service
> behaviour and platform reference architectures for capability composition.
> Workload composition is separate. When
> copying this template, update its relative links for the destination and
> check that they resolve.

## Document information

| Field | Value |
| --- | --- |
| Status | Planned / deployable; justify with evidence below |
| Version | <Version> |
| Domain | <Domain in the [register](../architecture/capabilities/azure-domain-register.yaml)> |
| Owner | <Accountable team or role> |
| Last reviewed | <YYYY-MM-DD> |

Mark **planned** if the implementation, applicable lifecycle controls or
verification are missing or unverified. Mark **deployable** only when the
component, runnable entrypoint, required controls and tests exist and their
evidence supports the documented scope and constraints. The entrypoint must
be verified for the documented deployment mechanism. Deployment still
requires local validation; do not equate deployable with production-ready.
Record gaps and owners.

## Purpose and selection

<Describe the service-level outcome, intended use and out-of-scope uses.
Link to relevant selection guidance, service guides and ADRs where available.>

| Requirement and source | Pattern decision | Alternative or trade-off |
| --- | --- | --- |
| <Requirement, source and verification action> | <How the pattern meets it> | <When another choice fits> |

## Assumptions, dependencies and constraints

<State prerequisites, assumptions, supported regions or service capabilities
only with current evidence, and dependencies the operator must provide.
Include identities, permissions, networking, DNS, policy and other service
dependencies as applicable. Separate dependencies from what the component
creates. Identify cross-domain dependencies without making sibling module
calls.>

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| <Dependency> | <Component, environment or operator> | <Condition and evidence> |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | <Planned / implemented; evidence and gaps> |
| Terraform component | <Repository-relative path; link only if it exists> |
| Version or revision | <Verified version/revision or TBD> |
| Preconfigured baseline | <Defaults and required guardrail settings, with evidence> |

### Deployment entrypoint

A reusable module alone is not a runnable Terraform root configuration.
Identify the root configuration that calls the component, or the exact
deployment mechanism that supplies a runnable root. Link existing paths
relative to this document; label missing paths as planned, not deployable.

| Field | Value |
| --- | --- |
| Root configuration or deployment mechanism | <Repository-relative path and link if present; explain how it invokes the component> |
| Terragrunt orchestration | <Unit path and Terraform root it invokes, or planned; distinguish orchestrator from component> |
| Prerequisites | <Required tools and versions, permissions, dependencies and operator-supplied configuration> |
| State and migration | <Existing backend, authentication, locking and unique state key; ownership and safe migration procedure, or not verified> |
| Deployment steps | <Exact commands or mechanism, including working directory; no credentials or real identifiers> |
| Verification evidence | <Test result, date and revision for this entrypoint and mechanism, or not verified; owner and gaps> |

Where Terragrunt is provided, distinguish offline checks from actual backend
initialisation and Azure deployment. Document whether it provisions backend
resources, how missing backend configuration fails, and any unverified
behaviour. Do not copy real backend coordinates, credentials, state or plans
into the repository. Require plan review and approval before deployment.

Keep the component flat at `infra/terraform/modules/<domain>/<service>/` and
independent: modules must not call sibling modules. Cross-domain composition
belongs only in `infra/terraform/environments/reference-landing-zone/` when
available. Identify the implementation owner and hand off missing Terraform
or policy work; a planned path is not a deployable component.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| <Name> | <Type and default or required> | <Range, validation and guardrail impact> | <Input and requirement> |

<Document outputs and their consumers, supported configuration variants and
which changes would invalidate the golden baseline. Do not include
credentials, real identifiers or private addresses.>

## Guardrail lifecycle mapping

For **each applicable guardrail**, link the architecture requirement and map
the same stable identifier and intent through all stages. The
[guardrails](../architecture/guardrails/) are requirements, not proof of
automated coverage. Link artefacts only when they exist; otherwise state
planned or missing. Record coverage gaps and exceptions rather than implying
equivalence from names alone.

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| <GR-xxx and link> | <Path, test result or missing> | <Policy and `*_test.rego` paths, test result or missing> | <Definition and assignment evidence, or missing; scope and effect> | <Verified / planned / gap; owner> |

<Explain when checks run, what they cover and cannot cover, how runtime
compliance and drift are monitored, and how exceptions are approved,
compensated, reviewed and expired. Record any manual verification required.>

## Tests and validation

| Requirement or control | Test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| <Parameter, baseline or dependency> | <Positive and negative test, including commands where available> | <Result and revision, or not run> | <Role> |
| <Guardrail> | <Checkov, OPA unit tests and Azure Policy validation appropriate to scope> | <Results or gaps> | <Role> |

<Describe deployment validation in a suitable environment, including
configuration, dependency integration, monitoring and expected failures.
Record date, version and evidence without sensitive environment details.>

## Limitations and operations

<State unsupported cases, residual risks, cost and performance trade-offs,
required operator configuration, monitoring, recovery, ownership and review
actions. Record approved exceptions and their review or expiry dates.>

## Related artefacts and sources

- Reference architectures using this pattern: <Links when available>
- Service guide, selection guide and ADRs: <Links when available>
- Microsoft Learn: <Primary sources for each Azure product behaviour or
  constraint; date checked and unresolved verification>
