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
environments. If each environment rebuilds the image, it is harder to show that
the deployed image is the tested one. A tag does not prove which image it is.
Release and registry operations also need to be auditable and recoverable.

This decision assumes the points below. Verify them for the actual pipeline and
runtime.

- A controlled build process can record an image digest.
- Promotion can be restricted to approved identities.
- Each deployment platform can deploy the image by digest.

Microsoft Learn documents image import and image locks in Azure Container
Registry (ACR). Its
[tagging guidance](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version)
recommends unique deployment tags and locking. ACR content is not all immutable
by default, and this ADR does not assume any registry setting is on.

## Options

| Option | For | Against |
| --- | --- | --- |
| Rebuild the image for each environment | Simple pipeline in each environment | The results can differ. It does not show that the tested image was promoted. |
| Promote and deploy by mutable tag only | Easy to read and operate | A tag can change, so it cannot identify the tested image. |
| Promote by recorded digest, with ACR locks where they suit | Keeps a traceable reference and can reduce accidental change or deletion | Needs digest recording, verification, release permissions, retention planning and lock procedures. |

## Decision

Build an image once, then promote that same image by its recorded digest.
Promotion by digest is a repository recommendation, not a Microsoft mandate.

- Record the digest and provenance in an approved build process.
- Deploy by digest where the target platform supports it. Use tags for
  discovery, not as the only proof of identity.
- To promote between registries, use ACR import or another controlled copy.
  Verify that the destination matches the approved digest before release.
- Lock approved release content where retention and recovery needs allow. Lock
  both the tag and the manifest.
- Keep build, promotion and deployment permissions separate where practical.
  Use approved identity and secret management.

This ADR does not choose a CI system or claim any digital signature or content
trust capability. The
[container registry standard](../container-registry.md) says what each
registry must have. [GR-002](../all-resources/GR-002-encryption-and-tls.md)
applies to encryption and transport, and
[GR-004](../all-resources/GR-004-identity-and-authentication.md) applies to
registry access alongside ACR-STD-004 and ACR-STD-005 (legacy GR-002 registry
checks cover the administrator account flag only during migration).

## Consequences

Benefits:

- You can trace a deployment to one content digest across stages.
- Environments do not depend on separately rebuilt images.
- Locks add protection for selected releases.

Costs and risks:

- Pipelines and operators must capture and verify digests and handle failed
  promotions.
- Locks can complicate cleanup and recovery. Decide who may change lock state,
  how recovery is authorised and how cleanup keeps required releases.
- `acr purge --include-locked` can unlock locked artefacts
  ([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
  Review purge tasks and who can run or change them.
- A digest identifies content. It does not show who built it, whether it is
  safe, or whether the source and build can be trusted.
- ACR permissions depend on the
  [role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview).
  The actual mode, role assignments and access are unverified.

### Copying between private registries

The private ACR pilot has one registry, so it needs no copy. If you need
separate registries, compare two options:

- an external copy client over approved private paths
- ACR-managed import with trusted-services bypass

The module fixes bypass to `None`. Changing it needs a security assessment, an
authorised engineering change and any required network exception. Bypass is not
private-only traffic and is not enough on its own.

The [import guidance](https://learn.microsoft.com/azure/container-registry/container-registry-import-images)
also sets these limits:

- Each imported image can have at most 50 manifests.
- Import needs the source registry's home-region or global endpoint.
- Same-tenant import from a source with public access disabled uses its
  resource ID.
- Cross-tenant import from such a source is unsupported.

Neither option is implemented or tested here. The
[platform assessment](../../reference-architectures/containers/azure-container-registry-platform.md#promotion-and-encryption-assessment)
records trade-offs and validation.

Follow-up:

- [ ] Container platform owner: define repository layout, release lifecycle,
  permissions, lock and unlock authority, retention and recovery.
- [ ] Build and release owner: record digest and provenance, verify the promoted
  digest, and deploy the approved reference.
- [ ] Security owner: review registry access, identity and provenance controls,
  and assess any network exception without assuming approval.
- [ ] Terraform and policy owners: align implementation and validation with
  GR-002. Do not infer implementation from this ADR.

Before adoption, confirm that the deployment system and ACR support the digest
workflow. Check lock behaviour against current documentation and test it in a
non-production registry. Authorised operations can still change a lock.

## Sources

- Microsoft Learn: [Import container images to a container registry](https://learn.microsoft.com/azure/container-registry/container-registry-import-images).
- Microsoft Learn: [Lock a container image in an Azure container registry](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock).
- Microsoft Learn: [Tag and version container images](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version),
  [ACR built-in roles](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview).
- The independent evidence-verifier checked the import restrictions, tagging
  recommendations and role-mode-dependent permissions on 2026-12-08. This
  documentation review does not verify a pipeline, deployment or approval.
- The image lock source, including the purge behaviour, was opened and checked
  2026-12-08. The behaviour has not been tested.
