---
type: service-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Container Registry service guide

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. ACR work is partial and not yet verified end to end |
| Domain | [Containers](../../capabilities/azure-domain-register.yaml) |
| Azure service | Azure Container Registry (ACR) |
| Owner | TBD |
| Last reviewed | 2026-12-08, repository sources and independent evidence-verifier review |
| Microsoft Learn sources checked | Opened and checked 2026-12-08. The evidence-verifier independently checked the import, private endpoint agent and lifecycle, CMK, RBAC and tagging claims below. Behaviour, regional availability, limits and minimum TLS remain unverified in Azure. |

## Purpose and service scope

Guide service-level decisions for a managed container image registry. Platform
integrations and release flows belong in the [platform RA](../../reference-architectures/containers/azure-container-registry-platform.md);
workload design and service comparison are separate.

## Service capabilities and constraints

| Topic | Guidance and source |
| --- | --- |
| Private access | Premium supports private endpoints; public access must be disabled separately. Validate endpoint and data endpoint DNS and paths for each client. Microsoft-hosted Azure DevOps agents do not support private endpoints; use a self-hosted agent with network line of sight. [Private endpoints](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints); region and limits require current confirmation. Disabling public network access with the trusted-services bypass set to `None` also blocks trusted services, including Defender for Cloud, and `az acr build` no longer works without a dedicated agent pool or a firewall option. See the lifecycle source inconsistency below. |
| Authentication | Microsoft Entra authentication options include managed identity. Permissions depend on the registry's role assignment mode; choose least-privilege identities and verify the actual mode, assignments and access. Disabling admin does not configure roles. [Authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication); [RBAC roles](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview). |
| Encryption and TLS | ACR uses service-managed encryption at rest by default and offers optional CMK for Premium, which must be enabled at registry creation. Recommend service-managed encryption; use CMK only for a documented regulatory, contractual or risk requirement, in line with [GR-002](../../guardrails/GR-002-encryption-and-tls.md). This is a repository recommendation, not a Microsoft mandate. The module has no CMK support; assess the need before creation and assign key access, rotation, recovery and availability responsibilities. ACR [supports access over HTTPS](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro#container-registry-security-and-access); a minimum TLS setting or service baseline remains unverified. [Encryption](https://learn.microsoft.com/azure/container-registry/tutorial-customer-managed-keys). |
| Import and locks | Network-restricted import requires trusted-services bypass on the restricted source or target, but bypass alone is insufficient. Maximum 50 manifests per imported image; source ACR uses its home-region/global endpoint. Same-tenant import from a source with public access disabled uses its resource ID; cross-tenant import from such a source is unsupported. Microsoft recommends unique deployment tags and locking; digest promotion is the repository's recommendation. [Import](https://learn.microsoft.com/azure/container-registry/container-registry-import-images); [tagging](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version). |
| Tiers | Tiers have different capabilities; verify suitability for the intended design. [Service tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus). |

The [overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro#container-registry-security-and-access)
labels private endpoints preview, but the
[feature-specific documentation](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
and [SKU features](https://learn.microsoft.com/azure/container-registry/container-registry-skus#sku-features-and-limits)
describe support without that qualifier. The evidence-verifier noted this
inconsistency on 2026-12-08. Do not infer a definitive lifecycle status;
verify the target scenario before adoption.

The evidence-verifier review is documentation evidence, not cloud evaluation.
Other claims, including detailed lock behaviour, regional availability and
other limits, were not established by that review. Earlier requester-reported
checks covered authentication, image locks, tier distinctions and private
endpoint support, public-access separation and DNS.

## Applicability

Check region, tier, clients, access, capacity, recovery and cost requirements.
For alternatives use the [selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md).

## Service-specific design guidance

### Configuration and deployment

Choose a supported tier and region; verify name availability and quotas. A
private endpoint alone does not disable public access or supply tested DNS.
The [pattern](../../patterns/containers/private-acr.md) describes the fixed
one-registry implementation and its externally provided dependencies.

For an ACR plan scan, use the repository
[scanner](../../../infra/policy-as-code/acr/scan_plan.py) before either
policy engine; see the [control notes](../../../infra/policy-as-code/ACR.md).
It requires Terraform show JSON format 1.2, a complete, non-errored plan and
an independently supplied, non-empty set of exact managed ACR instance
addresses. It rejects inventory mismatches, unsupported addresses, targeted
or deferred plans, ACR deletion-only changes and unknown or inconsistent
policy fields. No-op plans are allowed. It runs both engines on the same
validated private snapshot, but checks only portions of GR-001/002/003.
It does not establish full guardrail enforcement, Azure Policy assignment or
saved-plan provenance, backend identity or target subscription. The
Terragrunt backend hook does not check the backend embedded in a saved plan;
operators must independently verify provenance and target backend and protect
the plan. See the [pattern](../../patterns/containers/private-acr.md) for
reported local tests and the remaining backend limitation.

### Identity, access, and security

Use least privilege for push, promotion and pull; test permitted and denied
operations. Verify encryption, TLS and key requirements independently. The
module fixes bypass to `None`, which is incompatible with Azure-managed import
involving this network-restricted registry. Assess an authorised change or a
controlled-copy alternative; neither is implemented or validated here.
Compare an external client's approved private paths, access, intermediate
storage and digest verification with the trusted-services access and exception
implications and additional import constraints in the
[platform assessment](../../reference-architectures/containers/azure-container-registry-platform.md#promotion-and-encryption-assessment).
If CMK is required, coordinate a separate design before creation; do not
assume an existing registry can switch in place.

### Availability, scaling, and recovery

Agree recovery objectives and retained images, then test restoration and
access. A single registry is not a recovery strategy. Assess service limits,
regional availability and any replication design against current
[tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus).

### Monitoring and operations

Define diagnostic collection, access and failure alerts, retention, incident
response, lock/unlock authority and periodic access review. Integrations and
runbooks are not supplied by the module.

### Cost considerations

Review current tier, storage and connectivity costs, capacity and tag-based
allocation with the cost owner. Prices and budget are not established.

## Well-Architected Framework guidance

These are recommendations, not compliance evidence. Consult the
[WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars)
and current linked service documentation before use.

### Reliability

- **Service considerations:** Registry availability and client connectivity are distinct.
- **Recommendations:** Define retention and recovery, including dependencies.
- **Validation:** Exercise image recovery and representative pull paths.
- **Sources:** [Tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus).

### Security

- **Service considerations:** Network isolation, identities and encryption are separate controls.
- **Recommendations:** Restrict access and review permissions and key needs.
- **Validation:** Test authorised and denied access, encryption and TLS.
- **Sources:** [Authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication), [encryption](https://learn.microsoft.com/azure/container-registry/tutorial-customer-managed-keys).

### Cost Optimization

- **Service considerations:** Tier, storage and networking choices affect cost.
- **Recommendations:** Review utilisation, retention and allocation.
- **Validation:** Reconcile actual costs and resource tags.
- **Sources:** [Tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus), [cost allocation](https://learn.microsoft.com/azure/cost-management-billing/costs/allocate-costs).

### Operational Excellence

- **Service considerations:** Registry operations and release governance need explicit ownership.
- **Recommendations:** Define monitoring, retention and lock change procedures.
- **Validation:** Exercise alerts and authorised lock/unlock and recovery.
- **Sources:** [Image locks](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock).

### Performance Efficiency

- **Service considerations:** Capacity and network paths affect pull performance.
- **Recommendations:** Size using expected concurrency and current tier limits.
- **Validation:** Load-test representative pushes and pulls.
- **Sources:** [Tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus).

## Service validation checklist

- [ ] Recheck current product documentation, region, tier and limits.
- [ ] Verify endpoint, DNS, access, encryption and TLS on actual paths.
- [ ] Independently verify plan inventory, provenance and backend; use the
      mandatory scanner for an ACR plan scan and review its partial coverage.
- [ ] Test diagnostics, retention, recovery and performance.
- [ ] Review cost, policy scope and operational responsibilities.

## Related artefacts

- [Platform RA](../../reference-architectures/containers/azure-container-registry-platform.md);
  [workload reference](../../reference-architectures/containers/private-acr-image-release.md).
- [Runbook](../../runbooks/acr.md),
  [sample workload design](../../workload-designs/acr-sample.md) and
  [requirement register](../../requirements/acr.yaml).
- [Pattern and deployment evidence](../../patterns/containers/private-acr.md);
  [ADR-0002, Recommended](../../adrs/0002-immutable-container-promotion-acr.md).
- [GR-001](../../guardrails/GR-001-network-isolation.md),
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md),
  [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
