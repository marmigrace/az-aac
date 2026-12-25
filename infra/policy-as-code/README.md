# Policy as code

This directory contains automated controls corresponding to
[architecture guardrails](../../architecture/standards/all-resources/). Each `GR-xxx`
guardrail must have aligned Checkov, OPA with `*_test.rego` unit tests, and
Azure Policy definitions.

These controls check only some of the musts in the
[resource standards](../../architecture/standards/README.md). They do not check
that a pattern meets a standard.

The [Azure Container Registry controls](ACR.md) check public access under
GR-001 and tags under GR-003. ACR-STD-004 checks the administrator account.
ACR-STD-005 checks anonymous pulls. The legacy GR-002 administrator rule
runs alongside ACR-STD-004 and provides no encryption or TLS evidence.
Operators still verify private paths, DNS, encryption, TLS and approved
tag values. None of the Azure definitions
is left assigned. GR-001 to GR-003 were
[evaluated in Azure](../tests/azure/evidence-2026-12-25-policy.md). The
ACR-STD-004 and ACR-STD-005 definitions were not.

[AKS](AKS.md), [PostgreSQL](PostgreSQL.md), [Event Hubs](EventHubs.md),
[Service Bus](ServiceBus.md), [virtual networks](VNet.md),
[Key Vault](KeyVault.md), [Blob storage](BlobStorage.md),
[Log Analytics](LogAnalytics.md) and
[managed identities](ManagedIdentity.md) also have partial
controls. Each page describes its limits. The
[coverage register](../../architecture/standards/all-resources/coverage.yaml)
lists all services, checks and outstanding work, including the additional
scope for AI Search, Microsoft Foundry, AI services, Backup, Virtual Machines,
Container Apps, Azure SQL, Container Instances and VM Scale Sets.

Use the [verification guide](../../architecture/standards/all-resources/verification.md)
to evaluate the plan and check the review evidence. Apply the
[AI profile](../../architecture/standards/all-resources/ai-profile.md)
to workloads that use models, agents or retrieval. A pattern must identify
applicable controls, evidence and gaps. Only claim enforcement after verification.
