# Security patterns

Scope: security services and cross-domain security architecture. No patterns
are documented or deployable here yet.

The [domain register](../../capabilities/azure-domain-register.yaml) lists
`infra/terraform/modules/security/key-vault/` as a planned component path.
Check [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) and
assess [GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) for each design.
Document access, key or secret lifecycle, recovery and network dependencies
where applicable. See the [pattern index](../README.md).
