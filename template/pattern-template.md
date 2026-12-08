# <Service pattern name>

> Template: replace prompts with public-safe, verified content. This pattern
> describes a reusable service-level configuration and its golden Terraform
> component, not an end-to-end workload. Link to service guides for service
> behaviour and platform reference architectures for capability composition
> and platform facts; do not repeat them here.
> Workload composition is separate. When
> copying this template, update its relative links for the destination and
> check that they resolve.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance / buildable / verified; match front matter and justify with evidence below |
| Version | <Version> |
| Domain | <Domain in the [register](../architecture/capabilities/azure-domain-register.yaml)> |
| Owner | <Accountable team or role> |
| Last reviewed | <YYYY-MM-DD> |

Set the front matter `maturity` field to one level:

- **guidance**: written from Microsoft guidance, with `sources_checked`.
- **buildable**: Terraform, a deployment entrypoint and automated controls
  exist.
- **verified**: tested in Azure, with `verified_on` and `evidence`.

Buildable does not mean tested in Azure or that control coverage is complete.
No level means production-ready; deployment still requires local validation.
Record gaps and owners.

## Purpose and selection

<Describe the service-level outcome. Link to relevant selection guidance,
service guides and ADRs where available.>

| Requirement and source | Pattern decision | Alternative or trade-off |
| --- | --- | --- |
| <Requirement, source and verification action> | <How the pattern meets it> | <When another choice fits> |

### When to use

<State the conditions under which this pattern fits.>

### When not to use

| Anti-pattern or unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| <Tempting use or workaround> | <What it breaks> | <Alternative> |

### Use cases

<Give short generic use cases. Do not imply a use case has been tested.>

## Logical diagram

<Follow the [diagram standard](../architecture/diagrams/README.md). Keep the
source in `architecture/diagrams/` and embed the same content. Give a title,
maturity, legend and short text description. Show what the component creates,
what is external and the trust boundaries.>

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| <Capability> | <Service or feature> | <Job> | <Required / condition> | <Role> |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| <Source> | <Target> | <What happens> | <Protocol, authentication or TBD> |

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
| Implementation status | <Guidance only, no Terraform yet / implemented; evidence and gaps> |
| Terraform component | <Repository-relative path; link only if it exists> |
| Version or revision | <Verified version/revision or TBD> |
| Preconfigured baseline | <Defaults and required guardrail settings, with evidence> |

### Deployment entrypoint

A reusable module alone is not a runnable Terraform root configuration.
Identify the root configuration that calls the component, or the exact
deployment mechanism that supplies a runnable root. Link existing paths
relative to this document; label missing paths as not yet created.

| Field | Value |
| --- | --- |
| Root configuration or deployment mechanism | <Repository-relative path and link if present; explain how it invokes the component> |
| Terragrunt orchestration | <Unit path and Terraform root it invokes, or none; distinguish orchestrator from component> |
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
or policy work; an intended path is not a deployable component.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| <Name> | <Type and default or required> | <Range, validation and guardrail impact> | <Input and requirement> |

<Document outputs and their consumers and which changes would invalidate the
golden baseline. Do not include credentials, real identifiers or private
addresses.>

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| <Baseline or variant> | <Condition> | <Documented behaviour with source, or unverified> | <Implemented, not supported or not designed; review needed> |

## Design considerations

<Component-level considerations only. Link to the reference architecture for
platform facts. Write "none identified" or record a gap; do not leave a domain
out silently.>

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | <Consideration> |
| Security | <Consideration> |
| Cost Optimization | <Consideration> |
| Operational Excellence | <Consideration> |
| Performance Efficiency | <Consideration> |
| Identity | <Consideration> |
| Network | <Consideration> |
| Data | <Consideration> |
| Operations | <Consideration> |

## Requirement inheritance

<Point to `<pattern>.requirements.yaml` beside this document. It validates
against `schemas/pattern-requirements.schema.json` and accounts for every
requirement in the named register exactly once. Use `inherited` only where the
pattern carries the requirement, `not-applicable` with a reason otherwise, and
`excepted` only for a recorded exception. `inherited` does not mean the
requirement is met or verified. Do not repeat the list here.>

## Guardrail lifecycle mapping

For **each applicable guardrail**, link the architecture requirement and map
the same stable identifier and intent through all stages. The
[guardrails](../architecture/guardrails/) are requirements, not proof of
automated coverage. Link artefacts only when they exist; otherwise state
missing. Record coverage gaps and exceptions rather than implying
equivalence from names alone.

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| <GR-xxx and link> | <Path, test result or missing> | <Policy and `*_test.rego` paths, test result or missing> | <Definition and assignment evidence, or missing; scope and effect> | <Verified / partial / gap; owner> |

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

## Operations

<State required operator configuration, monitoring, recovery, ownership and
review actions. Record approved exceptions and their review or expiry dates.>

## Known limitations

<State unsupported cases, gaps, residual risks, and cost and performance
limits.>

## Related artefacts and sources

- Reference architectures using this pattern: <Links when available>
- Service guide, selection guide and ADRs: <Links when available>
- Microsoft Learn: <Primary sources for each Azure product behaviour or
  constraint; date checked and unresolved verification>
