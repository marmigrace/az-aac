---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# GitHub Container Registry platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; option for evaluation, not deployable |
| Version | 0.1 |
| Domain | Containers; external SaaS, identity and release dependencies |
| Owner | Registry platform owner recommended; unassigned |
| Last reviewed | 2026-12-08; repository context only |

## Business need and applicability

The [registry selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md)
includes GitHub Container Registry (GHCR) as an option, particularly for
development, build and tooling images. Evaluation of this non-Azure service
was explicitly authorised; this does not approve provider use,
data transfer, an exception or an operating contract. This describes
registry capabilities and boundaries, not a CI pipeline or workload design.
The [ACR platform](azure-container-registry-platform.md) remains the Azure
registry option. Selection depends on deployment target, identity, network,
provenance and pull demand; do not assume the guide's illustrative scenario
is a technical restriction on GHCR.

### Platform service contract

| Element | Recommendation or gap |
| --- | --- |
| Consumers and interfaces | Authorised build/release clients publish images; permitted tooling or runtimes pull through the registry interface. Package ownership, visibility, eligible consumers and client versions unagreed. |
| Variants and prerequisites | Assess public or private packages, personal or organisation ownership and GitHub Actions or other clients against provider support. Consumer supplies classification, provenance, repository ownership, pull demand, identity and connectivity. No variant agreed. |
| Expectations | Availability, support, retention, recovery, pull throughput and spend targets TBD; no SLO agreed. |
| Ownership | GitHub operates the external service under applicable terms; platform recommends package governance and access; build/release owners control artifacts, consumers validate use, enterprise owners supply identity and network. Actual provider terms and hand-offs unverified. |

## Requirements and traceability

GH-SRC-001: linked registry guide and authoring request. GH-SRC-002:
[GR-001](../../guardrails/GR-001-network-isolation.md) and
[GR-002](../../guardrails/GR-002-encryption-and-tls.md), read 2026-12-08;
apply to applicable workload paths and data, subject to provider capabilities.
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) concerns
**Azure taggable resources**, not GHCR packages; use an agreed external cost
allocation method rather than asserting Azure tags apply.
GH-SRC-003: primary GitHub
[container registry documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry);
GH-SRC-004: primary GitHub
[package access control](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility).
Both GitHub pages were opened and checked 2026-12-08. They state a 10 GB limit
per layer, a 10 minute upload timeout and private default visibility, and that
a package made public cannot be made private again. Treat any change to public
visibility as irreversible and require explicit approval before it. GH-SRC-003
also states that GitHub Packages authentication supports only a personal access
token (classic); a GitHub Actions workflow can use `GITHUB_TOKEN`. Inference,
not a quoted statement: Azure runtimes cannot pull private packages with a
managed identity, so they would hold a long-lived, broadly scoped token. Plan
its storage, rotation and revocation, or prefer ACR for Azure runtimes. Other
behaviour, permissions and limits are **unverified** and untested. Request
context is not a versioned requirements record.

| Requirement and source | Response | Acceptance and evidence gap |
| --- | --- | --- |
| GH-REQ-001; 001, 003: define registry interfaces and ownership. | GH-DEC-001, contract. | Verify package ownership, client and visibility compatibility; registry/consumer owners. |
| GH-REQ-002; 001–002: restrict access and protect transfer and stored content. | GH-DEC-002; GR-001/002 as applicable. | Test permissions, credential lifecycle, network paths, TLS and provider assurances; security/network owners. |
| GH-REQ-003; 001: trace image provenance and promotion. | GH-DEC-003. | Demonstrate recorded digest, provenance and approved pull where client supports it; release/consumer owners. |
| GH-REQ-004; 001: provide recoverable operations. | GH-DEC-004. | Agree retention, recovery, RTO/RPO and exercise loss and restoration; operations/consumer owners. |
| GH-REQ-005; 001: manage pull demand, provider limits and costs. | GH-DEC-004. | Test representative clients, capacity and billing allocation; platform/FinOps owners. |

IDs are local to v0.1; canonical requirements, decision authority, revision
and shared machine-readable traceability are unverified.

## Platform architecture and decisions

**Diagram placeholders:** context and deployment/flow views showing GitHub
organisation and package boundary, build/release identities, registry, clients,
enterprise identity and network, telemetry, trust boundaries and external
provider; distinguish recommendations from dependencies. Editable source and render
missing; follow the [diagram standard](../../diagrams/README.md).

Build clients publish an image across the enterprise-to-GitHub boundary.
Release owners record provenance and an image digest; authorised clients pull
over an approved external network path. Package administration, build
credentials and runtime credentials are distinct trust paths. Telemetry and
cost records cross provider and operations boundaries. Public exposure,
private network connectivity, logging, identity federation, package
immutability and recovery capabilities must be verified, not assumed. This is not an Azure Private Link design.

| Component | Role and dependency |
| --- | --- |
| GitHub organisation, registry and package | SaaS artifact storage and access boundary, GH-REQ-001/002; ownership, visibility and supported formats unverified. |
| Build and release | External artifact producer and provenance record, GH-REQ-003; client and permissions require verification. |
| Consumers and network | Pull clients, DNS and egress, GH-REQ-001/002/005; network and consumer owners validate reachability and policy. |
| Identity and operations | Provider identity, credential lifecycle, monitoring, retention and billing, GH-REQ-002/004/005; integration and access review unverified. |

| Decision | Recommendation and trade-off | Status |
| --- | --- | --- |
| GH-DEC-001 | Assess GitHub-native registry for suitable consumers against ACR; a SaaS dependency may simplify development integration but changes trust and network boundaries. | Recommended; registry architect unconfirmed. |
| GH-DEC-002 | Restrict package administration, publish and pull separately where supported; govern the classic token that clients outside GitHub Actions need, and verify visibility and provider assurances. | Recommended; security/identity owners. |
| GH-DEC-003 | Record provenance and digest and validate the selected image on pull where supported; tags alone are not recommended as release evidence. | Recommended; release owner. |
| GH-DEC-004 | Agree retention, recovery, pull demand and cost allocation before onboarding; resilient copies add governance and operational overhead. | Recommended; operations/FinOps owners. |

Landing-zone clients, enterprise identity, network egress, governance and
monitoring are external dependencies. Provider jurisdiction, data handling,
terms, availability and shared responsibility need security and procurement
review. [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md) is
ACR-specific and Recommended; it is not a GHCR approval or implementation.
No GHCR-specific pattern or component identified in
[container patterns](../../patterns/containers/README.md).

## Security and Well-Architected assessment

No threat model or risk acceptance exists. Package visibility or permissions
could expose images (GH-REQ-002): security and registry owners must test
authorised and denied access and provider settings. Compromised publish
credentials or mutable references could substitute images (GH-REQ-002/003):
release owners should validate provenance, digest and credential rotation.
Deletion or service outage could prevent pulls (GH-REQ-004): operations and
consumers should test recovery and alternatives. Residual risks and
acceptance authority unverified.

| Pillar | Response and gap |
| --- | --- |
| Reliability | GH-REQ-004: agree provider dependency and recovery design; restore and outage tests missing. |
| Security | GH-REQ-002/003: validate visibility, access and image integrity; provider assurance and threat review missing. |
| Cost Optimization | GH-REQ-005: reconcile provider billing with consumers; pricing, limits and allocation unknown. |
| Operational Excellence | GH-REQ-004: monitor access, retention, credentials and provider incidents; runbooks missing. |
| Performance Efficiency | GH-REQ-005: check image layers against the 10 GB layer limit and 10 minute upload timeout; test representative concurrent pulls and network throughput. Other provider limits unverified. |

## Operating model, deployment and guardrails

Onboarding: registry owner reviews package ownership, classification and
consumer permissions; consumer provides client, provenance and network needs.
Operations: review access, credentials, usage, retention and provider
incidents. Change: assess package visibility, client and identity compatibility;
test migration and rollback, preserve needed digests and recovery copies.
Offboarding: revoke grants and agree retention, transfer or deletion. Support
and provider escalation, exception expiry and recovery procedures unagreed.

No GHCR pattern, component or runnable deployment root identified. Engineering
must assess provider tooling, versions, state and tests; Azure Terraform
controls are not assumed to manage the SaaS. Any Azure client resources
remain subject to their own applicable controls.

| Guardrail and requirement | Checkov / OPA and tests / Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, GH-REQ-002 | No GHCR-specific lifecycle coverage identified; Azure Policy cannot be assumed to govern GitHub. | Assess external egress, exposure and any exception with expiry; network/security owners. |
| GR-002, GH-REQ-002 | No GHCR-specific lifecycle coverage identified. | Verify provider encryption, transport and credentials; document unsupported settings and exceptions; security/policy owners. |
| GR-003, GH-REQ-005 | Azure tag requirement applies to taggable Azure resources, not SaaS packages. | Agree GitHub cost attribution separately and check Azure client tags; FinOps owner. |

[Control inventory](../../../infra/policy-as-code/README.md) describes
partial ACR controls only; no GHCR enforcement or live assignment is inferred.

## Promotion gates and open items

Recommended gates: **design**—registry architect checks sources and contract;
**architecture**—architecture, security, procurement, engineering and
operations review provider risk, threat model and exceptions; **deployable**—
engineering and operations verify tooling, controls, tests and runbooks.
Environment-specific deployment verification is separate. All acceptances
are missing.

GH-OPEN-001: owner agree SaaS eligibility, ownership, targets and data
classification. GH-OPEN-002: GH-SRC-003/004 were opened and checked
2026-12-08; evidence owner verify client, identity, other provider limits and
recovery behaviour. GH-OPEN-003:
security/network owners assess external paths, provider terms and exceptions.
GH-OPEN-004: engineering/operations provide diagrams, tooling, control and
recovery evidence. All open; review dates unverified. No checks, cloud
deployment or approval recorded.
