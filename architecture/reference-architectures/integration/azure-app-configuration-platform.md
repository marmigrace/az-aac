---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure App Configuration platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; integration domain
with identity, network, security and management dependencies. Owner and review
are unverified. It covers a shared way to offer configuration stores for
application settings and feature flags. It is not an application's
configuration schema.

[App Configuration](https://learn.microsoft.com/azure/azure-app-configuration/overview)
centrally manages application settings and feature flags, and complements Key
Vault, which stores secrets. The platform team is recommended to own store
provisioning, access, networking and recovery settings. Consumers own keys,
labels, values, feature-flag behaviour and application fallback. Region,
naming, tag values, targets, approvals and risk acceptance are inputs from the
adopting organisation.

## Topology, flows and decisions

**Diagram placeholder:** applications, pipelines, operators, store, replicas,
private endpoints, DNS and Key Vault, with management and data flows separate.
No figure exists.

Pipelines write configuration. Applications read it through a provider library,
SDK or the Kubernetes provider. A Key Vault reference keeps the secret in Key
Vault, so the application also needs permission to read the vault
([best practices](https://learn.microsoft.com/azure/azure-app-configuration/howto-best-practices)).

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| AC-D1 | Use Microsoft Entra ID with managed identities and disable access keys after clients have moved. Disabling [deletes all access keys](https://learn.microsoft.com/azure/azure-app-configuration/howto-disable-access-key-authentication), so clients still using them fail. With keys disabled, use pass-through ARM authentication mode for key-values in templates. |
| AC-D2 | Use [private endpoints](https://learn.microsoft.com/azure/azure-app-configuration/concept-private-endpoint) where isolation is required. The Free tier has none; Developer, Standard and Premium allow 1, 10 and 40. Adding one denies public network requests by default. Service endpoints are not supported. |
| AC-D3 | Choose a tier with [soft delete](https://learn.microsoft.com/azure/azure-app-configuration/concept-soft-delete) (Standard or Premium) for production and decide on purge protection, which cannot be disabled once enabled. Retention is set only at creation. |
| AC-D4 | Consider geo-replication and replica-aware providers. A single private endpoint reaches all replicas but might not keep connectivity in a regional outage, so assess one per replica and the DNS changes. |
| AC-D5 | Release configuration through source control and immutable snapshots with progressive exposure, keeping a last-known-good snapshot for rollback. |
| AC-D6 | Keep secrets in Key Vault. For client applications, use a separate store with non-sensitive values only, because end users can see them. Never put access keys or connection strings in client code: that [exposes the store's access key to the public](https://learn.microsoft.com/en-us/azure/azure-app-configuration/howto-best-practices). Microsoft recommends Azure Front Door integration or a proxy; the release status of the Front Door option is **unverified**. |

AC-T1: a bad value or feature flag breaks every consumer; test staged release
and rollback (AC-D5). AC-T2: a leaked access key or an over-broad role exposes
or changes configuration; test denied access (AC-D1). Owner and Contributor can
list access keys while keys are enabled, so restrict those roles. AC-T3: a
deleted store loses configuration; recovery does not restore role assignments,
managed identities, Event Grid subscriptions or private endpoints, so recreate
them from code. No formal threat model or residual-risk acceptance exists.

## WAF and operations

Reliability: Microsoft's best practices recommend a region with availability
zones, geo-replication for multi-region applications and App Configuration
providers for caching and failover (AC-D4). Security: AC-D1, D2 and D6. Cost
Optimization: excessive requests can cause throttling or overage charges; set
refresh intervals deliberately. Operational Excellence: manage configuration as
code (AC-D5). Performance Efficiency: watch a sentinel key or use the
Kubernetes provider to reduce requests.

Onboard with an owner, key prefix or store boundary, role assignments and a
tested start-up when the store is unreachable. Monitor throttling, access and
changes. On offboarding, remove roles and endpoints and apply authorised
retention before deleting or purging.

## Terraform and controls

An Azure Verified Module exists for App Configuration stores
([AVM index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/),
checked 2026-12-08). This repository implements no module, pattern or runnable
root for it, and the module's inputs have not been assessed.
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md)
apply to network paths, encryption and tags. No Checkov, OPA or Azure Policy
coverage for this service is evidenced.

## Sources and open items

Microsoft Learn pages linked above were opened and checked 2026-12-08; the AVM
index is not a Microsoft Learn page. Tier limits, quotas, pricing, regions,
customer-managed keys and role names for data access are **unverified**.
AC-OPEN-001: platform and consumers agree store boundaries, targets and
recovery. AC-OPEN-002: engineering assesses the module and establishes control
coverage.
