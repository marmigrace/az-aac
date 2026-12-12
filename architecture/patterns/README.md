# Reusable service patterns

A pattern describes a repeatable service-level design and maps it to a
preconfigured golden Terraform component and its guardrails. Engineers can
select a pattern for a requirement and check its constraints and readiness.
A [platform reference architecture](../reference-architectures/README.md)
defines a reusable technology capability and selects service patterns for its
building blocks; deployment composes verified components through an
appropriate entrypoint. Resource standards say what each resource must have. A pattern
is not an end-to-end workload design: workload composition is separate and
uses platform capabilities and patterns for application-specific flows and
validation.

A pattern accounts for every line of its main resource's
[standard](../standards/README.md). It links the standards of supporting
resources, which still apply. One standard can serve several patterns.
[How they fit together](../../START-HERE.md#how-standards-and-patterns-fit-together).
`scripts/check_pattern_standards.py` finds a missing line, and a line added or
reworded since the pattern was last reviewed. It names the patterns it does not
check yet and cannot tell that "Inherited" is true.

## Select and use a pattern

Start with the [technology pattern catalogue](../pattern-catalogue.md): it
shows when to use each pattern and which have Terraform. Change
[its register](../pattern-catalogue.yaml), then regenerate the page.

1. Start with platform capability requirements and, where useful, the
   [technology selection guides](../tech-select-guide/README.md). Check the
   pattern's applicability, alternatives, assumptions and trade-offs.
2. Check its dependencies, supported parameter values, limitations and
   operational responsibilities against the platform. Trace each applicable
   requirement to its guardrail and lifecycle evidence.
3. Use a pattern only after verifying its implementation, tests and guardrail
   coverage for the intended configuration. Link it from the platform RA and
   record platform-level decisions and validation there. Separately, workload
   owners validate their composition and consumer-specific choices.

**Maturity:** No pattern is verified end-to-end or marked deployable. The ACR,
AKS, Event Hubs, Key Vault and VNet patterns are buildable. The others are guidance only. AKS, Event Hubs,
Key Vault and PostgreSQL have Terraform. Their control coverage is in the
[coverage register](../standards/all-resources/coverage.yaml). ACR and networking work is partial and not yet verified end to end. The ACR
module exists, but a path alone is not
evidence of control coverage or deployment readiness. The
[VNet module](../../infra/terraform/modules/networking/virtual-network/README.md)
also exists. Each pattern's front matter `maturity` records one level:
`guidance` (written from Microsoft guidance, with `sources_checked`),
`buildable` (Terraform, entrypoint, automated controls and a
[resource standard](../standards/README.md) that links tests or runbooks exist) or `verified`
(tested in Azure, with `verified_on` and `evidence`). Event Hubs is
`buildable`: its resource standard links tests, policy controls and a runbook.
PostgreSQL stays `guidance` because its resource standard links no
tests or runbooks. AKS and Key Vault controls are partial, with none for GR-002. Buildable does not mean
tested in Azure or that control coverage is complete. Even a verified pattern
requires environment-specific validation and operational ownership.

The [connectivity, desktop and AI candidates](../../docs/architecture/connectivity-desktop-ai/validation.md)
remain guidance. Check the service boundary, owner dependencies and outstanding tests before selecting one.

## Domains

| Domain | Pattern scope |
| --- | --- |
| [Networking](networking/README.md) | Topology, segmentation and connectivity |
| [Compute](compute/README.md) | Virtual machines and related compute |
| [Containers](containers/README.md) | Container registries, Kubernetes and serverless containers |
| [Data](data/README.md) | Data storage and protection |
| [Integration](integration/README.md) | Messaging and application integration |
| [AI](ai/README.md) | Managed AI services |
| [Security](security/README.md) | Security services and security architecture |
| [Management](management/README.md) | Monitoring and operational management |
| [Governance](governance/README.md) | Policy and resource governance |

Use the [pattern template](../../template/pattern-template.md) to write a
pattern. Keep Terraform modules flat and independent under
`infra/terraform/modules/<domain>/<service>/`; they must not call sibling
modules. Compose across domains only in
`infra/terraform/environments/reference-landing-zone/` when available.
Dependencies on other domains belong in the pattern contract and the
reference composition, not nested module calls.

Each applicable guardrail needs a traceable lifecycle mapping to its Checkov
check, OPA policy and unit tests, and Azure Policy definition. Record missing
or unverified coverage explicitly; an architecture requirement alone does
not demonstrate enforcement. Coordinate implementation and control changes
with their owners.
