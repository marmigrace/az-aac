---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# GitHub Container Registry platform

GitHub Container Registry (GHCR), at `ghcr.io`, is GitHub's hosted registry for
container images. It is not an Azure service. Read this if you are considering
it for development, build or tooling images. It is guidance for evaluation, and
you cannot deploy from it.

- Images deployed to an Azure workload: start with the
  [ACR platform](azure-container-registry-platform.md).
- To decide: check [which registry to use](#business-need-and-applicability).
- To try GHCR: follow [To evaluate GHCR](#to-evaluate-ghcr).

## Before you use this

- **Public is permanent.** A package made public cannot be made private again.
  Treat any change to public visibility as irreversible. Require explicit
  approval before it. Recommended approver: the security owner. Your
  organisation names the person.
- **Tokens.** For private pulls outside GitHub Actions, GitHub Packages supports
  only a personal access token (classic), which belongs to a user account.
  Public images can be pulled without signing in.
- **Inherited access.** By default, a package linked to a repository before
  publishing inherits its access permissions. Package visibility is set separately.
  Inspect both before publishing or sharing a private image.
- **Deletion.** Removing a package version can break consumers that pull it.
  Do not delete a version that a deployed or approved digest references. A
  digest is the `sha256` value that identifies one exact image.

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
sends images deployed to Azure workloads to Azure Container Registry (ACR). It
offers GHCR for images used only in development, build and tooling.

| Use GHCR when | Use ACR when |
| --- | --- |
| The image is used only in development, build and tooling, and you want a GitHub-native home | The image is deployed to an Azure workload, including an unchanged vendor image |

Pulling from GHCR into an Azure runtime departs from the guide's default. Treat
it as a deviation that needs architecture review. If neither column fits, ask
for architecture review. Developers who only build and run images locally need
no registry.

Also compare identity, network, provenance (where an image came from) and pull
demand. The guide's limit is a selection default, not a technical restriction
on GHCR.

Evaluation of this non-Azure service was explicitly authorised. This does not
approve provider use, data transfer, an exception or an operating contract.
This document describes registry capabilities and boundaries, not a CI
pipeline or workload design. The
[ACR platform](azure-container-registry-platform.md) remains the Azure registry
option, with its own
[resource standard](../../standards/container-registry.md).

### Platform service contract

| Element | Recommendation or gap |
| --- | --- |
| Consumers and interfaces | Authorised build and release clients publish images. Permitted tooling or runtimes pull through the registry interface. Package ownership, visibility, eligible consumers and client versions are unagreed. |
| Variants and prerequisites | For a shared platform, use organisation-owned packages. Personal ownership ties a package to one person's account. Assess public or private visibility, and GitHub Actions or other clients, against provider support. The consumer supplies classification, provenance, repository ownership, pull demand, identity and connectivity. No variant is agreed. |
| Expectations | Availability, support, retention, recovery, pull throughput and spend targets are TBD. No service level objective (SLO) is agreed. |
| Ownership | GitHub operates the external service under applicable terms. The platform team is recommended to own package governance and access. Build and release owners control artefacts, consumers validate use, and enterprise owners supply identity and network. Actual provider terms and hand-offs are unverified. |

## To evaluate GHCR

Use a test image with no sensitive content. Keep the package private.

1. Registry owner and security owner: agree that SaaS use and the data are
   eligible (GH-OPEN-001). Done when the decision is recorded.
2. Registry owner: choose the organisation and
   [check inheritance and access](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility).
   Done when you have listed who can read, write and administer.
3. Build owner:
   [publish a private test package](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry).
   In GitHub Actions, give the publishing job `packages: write` and use its
   `GITHUB_TOKEN`. If a command-line push created an existing package, check
   that the workflow repository has write access to it. A matching repository
   and package name does not grant access. For a first command-line publish,
   GitHub recommends the `org.opencontainers.image.source` image label to link
   the source repository. Use a classic token with `write:packages` for that push.
   Capture the returned manifest digest with the source revision. Verify the
   package visibility and grants before giving the digest to a consumer.

   ```shell
   printf '%s\n' "$CR_PAT" | docker login ghcr.io -u USERNAME --password-stdin
   docker push ghcr.io/NAMESPACE/IMAGE_NAME:TAG
   ```

4. Consumer owner: pull the approved digest. For this private test package,
   the account needs read access and a classic token with `read:packages`
   when pulling outside GitHub Actions. Compare the result with the build
   record. Test a second identity without package access.

   ```shell
   docker pull ghcr.io/NAMESPACE/IMAGE_NAME@sha256:DIGEST
   ```

5. Security owner: try to pull and push as an identity with no grant. Done when
   both are refused.
6. Registry owner: record the results against the
   [open items](#promotion-gates-and-open-items). A successful test does not
   approve GHCR for use.

## Requirements and traceability

| Source | What it is |
| --- | --- |
| GH-SRC-001 | The linked registry guide and the authoring request |
| GH-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md) and [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), read 2026-12-08 |
| GH-SRC-003 | GitHub [container registry documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry), checked 2026-12-08 |
| GH-SRC-004 | GitHub [package access control](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility), checked 2026-12-08 |
| GH-SRC-005 | GitHub [deleting and restoring a package](https://docs.github.com/en/packages/learn-github-packages/deleting-and-restoring-a-package), checked 2026-12-08 |
| GH-SRC-006 | GitHub [Packages billing](https://docs.github.com/en/billing/concepts/product-billing/github-packages), checked 2026-12-08 |

GR-001 and GR-002 apply to applicable workload paths and data, subject to
provider capabilities.
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) covers
**Azure taggable resources**, not GHCR packages. Agree an external cost
allocation method instead of asserting that Azure tags apply.

GitHub states:

- Each layer is limited to 10 GB, and uploads time out after 10 minutes
  (GH-SRC-003).
- A newly published package is private by default (GH-SRC-003, GH-SRC-004).
- A package made public cannot be made private again (GH-SRC-004).
- GitHub Packages authentication supports only a personal access token
  (classic). A GitHub Actions workflow can use `GITHUB_TOKEN` (GH-SRC-003).

For an Azure runtime pulling a private image, the documented GHCR sign-in methods require a classic token with package read scope and an account with access. Azure managed identity alone does not satisfy that requirement. Test token expiry and revocation before adoption.
Prefer ACR for Azure runtimes. Other behaviour, permissions and limits are
**unverified** and untested. The request context is not a versioned
requirements record.

| Requirement | Source | Response | Acceptance and evidence gap |
| --- | --- | --- | --- |
| GH-REQ-001: define registry interfaces and ownership. | GH-SRC-001, GH-SRC-003 | GH-DEC-001, contract. | Registry and consumer owners verify package ownership, client and visibility compatibility. |
| GH-REQ-002: restrict access and protect transfer and stored content. | GH-SRC-001, GH-SRC-002 | GH-DEC-002, and GR-001 and GR-002 as applicable. | Security and network owners test permissions, credential lifecycle, network paths, TLS and provider assurances. |
| GH-REQ-003: trace image provenance and promotion. | GH-SRC-001 | GH-DEC-003. | Release and consumer owners show a recorded digest, provenance and approved pull, where the client supports it. |
| GH-REQ-004: provide recoverable operations. | GH-SRC-001 | GH-DEC-004. | Operations and consumer owners agree retention, recovery, recovery time and point objectives (RTO and RPO), and exercise loss and restoration. |
| GH-REQ-005: manage pull demand, provider limits and costs. | GH-SRC-001 | GH-DEC-004. | Platform and FinOps owners test representative clients, capacity and billing allocation. |

IDs are local to v0.1. Canonical requirements, decision authority, revision and
shared machine-readable traceability are unverified.

## Platform architecture and decisions

The figure follows one private image from publication to use by development or
build tooling. The release record carries the digest chosen for use.

![A build workflow pushes a private image to GitHub Container Registry and records its digest. An external client receives the approved digest and requests that image with read access.](../../diagrams/github-container-registry-private-pull.drawio.svg)

Publishing requires write access to the package. The consumer needs read access
and a network path to the registry. Recording an approval grants neither.
[Editable draw.io source](../../diagrams/github-container-registry-private-pull.drawio).
Figure v0.1, 12 December 2026. This proposed flow illustrates GH-DEC-002 and
GH-DEC-003. The registry platform owner remains unassigned.

Package administration, build credentials and runtime credentials are separate
trust paths. Telemetry and cost records cross provider and operations
boundaries. Verify public exposure, private network connectivity, logging,
identity federation, package immutability and recovery capabilities. Do not
assume them. This is not an Azure Private Link design.

| Component | Role and dependency |
| --- | --- |
| GitHub organisation, registry and package | SaaS artefact storage and access boundary (GH-REQ-001, GH-REQ-002). GitHub lists Docker Image Manifest V2 Schema 2 and Open Container Initiative (OCI) formats. Ownership and visibility choices are unagreed. |
| Build and release | External artefact producer and provenance record (GH-REQ-003). Verify client and permissions. |
| Consumers and network | Pull clients, DNS and egress (GH-REQ-001, GH-REQ-002, GH-REQ-005). Network and consumer owners validate reachability and policy. |
| Identity and operations | Provider identity, credential lifecycle, monitoring, retention and billing (GH-REQ-002, GH-REQ-004, GH-REQ-005). Integration and access review are unverified. |

| Decision | Recommendation and trade-off | Status |
| --- | --- | --- |
| GH-DEC-001 | Assess the GitHub-native registry against ACR for suitable consumers. A SaaS dependency may simplify development integration but changes trust and network boundaries. | Recommended; registry architect unconfirmed. |
| GH-DEC-002 | Restrict package administration, publish and pull separately where supported. Review inherited access and control classic tokens, as set out below. Verify visibility and provider assurances. | Recommended; security and identity owners. |
| GH-DEC-003 | Record provenance and digest, and validate the selected image on pull where supported. Tags alone are not recommended as release evidence. | Recommended; release owner. |
| GH-DEC-004 | Agree retention, recovery, pull demand and cost allocation before onboarding. Resilient copies add governance and operational overhead. | Recommended; operations and FinOps owners. |

### Package access (GH-DEC-002)

Before onboarding a package, the registry owner does one of these:

- Keep inheritance, and review who has access to the linked repository. GitHub
  recommends inheritance because it is simpler to manage.
- Remove inheritance, and grant read, write and admin roles on the package.
  This takes more effort but separates package access from repository access.

An organisation owner can turn off automatic inheritance for new packages.
Package admins can still turn it back on for a package.

Also review which repositories' workflows can write to or administer each
package. Repositories that publish by workflow, or are explicitly connected,
get `admin` on the package automatically. A `GITHUB_TOKEN` with `admin` can
delete or restore packages through the REST API. That ability is in public
preview and subject to change.

### Classic tokens (GH-DEC-002)

Use `GITHUB_TOKEN` in GitHub Actions where it can reach the package. Where you
must use a classic token:

- Hold it on a dedicated non-personal account, limited to the packages it
  needs. Your organisation confirms that provider terms allow this.
- Give pull clients `read:packages` only.
- Name a token owner. Set an expiry and monitor it.
- Store it in an approved managed secret store, such as
  [Key Vault](../../standards/key-vault.md). Restrict access to it.
- Define rotation, revocation and use monitoring. Include what happens when the
  owner leaves or the account loses access, because pulls can stop.
- Never put it in code or unprotected configuration.

These follow the
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) fallback
for services without managed identity.

### Dependencies and related decisions

Landing-zone clients, enterprise identity, network egress, governance and
monitoring are external dependencies. Provider jurisdiction, data handling,
terms, availability and shared responsibility need security and procurement
review.
[ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md)
is ACR-specific and Recommended. It is not a GHCR approval or implementation.

The [pattern catalogue](../../pattern-catalogue.md) lists
the [GHCR operating pattern](../../patterns/containers/ghcr-standard.md) as guidance. Use the [GitHub Container Registry standard](../../standards/github-container-registry.md)
when defining the package access and release process.

## Security and Well-Architected assessment

No threat model or risk acceptance exists.

| Threat | Test or control, and owner |
| --- | --- |
| Package visibility or permissions expose images (GH-REQ-002) | Security and registry owners test authorised and denied access and provider settings. |
| Compromised publish credentials or mutable references substitute images (GH-REQ-002, GH-REQ-003) | Release owners validate provenance, digest and credential rotation. |
| Deletion or service outage prevents pulls (GH-REQ-004) | Operations and consumers test recovery and alternatives. |

GitHub limits deletion and restore (GH-SRC-005):

- You can restore a deleted package only within 30 days. The same package
  namespace and version must still be available.
- You cannot delete a public package if any version has more than 5,000
  downloads. Contact GitHub Support in that case.
- Where a package inherits access, a repository admin can delete it.

Do not rely on restore as your recovery copy. Whether to keep an independent
copy is open (GH-OPEN-005). Residual risks and acceptance authority are
unverified.

| Pillar | Response and gap |
| --- | --- |
| Reliability | GH-REQ-004: agree the provider dependency and recovery design. Restore and outage tests are missing. |
| Security | GH-REQ-002, GH-REQ-003: validate visibility, access and image integrity. Provider assurance and threat review are missing. |
| Cost Optimization | GH-REQ-005: GitHub states that Container registry storage and bandwidth are currently free, with at least one month's notice of any change (GH-SRC-006). Price your plan or seats, GitHub Actions use, enterprise egress and any recovery copy. Price package storage and data transfer if that policy changes. Allocation to consumers is unagreed. |
| Operational Excellence | GH-REQ-004: monitor access, retention, credentials and provider incidents. The [operating runbook](../../runbooks/github-container-registry-operations.md) exists. Its access and recovery checks are untested. |
| Performance Efficiency | GH-REQ-005: check image layers against the 10 GB layer limit and 10 minute upload timeout. Test representative concurrent pulls and network throughput. Other provider limits are unverified. |

## Operating model, deployment and guardrails

| Stage | Action |
| --- | --- |
| Onboarding | The registry owner reviews package ownership, classification and consumer permissions. The consumer provides client, provenance and network needs. |
| Operations | Review access, credentials, usage, retention and provider incidents. |
| Change | Assess package visibility, client and identity compatibility. Test migration and rollback. Preserve needed digests and recovery copies. |
| Offboarding | Revoke grants and tokens. Agree retention, transfer or deletion. |

Support and provider escalation, exception expiry and recovery procedures are
unagreed.

No GHCR component or runnable deployment root has been identified. Engineering
must assess provider tooling, versions, state and tests. Azure Terraform
controls are not assumed to manage the SaaS. Any Azure client resources remain
subject to their own applicable controls.

| Guardrail and requirement | Checkov / OPA and tests / Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, GH-REQ-002 | No GHCR-specific lifecycle coverage identified. Azure Policy cannot be assumed to govern GitHub. | Network and security owners assess external egress, exposure and any exception with expiry. |
| GR-002, GH-REQ-002 | No GHCR-specific lifecycle coverage identified. | Security and policy owners verify provider encryption, transport and credentials, and document unsupported settings and exceptions. |
| GR-003, GH-REQ-005 | The Azure tag requirement applies to taggable Azure resources, not SaaS packages. | The FinOps owner agrees GitHub cost attribution separately and checks Azure client tags. |

The [control inventory](../../../infra/policy-as-code/README.md) records
partial controls for several Azure services and none for GHCR. No GHCR
enforcement or live assignment is inferred.

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Applies to classic tokens and release credentials. Identity owners verify custody, expiry, rotation and revocation. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to images, release records and runtime configuration. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Applies to container images. Release owners compare approved digests, scans and runtime support before rollout. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to images, release records and runtime configuration. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

Azure tag rules remain inapplicable to GitHub packages. The FinOps owner checks external usage and attribution separately.

## Promotion gates and open items

Work through the open items in this order. All are open, and review dates are
unverified.

| Item | Action | Owner | Done when |
| --- | --- | --- | --- |
| GH-OPEN-001 | Agree SaaS eligibility, ownership, targets and data classification. | Registry owner | Each is agreed and recorded. |
| GH-OPEN-003 | Assess external paths, provider terms and exceptions. | Security and network owners | The assessment and any exception are recorded. |
| GH-OPEN-002 | Verify client, identity, other provider limits and recovery behaviour. GH-SRC-003 and GH-SRC-004 were checked 2026-12-08. | Evidence owner | Each is verified or recorded as unverified. |
| GH-OPEN-005 | Decide where an independent image copy is kept, or accept the loss risk. Name who maintains it, and set retention that keeps every deployed or approved digest. | Operations and consumer owners | The decision is recorded, and any copy has been restored in a test. |
| GH-OPEN-004 | Provide diagrams, tooling, control and recovery evidence. | Engineering and operations | The evidence is available for review. |

Recommended gates:

| Gate | Who checks what |
| --- | --- |
| Design | The registry architect checks sources and the contract. |
| Architecture | Architecture, security, procurement, engineering and operations review provider risk, the threat model and exceptions. |
| Deployable | Engineering and operations verify tooling, controls, tests and runbooks. |

Verification of a deployment in a particular environment is separate. All
acceptances are missing. No checks, cloud deployment or approval is recorded.
