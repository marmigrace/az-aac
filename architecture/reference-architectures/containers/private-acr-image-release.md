---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Private registry and controlled image release

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Uses a buildable pattern, security review finding unresolved, not verified end-to-end. ACR and networking work is partial and not yet verified end to end |
| Version | 0.5 |
| Domain | Containers, with networking, security and governance dependencies |
| Owner | Container platform owner. Build/release and workload owners to confirm |
| Last reviewed | 2026-12-08 (11 December 2026 Azure component test linked). Standalone registry tested, private connectivity and end-to-end integration validation outstanding |

## Summary

This is a short reference design for releasing container images through one
private Premium Azure Container Registry (ACR). You build an image once, record
its digest, approve that digest and deploy it.

- A **digest** is the `sha256:` value that identifies the image content. A tag
  is a movable label.
- **Provenance** is the record of where the image came from, such as the source
  revision, base image digest and build record.

Use it if you need to trace a tested image to a deployment and can supply the
private network, DNS, identities, build, release and runtime yourself. The [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) records the component settings. The complete release path still needs a workload test.

Before you create the registry, decide:

1. how you build and push images over a private path.
2. which pipeline scans images and which severity blocks a release.
3. whether you need a customer-managed encryption key (CMK).
4. whether you need to copy images between registries.

Then follow the [workload validation checklist](#workload-validation-checklist).

The [golden component pattern](../../patterns/containers/private-acr.md) owns
the registry contract and guardrail (GR) mapping. The
[Container Registry standard](../../standards/container-registry.md) lists what
every registry must meet. Private connectivity, DNS, identity, build, release
and runtime are externally provided, not Terraform deliverables of this design.
Architecture decision record (ADR)
[ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md)
is **Recommended**, not accepted or implemented.

## Scope and assumptions

Intended use: a workload needs to trace a tested image to a deployment without
rebuilding it for each stage. This assumes the release system can record
provenance and a digest, and the runtime can pull by digest. Both assumptions
require testing.

One registry is in scope. Other registries, and any copying between them, are
external. The build system, application, runtime, network, DNS, identities,
role-based access control (RBAC), policy and operational services are out of
component scope.

Do not use the [pattern](../../patterns/containers/private-acr.md#when-not-to-use)
if you need public access, CMK, geo-replication or more than one registry from
it. Do not use it if your promotion path depends on Azure-managed import with
this registry. Do not use it if you assume hosted `az acr build` or service-side
scanning will work. For wider registry design, see the
[ACR platform reference architecture](azure-container-registry-platform.md).

## Workload requirements

| Requirement | Target / evidence |
| --- | --- |
| Availability and recovery | The workload owner sets targets, region and recovery procedures (TBD). One registry does not establish a recovery design. |
| Security and compliance | Validate all registry and external paths against [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). |
| Artifact traceability | Recommended ADR-0002: build once, record digest and provenance, verify any copy, and deploy by approved digest where supported. |
| Performance and cost | Pull demand, Premium and private connectivity costs and budget are TBD. Validate against workload needs. |
| Operations | Name platform, network, security, release and workload owners. Monitoring and on-call arrangements are TBD. |

## Architecture

### Logical flow and boundaries

Follow the digest from the build runner through release approval to deployment.
The build and runtime clients also need a private path to the registry.

![The build runner records the pushed digest. The release system approves that digest, and the runtime pulls it through a private endpoint.](../../diagrams/private-acr-image-release.drawio.svg)

The registry stores image content. The release record identifies which digest the workload may deploy. The adopting team supplies private connectivity and identities, including access for a release process that reads or locks images. [Editable draw.io source](../../diagrams/private-acr-image-release.drawio).

Platform owners supply the private endpoint, network and DNS for each client
path. Premium supports Private Link. Registry and data endpoint DNS records must
resolve correctly for the intended clients. Disabling public registry access is
a separate action from creating the endpoint. See
[ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints).
Identity and RBAC are separate access controls, not substitutes for network
isolation. None of these dependencies is provisioned or tested here.

### Build, push and scan on the private baseline

The module disables public network access and sets the trusted-services bypass
to `None`. That bypass is the setting that lets certain trusted Azure services
through the registry's network restrictions. As a result:

- Services that depend on the trusted-services bypass lose that route. Microsoft's guidance differs for Defender agentless scanning. Verify an assessment for the actual private digest with bypass disabled. See the [two source statements](azure-container-registry-platform.md#effects-of-the-private-baseline).
- `az acr build` no longer works without a dedicated agent pool or a firewall
  opening.
- Agents managed by Azure DevOps cannot use private endpoints, so Azure
  Pipelines needs a self-hosted agent with network line of sight.

See [ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints).

The build/release owner should choose the build path with the network and
security owners. No option is supplied or tested here.

| Option | When to assess it | Trade-off and limits |
| --- | --- | --- |
| Self-hosted build client or pipeline agent with private line of sight | You want a path that does not depend on a preview feature | You operate and patch it, and supply its identity, DNS and routes. |
| [ACR Tasks dedicated agent pool](https://learn.microsoft.com/en-us/azure/container-registry/tasks-agent-pools) | You want Azure to maintain the build machines | **Preview**, under supplemental terms of use. Premium only, Linux nodes only and limited to listed regions. Billed on pool allocation. |
| Firewall opening for hosted `az acr build` | Not part of this baseline | IP rules apply to the public endpoint, and disabling it [overrides them](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-access-selected-networks). This needs public access limited to selected IP ranges, an authorised change, and a GR-001 assessment and exception. No opening is approved. |

**Scan in the build pipeline.** The standard line
[ACR-STD-009](../../standards/container-registry.md) requires a Microsoft
Defender for Cloud CLI scan of each image before release. Findings above a
severity the security owner sets block release. Its only listed exception is a
non-production environment where the security owner accepts the risk. No
pipeline is supplied or tested. See the
[runbook](../../runbooks/acr.md#release-an-image) and the
[open points](azure-container-registry-platform.md#effects-of-the-private-baseline).

### Components and pattern

| Workload requirement | Component / role | Readiness and dependency |
| --- | --- | --- |
| Private registry baseline | [Private ACR pattern](../../patterns/containers/private-acr.md): one Premium registry, public access, admin and anonymous pull disabled, trusted-services bypass `None`, mandatory tags | Module and single-service root exist, with partial controls. The [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) covered the registry. Private client connectivity and image release still need testing. Operators supply name, location, resource group and approved tag values. |
| Private connectivity | External network, private endpoint and DNS | The network owner must design, operate and test client resolution and reachability. |
| Approved release | External build and release systems | The build/release owner records digest and provenance, approves release and verifies any destination digest. |
| Deployment | External runtime and identities | Workload and identity owners configure least-privilege access and prove digest-based pulls. |

### Workload flows

**Protect every deployable digest first.** Deleting a manifest stops pulls by
its digest. Assume deletion cannot be
[undone](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-delete).

- Do not apply untagged-manifest retention (a preview) or purge to content that
  systems pull by digest.
- Give every digest that is still deployable a unique tag, and set
  `delete-enabled` to false on both the tag and the manifest. A tag alone does
  not protect it.
- Recovery is possible only if the
  [soft delete preview](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-soft-delete-policy)
  was already enabled, and only within its retention period. The module does not
  set it.

See [release and artefact protection](azure-container-registry-platform.md#release-and-artefact-protection)
and [recovery](azure-container-registry-platform.md#recovery).

Release an image:

1. Capture the manifest digest returned by the build and push operation. Record
   the registry, repository, digest and build revision together. Confirm that
   the manifest exists by querying the registry with that digest:

   ```bash
   az acr manifest show-metadata -r <registry> -n "<repository>@<digest>" --query digest -o tsv
   ```

   Compare the returned digest with the build record. A lookup by tag can
   resolve to a different build if the tag moves.
2. Scan the image identified by the recorded digest. The release owner checks
   that the scan subject matches the build record before approving that same
   digest for deployment. Stop if the digest differs or the evidence is missing.

3. Lock both the tag and the manifest of the approved content by setting
   `write-enabled` to false, which also blocks deletion
   ([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
   Restrict who can move the release tag. Check that the locked tag resolves
   to the approved digest and stop on a mismatch. Test who can unlock the
   content and whether cleanup excludes it.
4. Deploy by the approved digest. The runtime resolves the registry over its
   approved private path and authenticates with its assigned identity. Record
   deployment evidence and investigate failures.

Withdraw a bad digest:

1. Set `read-enabled` to false on the affected manifest. This prevents pulls and
   keeps the content for investigation. Test that a pull fails.
2. Redeploy each consumer to the previous approved digest, after confirming it
   is still present and locked. Blocking pulls does not stop running containers,
   and some hosts keep cached images.

See [withdrawing a bad digest](azure-container-registry-platform.md#release-and-artefact-protection)
and [runbook rollback](../../runbooks/acr.md#rollback). These steps are untested.

This flow does not automate copying, lock management, digest verification or
immutable promotion. A digest is not evidence of trusted origin or security.

### Copying between registries

Skip this with one registry. A second registry is outside this component.

- **ACR-managed
  [import](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images):**
  a network-restricted source or target requires the trusted-services bypass.
  The module fixes it to `None`, so import involving this registry is blocked.
  A change needs security assessment, an authorised engineering change and any
  required guardrail exception. Bypass is not private-only traffic, and bypass
  alone is insufficient because source, tenant and manifest limits also apply.
- **External controlled-copy client:** assess a client with approved private
  paths to both registries. Verify DNS, connectivity, pull and push permissions,
  intermediate storage and digest preservation.

Document the scope, compensating controls, approver and review or expiry of any
required exception. None is approved. For either option, compare the destination
digest with the approved digest and stop on a mismatch. The
[platform assessment](azure-container-registry-platform.md#promotion-and-encryption-assessment)
records the limits and trade-offs.

## Workload-specific design decisions

| Area | Decision and operational responsibility |
| --- | --- |
| Topology and boundaries | The network owner approves segmentation, endpoint, DNS, ingress, egress and client paths. Test both approved access and expected denials. |
| Identity and access | The identity owner supplies least-privilege build, release and runtime identities and assignments, separated where practical. Verify the selected [role assignment mode](azure-container-registry-platform.md#identity-and-access), which decides which roles apply and whether access can be limited to named repositories. Prefer managed identity where supported. Use no shared admin account. |
| Data and traffic | Recommend service-managed encryption by default, with CMK only for documented regulatory, contractual or risk requirements under GR-002. ACR encrypts images at rest by default and offers CMK only at registry creation ([ACR encryption and keys](https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys)). The module does not support CMK. Assess requirements before creation, and coordinate an alternative and key operations if needed. |
| Transport | ACR [supports access over HTTPS](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro#container-registry-security-and-access), but a specific minimum TLS (Transport Layer Security) version is unverified. The security owner verifies deployed encryption and the approved TLS baseline on actual paths, including external dependencies, and documents any approved exception. |
| Resilience and recovery | Platform and workload owners define targets, artifact retention, an image restore source, recovery and exercises. No redundancy or recovery target is claimed. |
| Operations and monitoring | Owners monitor registry access, failed pulls, connectivity, drift and release failures, and define escalation, audit retention and lock/unlock authority. Registry logs need a diagnostic setting configured outside this component ([ACR-STD-006](../../standards/container-registry.md)). The component supplies none. |
| Cost and performance | Cost drivers include Premium, private connectivity, storage growth from retained digests, build or copy compute, scanning, diagnostic logs and any extra registry. Amounts and budget are your inputs. Test expected pull load and capacity before selection. |

## Well-Architected Framework alignment

This is a preliminary workload assessment, not evidence of compliance.

| Pillar | Intended approach | Gap |
| --- | --- | --- |
| Reliability | Define and exercise recovery of required images and access paths. | Targets and recovery design TBD. |
| Security | Private access, least privilege and digest-based release. | External dependencies and control evidence unverified. Scan pipeline not built. Rescanning of released images not shown. |
| Cost Optimization | Mandatory tags and reviewed Premium capacity. | Budget and cost attribution TBD. |
| Operational Excellence | Named release and platform responsibilities. | Monitoring, runbook testing and staffing TBD. The [runbook](../../runbooks/acr.md) is untested. |
| Performance Efficiency | Validate concurrent pulls and network paths. | Workload load and test results TBD. |

## Alternatives and variants

| Alternative | When it may fit | Trade-off |
| --- | --- | --- |
| Another registry | Different runtime, identity or network requirements. See the [selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md). | Requires separate architecture and guardrail assessment. |
| Separate registries for stages | Isolation requirements justify external registries and controlled copying | Additional cost, permissions and destination digest verification. The fixed `None` bypass blocks Azure-managed import involving this restricted registry. Outside this component's one-registry scope. |
| Tags alone for release | Not selected | Tags are labels and do not by themselves prove the approved artifact. |

## Deployment composition

**Deleting the registry deletes its images.** Changing `name`, `location` or
`resource_group_name` replaces the registry. Image locks do not protect the
registry itself. The module sets `prevent_destroy`, but that does not stop
deletion in the portal, CLI or API, or after you remove the module block. The
module has no delete lock input. Apply a `CanNotDelete` lock, owned outside the
module ([ACR-STD-007](../../standards/container-registry.md)). Read
[protect the registry from deletion](../../runbooks/acr.md#protect-the-registry-from-deletion)
before you create one, including a test registry.

**Do not assign the
[GR-002 admin policy](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json)
until its finding is resolved.** An independent read-only
security review reported that it uses `notEquals false`. With a Deny effect, it
may deny requests that omit the admin property, even if a service default would
otherwise apply.
This is an unverified omission/default issue, not an observed cloud result, and
the reviewer ran no tests. Before assignment, the policy owner must evaluate
omitted, explicitly false and explicitly true values in non-production Azure
across supported API versions and intended request paths. Then record and
resolve the finding.

The [component](../../../infra/terraform/modules/containers/container-registry/README.md)
and [single-service example root](../../../infra/terraform/examples/container-registry/README.md)
exist. The root calls the module, not other service modules. It requires a
subscription ID in addition to the registry inputs and does not provide network,
identity or policy assignments. See the pattern for its interface, entrypoint,
state precautions and validation evidence. The
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
provides the base network. It does not compose this release path. Keep cross-domain composition in the landing zone and avoid sibling module calls.

The [ACR controls](../../../infra/policy-as-code/ACR.md) cover only portions of
GR-001, GR-002 and GR-003, with no Azure Policy assignments or Azure evaluation.
Check a plan with `infra/policy-as-code/acr/scan_plan.py` and the expected
registry addresses, not with either policy engine alone. An engine run alone can
pass without checking any registry.

Local mock and fixture tests are listed in the
[pattern test report](../../patterns/containers/private-acr.md#tests-and-validation),
alongside the [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md). The kit did not publish an image or deploy a consumer. Network, identity, release and runtime owners must
supply and validate their own dependencies. Coordinate through the repository
owner with engineering, security and operational owners to review final evidence
and update gaps and readiness.

## Workload validation checklist

Before you create the registry:

- [ ] Confirm ADR status, requirements, owners, regional support and costs.
- [ ] Decide whether CMK is required. It cannot be added through this module.
- [ ] Choose the registry name, region, resource group and approved tag values.
- [ ] Choose the build client with private line of sight, and record any preview
      or exception it needs.
- [ ] Set the scan severity that blocks release, and plan the Defender for Cloud
      CLI scan in the pipeline, or record the ACR-STD-009 exception.
- [ ] If images must be copied, decide whether to seek an authorised change to
      the fixed import bypass, or test a controlled-copy alternative and its
      prerequisites. Record the security decision.

Deploy:

- [ ] Run `scan_plan.py` on the saved plan with the expected registry addresses.
- [ ] Apply the `CanNotDelete` lock and the diagnostic setting.
- [ ] Before assigning GR-002, evaluate its omission/default behaviour in
      non-production Azure across supported API versions. Record results.

Verify afterwards:

- [ ] Verify registry settings and all three guardrail lifecycle mappings,
      including tests, policy assignment, scope and effect. Record gaps.
- [ ] Test approved and denied network paths, registry and data endpoint DNS,
      the required TLS baseline and identity access from representative build,
      release and runtime clients.
- [ ] Record build provenance and digest, verify any copied digest, reject a
      mismatch and demonstrate runtime pull by the approved digest.
- [ ] Confirm that no retention policy or purge task can delete a deployable
      digest, and test withdrawal of a bad digest.
- [ ] Exercise retention, lock/unlock, monitoring and recovery procedures.
      Record results and exceptions.
- [ ] Review the workload's Well-Architected gaps and current Microsoft Learn
      sources. Record date, revision and evidence.

## Limitations and operational responsibilities

The design is not production-ready or a claim that every control is
implemented. A private endpoint alone does not establish DNS, routing or
authorisation. Operators own integrations, lifecycle controls and exception
approvals.

Image locks are operational protection that this component does not set or
enforce. Tag and manifest attributes are distinct, so lock both. Locks are
reversible and do not guarantee irreversible immutability. Test the intended
protections and authorised unlock procedures. Review purge tasks and
permissions, because `acr purge --include-locked` can unlock locked artefacts.
See [ACR image locking](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock).

The one-registry scope does not establish multi-region recovery or a complete
promotion pipeline.

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Conditional on keys, secrets, certificates and protected state. Security owners verify custody, rotation and recovery for each dependency. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to images, release records and runtime configuration. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Applies to container images. Release owners compare approved digests, scans and runtime support before rollout. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to images, release records and runtime configuration. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Related artefacts and Microsoft Learn

- [Pattern and guardrail lifecycle evidence](../../patterns/containers/private-acr.md).
- [Container Registry standard](../../standards/container-registry.md) and
  [ACR platform reference architecture](azure-container-registry-platform.md).
- [Runbook](../../runbooks/acr.md),
  [sample workload design](../../workload-designs/acr-sample.md) and
  [resource standard](../../standards/container-registry.md).
- [ADR-0002, Recommended](../../standards/decisions/0002-immutable-container-promotion-acr.md) and
  [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn: [ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints),
  [authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication),
  [image import](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images),
  [encryption and keys](https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys),
  [image locking](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock),
  [dedicated agent pools](https://learn.microsoft.com/en-us/azure/container-registry/tasks-agent-pools),
  [IP network rules](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-access-selected-networks),
  [delete images](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-delete),
  [soft delete](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-soft-delete-policy),
  [Well-Architected pillars](https://learn.microsoft.com/azure/well-architected/pillars).
- Evidence-verifier findings supplied on 2026-12-08 verify the specific
  Private Link, private DNS, public-access separation, import bypass,
  at-rest encryption, HTTPS support and lock statements carried over from
  version 0.4 against the cited Microsoft sources. Deployment, control coverage, other
  linked claims and a minimum TLS version remain unverified. Cited sources were
  opened and checked 2026-12-08.
- The build option, IP rule, deletion and image lock statements added in version
  0.5 were read against their Microsoft Learn pages on 2026-12-08 by the author
  of that revision. This is not an independent verification.
