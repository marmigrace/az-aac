# Security patterns

Separate administrative permissions from workload access and verify what each principal can do.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [Defender for Cloud](defender-standard.md) | Route alerts for a selected subscription and verify receipt with the responsible team. | Design only | [Runbook](../../runbooks/defender-for-cloud-operations.md) |
| [Entra External ID](externalid-standard.md) | Separate customer sign-in from workforce administration. Test denied access and account recovery. | Design only | [Runbook](../../runbooks/entra-external-id-operations.md) |
| [Workload identity and access](identity-standard.md) | Assign one identity per workload and environment. Check token audience, allowed operations and refused writes. | [Component only](../../../infra/terraform/examples/managed-identity/README.md) | [Runbook](../../runbooks/managed-identity.md) |
| [Key Vault](private-key-vault.md) | Protect keys and secrets. Verify private access, recovery and dependent clients before changing key material. | [Example](../../../infra/terraform/examples/key-vault/README.md) | [Runbook](../../runbooks/key-vault.md) |
| [User-assigned managed identity](user-assigned-managed-identity.md) | Create and protect the identity. Grant target access and rehearse recovery separately. | [Example](../../../infra/terraform/examples/managed-identity/README.md) | [Runbook](../../runbooks/managed-identity.md) |

Review the [network design decision](../../standards/decisions/0001-hub-spoke-private-link-networking.md). The [identity test](../../../infra/tests/azure/managed-identity/evidence-2026-12-11.md) checked lock enforcement and tag drift, and the [Key Vault test](../../../infra/tests/azure/key-vault/evidence-2026-12-11.md) and [diagnostics run](../../../infra/tests/azure/key-vault/evidence-2026-12-11-diagnostics.md) checked vault settings, private endpoint approval, lock enforcement, firewall bypass drift and audit ingestion. Test workload sign-in, target permissions, alert routing, rotation and recovery separately.

Review [all twelve platform guardrails](../../standards/README.md#for-every-resource),
including [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md),
[GR-005](../../standards/all-resources/GR-005-least-privilege.md) and
[GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md).
Check the [pattern index](../README.md) for maturity and the [coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
