# Policy as code

This directory contains automated controls corresponding to
[architecture guardrails](../../architecture/standards/all-resources/). Each `GR-xxx`
guardrail must have aligned Checkov, OPA with `*_test.rego` unit tests, and
Azure Policy definitions.

These controls check only some of the musts in the
[resource standards](../../architecture/standards/README.md). They do not check
that a pattern meets a standard.

The [ACR-scoped controls](ACR.md) include Checkov checks, OPA policies and
unit tests, and Azure Policy definitions for selected aspects of GR-001,
GR-002 and GR-003. They are partial controls, not complete guardrail coverage:
private network paths and DNS, TLS and encryption, approved tag values, and
other services require separate controls and evidence. Azure Policy
definitions are not assigned automatically, and their custom evaluation has
not been verified in Azure.

[AKS](AKS.md), [PostgreSQL](PostgreSQL.md), [Event Hubs](EventHubs.md),
[virtual networks](VNet.md), [Key Vault](KeyVault.md),
[Blob storage](BlobStorage.md),
[Log Analytics](LogAnalytics.md) and
[managed identities](ManagedIdentity.md) also have partial
controls. Each page states what is covered and what is not. Other
guardrail implementations remain gaps.
A pattern must identify applicable controls, evidence and remaining gaps;
it must not claim enforcement until verified.
