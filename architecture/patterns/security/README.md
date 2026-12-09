# Security patterns

Scope: security services and cross-domain security architecture.

| Pattern | Maturity |
| --- | --- |
| [Private secrets and key store with Azure Key Vault](private-key-vault.md) | Buildable. Terraform and partial policy controls exist. No Azure test has run |

Check [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and
assess [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) for each design.
Document access, key or secret lifecycle, recovery and network dependencies
where applicable. See the [pattern index](../README.md).
