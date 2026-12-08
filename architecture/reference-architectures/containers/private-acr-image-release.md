---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private registry and controlled image release

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; uses a buildable pattern, security review finding unresolved, not verified end-to-end. ACR and networking work is partial and not yet verified end to end |
| Version | 0.4 |
| Domain | Containers; networking, security and governance dependencies |
| Owner | Container platform owner; build/release and workload owners to confirm |
| Last reviewed | 2026-12-08; local results reported, Azure and integration validation outstanding |

## Summary

This thin reference describes a recommended release flow around one private
Premium Azure Container Registry. The
[golden component pattern](../../patterns/containers/private-acr.md) owns the
registry contract and guardrail mapping. Private connectivity, DNS, identity,
build, release and runtime are externally provided, not Terraform deliverables
of this design. [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md)
is **Recommended**, not accepted or implemented.

## Scope and assumptions

Intended use: a workload needs to trace a tested image to a deployment without
rebuilding it for each stage. The release system can record provenance and a
digest; the runtime can pull by digest. Both assumptions require testing.
One registry is in scope; other registries and any copying between them are
external. Build system, application, runtime, network, DNS, identities, RBAC,
policy and operational services are out of component scope.

## Workload requirements

| Requirement | Target / evidence |
| --- | --- |
| Availability and recovery | Targets, region and recovery procedures TBD by workload owner; one registry does not establish a recovery design. |
| Security and compliance | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md) and [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md); validate all registry and external paths. |
| Artifact traceability | Recommended ADR-0002: build once, record digest and provenance, verify any copy, and deploy by approved digest where supported. |
| Performance and cost | Pull demand, Premium and private connectivity costs and budget TBD; validate against workload needs. |
| Operations | Named platform, network, security, release and workload owners; monitoring and on-call arrangements TBD. |

## Architecture

### Logical flow and boundaries

```text
External build/release boundary                Private access boundary
  Build + record digest/provenance
       | approved push / controlled release
       v
  [Private network + DNS, externally provided] --> [One Premium ACR]
       ^                                             |
       |                                             | approved image digest
  [Runtime identity + runtime, externally provided] <-+
```

The arrows represent intended logical access, not provisioned routes. Platform
owners supply private endpoint, network and DNS for each client path.
Premium supports Private Link; registry and data endpoint DNS records must
resolve correctly for the intended clients. Disabling public registry access
is a separate action from creating the endpoint. See
[ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints).
Identity and RBAC are separate access controls, not substitutes for network
isolation. None of these dependencies is provisioned or tested here.

With public network access disabled and the trusted-services bypass set to
`None`, trusted Azure services, including Defender for Cloud, are also
blocked, and `az acr build` no longer works without a dedicated agent pool or
a firewall option
([ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)).
The build path in this flow and any image scanning must be designed around
this. Neither is supplied or tested here.

### Components and pattern

| Workload requirement | Component / role | Readiness and dependency |
| --- | --- | --- |
| Private registry baseline | [Private ACR pattern](../../patterns/containers/private-acr.md): one Premium registry, public access, admin and anonymous pull disabled, trusted-services bypass `None`, mandatory tags | Module and single-service root exist; partial controls exist. Overall pattern buildable, with no Azure deployment or end-to-end evidence. Operators supply name, location, resource group and approved tag values. |
| Private connectivity | External network, private endpoint and DNS | Network owner must design, operate and test client resolution and reachability. |
| Approved release | External build and release systems | Build/release owner records digest and provenance, approves release and verifies any destination digest. |
| Deployment | External runtime and identities | Workload and identity owners configure least-privilege access and prove digest-based pulls. |

### Workload flows

1. The build system builds once, records the image digest and provenance, and
   pushes through its approved, authenticated path. Release approval refers to
   the recorded digest; tags are discovery labels, not proof of identity.
2. The release system promotes the approved artifact without rebuilding.
   Promotion between registries, if needed, is external. For
   [ACR import](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images),
   a network-restricted source or target requires trusted-services network
   bypass. The module fixes bypass to `None`, blocking Azure-managed import
   involving this restricted registry under the baseline. A change requires
   security assessment, an authorised engineering change and any required
   guardrail exception; bypass is not equivalent to private-only traffic.
   Bypass alone is insufficient; the
   [platform assessment](azure-container-registry-platform.md#promotion-and-encryption-assessment)
   records import limits and source and tenant restrictions.
   Alternatively assess an external controlled-copy client over approved
   private paths to both registries and verify DNS, connectivity, pull/push
   permissions, intermediate storage and digest preservation. Document any
   required exception's scope, compensating controls, approver and review or
   expiry; none is approved. See the
   [platform assessment](azure-container-registry-platform.md#promotion-and-encryption-assessment).
   For either option, compare the destination digest with the approved digest
   and stop on mismatch.
3. The external runtime resolves and accesses the registry over its approved
   private path, authenticates with its assigned identity and pulls the
   approved digest. Record deployment evidence and investigate failures.

The single-registry flow does not imply that copying, lock management, digest
verification or immutable promotion is automated. A digest is not evidence of
trusted origin or security.

## Workload-specific design decisions

| Area | Decision and operational responsibility |
| --- | --- |
| Topology and boundaries | Network owner approves segmentation, endpoint, DNS, ingress/egress and client paths; test both approved access and expected denials. |
| Identity and access | Identity owner supplies least-privilege build, release and runtime identities and assignments, separated where practical; verify the selected ACR role mode. Prefer managed identity where supported; no shared admin account. |
| Data and traffic | Recommend service-managed encryption by default, with CMK only for documented regulatory, contractual or risk requirements under GR-002. ACR encrypts images at rest by default and offers CMK only at registry creation; see [ACR encryption and keys](https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys). The module does not support CMK; assess requirements before creation and coordinate an alternative and key operations if needed. ACR [supports access over HTTPS](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro#container-registry-security-and-access), but a specific minimum TLS version is unverified. Security owner verifies deployed encryption and the approved TLS baseline on actual paths, including external dependencies, and documents any approved exception. |
| Resilience and recovery | Platform and workload owners define targets, artifact retention, recovery and exercises. No redundancy or recovery target is claimed. |
| Operations and monitoring | Owners monitor registry access, failed pulls, connectivity, drift and release failures; define escalation, audit retention and lock/unlock authority. |
| Cost and performance | Premium and private connectivity add cost; test expected pull load and capacity before selection. |

## Well-Architected Framework alignment

This is a preliminary workload assessment, not evidence of compliance.

| Pillar | Intended approach | Gap |
| --- | --- | --- |
| Reliability | Define and exercise recovery of required images and access paths. | Targets and recovery design TBD. |
| Security | Private access, least privilege and digest-based release. | External dependencies and control evidence unverified. |
| Cost Optimisation | Mandatory tags and reviewed Premium capacity. | Budget and cost attribution TBD. |
| Operational Excellence | Named release and platform responsibilities. | Monitoring, runbooks and staffing TBD. |
| Performance Efficiency | Validate concurrent pulls and network paths. | Workload load and test results TBD. |

## Alternatives and variants

| Alternative | When it may fit | Trade-off |
| --- | --- | --- |
| Another registry | Different runtime, identity or network requirements; see [selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md) | Requires separate architecture and guardrail assessment. |
| Separate registries for stages | Isolation requirements justify external registries and controlled copying | Additional cost, permissions and destination digest verification; the fixed `None` bypass blocks Azure-managed import involving this restricted registry. Outside this component's one-registry scope. |
| Tags alone for release | Not selected | Tags are labels and do not by themselves prove the approved artifact. |

## Deployment composition

The [component](../../../infra/terraform/modules/containers/container-registry/README.md)
and [single-service example root](../../../infra/terraform/examples/container-registry/README.md)
exist. The root calls the module, not other service modules; it requires a
subscription ID in addition to the registry inputs and does not provide
network, identity or policy assignments. See the pattern for its interface,
entrypoint, state precautions and validation evidence. The
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
remains a scaffold; cross-domain composition belongs there when available,
not in sibling module calls.

The tag engineer reported 8 Terraform mock, 11 OPA, 3 Checkov and 16 scanner
tests passing, and the whitespace fixture failing as expected. The requester
independently reported 16 scanner, 11 OPA and 3 Checkov Python unit tests
passing on the current working tree; no commit or tested revision was
provided. This author did not rerun them.
Historically, engineering reported Terraform validation, five mock-provider
tests, six OPA tests and Checkov fixture tests passing. See the
[pattern test report](../../patterns/containers/private-acr.md#tests-and-validation)
for further historical results and outstanding evidence. The
[ACR controls](../../../infra/policy-as-code/ACR.md) cover only portions of
GR-001/002/003, with no Azure Policy assignments or Azure evaluation. No Azure
deployment has been reported. An independent read-only security review
reported that the custom [GR-002 admin definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json)
uses `notEquals false`; with a Deny effect it may deny requests omitting the
admin property even if a service default would otherwise apply. This is an
unverified omission/default issue, not an observed cloud result; the reviewer
ran no tests. Before assignment, the policy owner must evaluate omitted,
explicitly false and explicitly true values in non-production Azure across
supported API versions and intended request paths, then record and resolve the
finding. Integration validation remains pending. Network, identity, release
and runtime owners must supply and validate their own dependencies. Coordinate
through the repository owner with engineering, security and operational owners
to review final evidence and update gaps and readiness.

## Workload validation checklist

- [ ] Confirm ADR status, requirements, owners, regional support and costs.
- [ ] Verify registry settings and all three guardrail lifecycle mappings,
      including tests, policy assignment, scope and effect; record gaps.
- [ ] Before assigning GR-002, evaluate its omission/default behaviour in
      non-production Azure across supported API versions; record results.
- [ ] Test approved and denied network paths, registry and data endpoint DNS,
      the required TLS baseline and identity access from representative build,
      release and runtime clients.
- [ ] Decide whether to seek an authorised change to the fixed import bypass,
      or test a controlled-copy alternative and its prerequisites; record
      the security decision.
- [ ] Record build provenance and digest; verify any copied digest, reject a
      mismatch and demonstrate runtime pull by the approved digest.
- [ ] Exercise retention, lock/unlock, monitoring and recovery procedures;
      record results and exceptions.
- [ ] Review the workload's Well-Architected gaps and current Microsoft Learn
      sources; record date, revision and evidence.

## Limitations and operational responsibilities

The design is not production-ready or a claim that every control is
implemented. A private endpoint alone does not establish DNS, routing or
authorisation. Operators own integrations, lifecycle controls and exception
approvals. Locking approved content is optional operational protection: tag
and manifest attributes are distinct, and locks are reversible. Test the
intended protections and authorised unlock procedures; they do not guarantee
irreversible immutability. Lock both the tag and the manifest. Review purge
tasks and permissions, because `acr purge --include-locked` can unlock locked
artefacts. See [ACR image locking](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock).
The one-registry scope does not establish
multi-region recovery or a complete promotion pipeline.

## Related artefacts and Microsoft Learn

- [Pattern and guardrail lifecycle evidence](../../patterns/containers/private-acr.md).
- [Runbook](../../runbooks/acr.md),
  [sample workload design](../../workload-designs/acr-sample.md) and
  [requirement register](../../requirements/acr.yaml).
- [ADR-0002, Recommended](../../adrs/0002-immutable-container-promotion-acr.md);
  [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn: [ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints),
  [authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication),
  [image import](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images),
  [encryption and keys](https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys),
  [image locking](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock),
  [Well-Architected pillars](https://learn.microsoft.com/azure/well-architected/pillars).
- Evidence-verifier findings supplied on 2026-12-08 verify the specific
  Private Link, private DNS, public-access separation, import bypass,
  at-rest encryption, HTTPS support and lock statements above against the
  cited Microsoft sources. Deployment, control coverage, other linked claims
  and a minimum TLS version remain unverified. Cited sources were opened and
  checked 2026-12-08.
