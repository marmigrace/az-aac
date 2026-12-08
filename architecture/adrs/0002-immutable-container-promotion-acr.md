---
title: "Immutable container promotion with Azure Container Registry"
status: Recommended
date: "2026-12-07"
decision-makers:
  - "Architecture decision owner (role; confirm before acceptance)"
  - "Container platform owner (role; confirm before acceptance)"
related:
  - "GR-002"
---

# ADR-0002: Immutable container promotion with Azure Container Registry

## Context

Container images need a traceable route from build to deployment across
environments. Rebuilding separately for each environment can make it harder to
show that the deployed artifact is the one that was tested. The repository
needs a generic Azure Container Registry (ACR) reference approach that does not
mistake a tag for a verified artifact identity.

Assumptions: a controlled build process can record an image digest, promotion
can be restricted to approved identities, and each deployment platform can
consume the chosen image by digest. These assumptions need verification for
the actual pipeline and runtime.

Microsoft Learn documents ACR image import and repository operations to lock
images. This ADR does not assume that all ACR content is immutable by default,
that a tag alone is an immutable identity, or that any particular registry
setting is enabled.
Microsoft's [tagging guidance](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version)
recommends unique deployment tags and locking. Promotion by digest is this
repository's recommendation, not a Microsoft mandate.

## Decision drivers

- Promote the same tested artifact between environments rather than rebuilding
  it for each stage.
- Provide a verifiable reference to the artifact selected for deployment.
- Limit accidental replacement or deletion of approved release content.
- Keep release and registry operations auditable and recoverable.

## Decision

Build an image once in an approved build process, record its registry digest
and provenance, and promote that artifact through the required environments.
Deployments must refer to the recorded digest where the target platform
supports digest references. Treat human-readable tags as labels for discovery,
not as the sole evidence of artifact identity.

Use documented ACR import or equivalent controlled copying when promotion
between registries is required, and verify that the destination reference
matches the approved digest before release. Apply ACR repository image locks
to approved release content where they suit the repository's retention and
recovery requirements. Treat locking as an explicit operational control, not
as a claim that every tag or image is immutable by default. Document who may
change lock state, how recovery is authorised, and how retention and cleanup
avoid removing required releases.
Lock both the tag and the manifest of approved content. Review purge tasks and
the permissions to run or change them, because `acr purge --include-locked`
can unlock locked artefacts
([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).

For the private ACR pilot, the one-registry scope does not require a copy.
If separate registries are needed, assess an external copy client over
approved private paths against ACR-managed import with trusted-services
bypass. The module fixes bypass to `None`; changing it needs security
assessment, an authorised engineering change and any required network
exception. Bypass is not private-only traffic and is insufficient on its own:
[import guidance](https://learn.microsoft.com/azure/container-registry/container-registry-import-images)
also sets a limit of 50 manifests per imported image and requires a source ACR's
home-region/global endpoint. Same-tenant import from a source with public
access disabled uses its resource ID; cross-tenant import from such a source
is unsupported. Neither alternative is implemented or tested here; the
[platform assessment](../reference-architectures/containers/azure-container-registry-platform.md#promotion-and-encryption-assessment)
records trade-offs and validation.

Apply [GR-002](../guardrails/GR-002-encryption-and-tls.md) to registry access
and transport. Keep build, promotion, and deployment permissions separate
where practical; use the approved identity and secret-management mechanisms.
ACR permissions depend on [role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview);
actual mode, role assignments and access remain unverified.
This ADR does not prescribe a specific CI system or assert a digital-signature
or content-trust capability.

## Alternatives considered

| Option | Benefits | Trade-offs and reason not selected |
| --- | --- | --- |
| Rebuild the image independently for each environment | Simple environment-local pipeline | The resulting artifacts may differ; it does not directly demonstrate promotion of the tested artifact. |
| Promote and deploy using mutable tags alone | Easy to read and operate | A tag can be changed; the tag alone is insufficient to identify the exact tested artifact. |
| Promote by recorded digest, with controlled ACR locks where appropriate | Preserves a traceable artifact reference and can reduce accidental change or deletion | Requires digest recording, verification, release permissions, retention planning, and documented lock operations. Selected as the preferred process. |

## Consequences

### Positive

- A deployment can be traced to a recorded content digest across stages.
- Promotion avoids relying on independently rebuilt environment-specific
  images.
- Explicit locks can add a layer of protection for selected release content.

### Negative and risks

- Pipelines and operators must capture and verify digests and handle promotion
  failures.
- Locks can complicate cleanup and recovery if retention and authorised
  changes are not designed.
- A digest identifies content but does not by itself establish who built it,
  whether it is safe, or whether the source and build process are trustworthy.

## Follow-up

- [ ] Container platform owner: define repository layout, release lifecycle,
  permissions, lock and unlock authority, retention, and recovery procedures.
- [ ] Build and release owner: record artifact digest and provenance, verify
  promoted digest, and ensure deployment inputs use the approved reference.
- [ ] Security owner: review registry access and the identity and provenance
  controls for the selected build and deployment systems; assess any
  required network exception without assuming approval.
- [ ] Terraform and policy owners: align implementation and validation with
  GR-002; do not infer implementation from this decision.

## Assumptions and constraints

- The selected deployment system and ACR configuration must support the
  required digest-based workflow; validate this before adoption.
- Lock behaviour and its operational implications must be checked against the
  current ACR documentation and tested in a non-production registry.
- This decision makes no claim that ACR is universally immutable, that a lock
  cannot be changed through authorised operations, or that a tag is a
  cryptographic identity.

## Sources

- Microsoft Learn: [Import container images to a container registry](https://learn.microsoft.com/azure/container-registry/container-registry-import-images).
- Microsoft Learn: [Lock a container image in an Azure container registry](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock).
- Microsoft Learn: [Tag and version container images](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version);
  [ACR built-in roles](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview).
- The independent evidence-verifier checked the import restrictions, tagging
  recommendations and role-mode-dependent permissions on 2026-12-08. This
  documentation review does not verify a pipeline, deployment or approval.
- The image lock source, including the purge behaviour, was opened and checked
  2026-12-08. The behaviour has not been tested.
