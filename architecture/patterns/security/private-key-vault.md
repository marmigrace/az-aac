---
type: pattern
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private secrets and key store with Azure Key Vault

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. A Terraform module with mock-provider tests exists. It has no policy controls and has not been tested in Azure |
| Version | 0.1 |
| Domain | Security |
| Owner | Secrets and key platform owner (recommended role; not appointed) |
| Last reviewed | 2026-12-08; documents, module source and Microsoft Learn sources only |

## Purpose and selection

Provide one Azure Key Vault for one application, region and environment,
reached over a private endpoint and authorised with Azure role-based access
control (RBAC). It does not create secrets, keys, certificates, role
assignments or application integration. Platform context is in the
[secrets and key management reference architecture](../../reference-architectures/security/secrets-key-management-platform.md).

The choices below are recommendations of this pattern. The adopting
organisation decides whether to accept them. No ADR records them yet.

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Isolation, [secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | One vault per application, region and environment, and per tenant in a multitenant application | A shared vault is fewer resources to run, but widens what one grant or failure affects |
| Private access, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Private endpoint, public network access disabled | Azure services that need the trusted-services bypass are a recorded exception decision |
| Authorisation, [secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | Azure RBAC, not legacy access policies; managed identities for applications | Microsoft says [both permission models remain fully supported](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default). This pattern does not offer access policies |
| Deletion protection | Soft delete and purge protection on | Purge protection cannot be turned off, so a deleted vault keeps its name until retention ends |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | The four required tags | Operators supply approved values |

### When to use

Use it when an application needs a managed store for secrets, keys or
certificates, its clients have a private network path to Azure, and someone
owns the lifecycle of each item.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Configuration values or customer content | Microsoft says [not to store customer content in Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | A configuration or data store; assess [App Configuration](../../reference-architectures/integration/azure-app-configuration-platform.md) |
| Storing a credential where the target service accepts Microsoft Entra authentication | Microsoft [prefers Entra authentication to a stored credential](https://learn.microsoft.com/en-us/azure/key-vault/general/overview-throttling) | Managed identity direct to the target service |
| A need for a single-tenant hardware security module (HSM) | A vault is not one; Managed HSM is a separate resource | A separate Managed HSM design (none exists here) |
| Enabling public access to fix a connection failure | Breaks GR-001 | Fix DNS, routing or the endpoint |

### Use cases

Illustrative, none tested:

- Third-party API credentials read by one application with a managed identity.
- A customer-managed key for one service, after checking that service's
  requirements.

## Logical diagram

**Private Key Vault, logical view.** Maturity: guidance; not deployed. Version
0.1, 2026-12-08; owner as above.
[Source](../../diagrams/private-key-vault-logical.mmd).

```mermaid
flowchart LR
  app["External: application with managed identity"]
  operator["External: operators and deployment tooling"]
  identity["External: Microsoft Entra ID and role assignments"]
  arm["External: Azure Resource Manager"]
  dns["External: private DNS zone"]
  logs["External: Log Analytics workspace"]
  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["In code: private endpoint"]
  end
  subgraph service["Trust boundary: Key Vault service, outside the subnet"]
    vault["In code: vault<br/>public network access disabled, Azure RBAC"]
  end
  app -->|"get token"| identity
  app -.->|"resolve name"| dns
  app -->|"secret and key operations"| pe
  operator -->|"data operations"| pe
  operator -->|"manage vault"| arm
  arm -->|"control plane"| vault
  pe -->|"Private Link"| vault
  vault -.->|"audit logs, only if set"| logs
  classDef incode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class pe,vault incode
  class app,operator,identity,arm,dns,logs external
```

Legend: "In code" marks what the module is designed to configure; nothing is
verified in Azure. "External" is supplied by someone else. Subgraphs mark trust
boundaries.

Text description: an application gets a token from Microsoft Entra ID, resolves
the vault name through external private DNS and reaches the vault through the
private endpoint. Operators manage the vault through Azure Resource Manager and
work with its data over the private path. Audit logs reach a workspace only
when a diagnostic setting is configured. The diagram has not been visually
reviewed against the diagram standard.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Vault | Key Vault, Standard or Premium | Holds secrets, keys and certificates | Required | Secrets and key platform |
| Private connectivity | Private endpoint and DNS zone group created by the module; private DNS zone and its links external | Private path and name resolution | Required | Network platform |
| Access | Azure RBAC role assignments, external | Authorises data operations | Required | Identity and application owners |
| Audit | Diagnostic setting to Log Analytics | Records vault operations | Recommended for production; off by default | Monitoring and security |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Application | Vault | Read secrets or use keys | HTTPS; managed identity with a data role |
| Operator | Vault | Manage items | HTTPS over the private path; Entra identity with a data role |
| Deployment tooling | Azure Resource Manager | Create and change the vault | HTTPS; Entra identity with control-plane rights |

## Assumptions, dependencies and constraints

The vault firewall applies
[only to data plane operations](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security),
so management through Azure Resource Manager still works when public access is
disabled. The
[public DNS name still resolves](https://learn.microsoft.com/en-us/azure/key-vault/general/private-link-service)
with a private endpoint; this is by design. Trusted-services bypass
[continues to apply with public access disabled](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security),
unless a network security perimeter in `SecuredByPerimeter` mode overrides it.
Azure DevOps is not a trusted service.

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Resource group, tenant ID, name | Platform operator | Names are globally unique. A soft-deleted vault's name cannot be reused |
| Subnet and `privatelink.vaultcore.azure.net` zone with links | Network owner | Zone name is for Azure public cloud. Resolve to a private address from every client network; test expected denials |
| Role assignments | Identity and application owners | Nobody can read or write data until granted. Assign at vault scope with the narrowest role |
| Network path for adding secrets and keys | Network and platform owners | Deployment agents and operators need to reach the private endpoint |
| Log Analytics workspace | Monitoring owner | Needed for audit logs and alerts |

Role guidance, from the
[Azure RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide):

- `Key Vault Secrets User` reads secrets. `Key Vault Secrets Officer`,
  `Key Vault Crypto Officer` and `Key Vault Certificates Officer` manage items.
  `Key Vault Crypto User` and `Key Vault Crypto Service Encryption User` use
  keys.
- `Key Vault Contributor` has no data access.
- Microsoft does not recommend assigning roles on individual keys, secrets or
  certificates.
- Assignments are limited to
  [5,000 per subscription](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits).
- Microsoft recommends
  [eligible, just-in-time roles with approval and multifactor authentication](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault)
  for people.

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Module and single-service root exist. Maturity stays guidance: no policy controls and no Azure test |
| Terraform component | [`infra/terraform/modules/security/key-vault/`](../../../infra/terraform/modules/security/key-vault/README.md) |
| Version or revision | Wraps the Azure Verified Module `avm-res-keyvault-vault` 0.13.2, which is before version 1.0; the module itself is not versioned |
| Preconfigured baseline | Fixed in code: Azure RBAC, public network access off, network rules deny by default, tagged private endpoint with DNS zone group, soft delete, access for VM deployment, disk encryption and template deployment off, required tags |

The module creates the vault with API version `2026-02-01`. Microsoft's current
recommended stable version is
[`2026-05-15`](https://learn.microsoft.com/en-us/azure/key-vault/general/whats-new);
`2026-02-01` is not among the versions that retire.

### Deployment entrypoint

| Field | Value |
| --- | --- |
| Root configuration or deployment mechanism | [Single-service root](../../../infra/terraform/examples/key-vault/README.md) |
| Terragrunt orchestration | None exists |
| Prerequisites | Terraform 1.11 or later (below 2.0), AzureRM 4.81 or later (below 5.0) and AzAPI 2.12 or later (below 3.0). Deployment permissions not defined |
| State and migration | Gap: backend, locking, state key and ownership not defined |
| Deployment steps | Gap: the root README covers local validation and tests only; do not deploy from this document |
| Verification evidence | Mock-provider tests exist. No plan or deployment against Azure has been run |

[variables.tf](../../../infra/terraform/modules/security/key-vault/variables.tf)
is authoritative for names, types and validation. The
[module README](../../../infra/terraform/modules/security/key-vault/README.md#defaults-to-check)
gives the basis for each default.

| Input | Type and default | Constraint | Operator reason |
| --- | --- | --- | --- |
| `name`, `location`, `parent_id`, `tenant_id`, `tags` | Strings and map; required | Name 3 to 24 characters; existing resource group; GR-003 tag keys | Identify, place and attribute the vault |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | Strings; required | Existing subnet and zone | Private path |
| `sku_name` | String; default `standard` | `standard` or `premium`. The wrapped module's own default is `premium` | Premium for HSM-protected keys |
| `soft_delete_retention_days` | Number; default 90 | 7 to 90. **Cannot be changed after creation** | Recovery window |
| `purge_protection` | Boolean; default true | **Irreversible once enabled.** Set false only for a throwaway test vault, before first creation | Stops early purge |
| `trusted_service_access_enabled` | Boolean; default false | Enable only with an approved exception | Dependency on a trusted service |
| `diagnostic_settings` | Map; default empty, so **no logs are collected** | Log Analytics only; entries default to `allLogs` and `AllMetrics`. **Set for production** | Audit trail |
| `lock` | Object; default null (off) | `CanNotDelete` only; applies to the vault | Delete protection |
| `enable_telemetry` | Boolean; default false | None | Module usage telemetry |

Outputs are `id`, `name` and `uri`. The module has no input for access policies,
public access, IP or virtual network rules, network security perimeter,
TLS version, role assignments, alerts, Event Grid subscriptions, Microsoft
Defender or rotation policies. A change to the baseline above needs
architecture review.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Single vault, Standard | Baseline | [Zone redundancy is automatic](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault). A zone failure loses no data; writes might be temporarily unavailable | In the module; not deployed or tested |
| Premium | HSM-protected keys | As above | Selectable in the module; HSM key design not supplied |
| Microsoft-managed regional replication | Region has a pair in the same geography | Replication is asynchronous, so data can be lost. Only Microsoft triggers failover, and the vault is then read-only | Service behaviour; no module setting. Not available in every region |
| Own multiregion design | Critical workloads that cannot wait for Microsoft | Separate vaults, kept in step with backup and restore, with application failover logic | Not designed |
| Managed HSM | Single-tenant HSM need | Not assessed | Not designed |

Microsoft states there is
[no cross-region replication or failover](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault)
for Brazil South, Brazil Southeast, West US 3 or unpaired regions. After a
Microsoft-triggered failover, which happens "after a significant delay" on a
best-effort basis, you can read items and use keys but cannot change vault
properties, access policies or firewall settings.

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | Microsoft recommends [caching secrets and retrying with exponential backoff](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault). Recovery targets are a gap. |
| Security | A private path does not replace authorisation. Microsoft recommends [clients pinned to TLS 1.2 or 1.3](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault); the module sets no minimum. Microsoft Defender for Key Vault is [recommended and paid](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-key-vault-introduction). |
| Cost Optimization | Microsoft says [extra vaults add no cost](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets); private endpoints, logging, Defender and operations still do. HSM costs more. Pricing was not checked. |
| Operational Excellence | Someone must own alerts, expiry, rotation and recovery. See the [runbook](../../runbooks/key-vault.md). |
| Performance Efficiency | Transaction limits apply [per vault per region, and per subscription](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits). Exceeding them returns HTTP 429. Demand is a gap. |
| Identity | The module creates no role assignments. [Role changes can take up to 10 minutes](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting) to apply; managed identity membership changes can take several hours. |
| Network | The module creates the private endpoint and its DNS zone group, not the subnet, DNS zone, zone links or routes. A vault allows [64 private endpoints](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits). |
| Data | Store certificates as certificate objects, not secrets. A secret has no expiry unless you set one, and [an expired secret can still be retrieved](https://learn.microsoft.com/en-us/azure/key-vault/secrets/about-secrets); disable it to stop retrieval. |
| Operations | Secret rotation is not built in: Microsoft describes [Event Grid with a function](https://learn.microsoft.com/en-us/azure/key-vault/secrets/secure-secrets) and two credentials for no downtime. |

Microsoft's pages conflict on backup. The
[secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault)
says to enable it; the
[backup page](https://learn.microsoft.com/en-us/azure/key-vault/general/backup)
says to back up secrets only with a critical business justification. A backup
copy cannot be revoked. Treat backup as a recorded decision per vault.

## Requirement inheritance

IDs are those of the [resource standard](../../standards/key-vault.md): an
`also_required` line, or the old ID a must replaced. "Inherited" means the
component or pattern carries it, not that it is met or verified.
All entries are recommended, not accepted.

Inherited with no further note: KV-REQ-001, KV-REQ-002, KV-REQ-004, KV-REQ-005, KV-REQ-007.

| ID | Disposition | Reason |
| --- | --- | --- |
| KV-REQ-003 | Inherited | Pattern level only. The component creates one vault and cannot decide how vaults are divided. |
| KV-REQ-006 | Inherited | Pattern level only. The component accepts diagnostic settings and creates none by default. |
| KV-REQ-008 | Not applicable | Outside the component. It creates no role assignments; identity and application owners grant them. |
| KV-REQ-009 | Not applicable | Outside the component. It creates no secrets, keys or certificates; item owners handle lifecycle. |
| KV-REQ-010 | Not applicable | Handled by the platform. Rehearsal is an operating activity. |
| KV-REQ-011 | Not applicable | Outside the component. Caching and retry belong to consumer applications. |
| KV-REQ-012 | Not applicable | Handled by the platform. The component has no multiregion or recovery configuration. |
| KV-REQ-013 | Not applicable | Handled by the platform. The component creates no alerts. |
| KV-REQ-014 | Inherited | Component level only. The component creates the vault with API version 2026-02-01; other tooling is the operator's. |

## Guardrail lifecycle mapping

**There are no Checkov checks, OPA policies or Azure Policy definitions for Key
Vault.** The [coverage register](../../standards/all-resources/coverage.yaml), entry
`security/key-vault`, records every guardrail as `none`. The module's input
validation and tests are not guardrail controls. A future check must match the
`azapi_resource` types the module creates, not `azurerm_key_vault`.

| Guardrail | Intent for this pattern | Status | Owner |
| --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Public access off, private path and DNS | No control | Network and policy |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | TLS baseline on clients, identity-based access, key and secret lifecycle | No control | Security and policy |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Four required tags | No control | Governance and policy |

Microsoft publishes
[built-in Azure Policy definitions for Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/policy-reference),
including soft delete, deletion protection, RBAC permission model, public
network access, private link, resource logs and expiry dates. Their effects and
versions were not checked, and none is mapped, assigned or tested here.

## Tests and validation

Mock-provider tests exist for the module and root, and
`scripts/tests/test_secure_module_settings.py` pins the settings passed to the
wrapped module. They do not contact Azure. None of these has been run:

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Private access | Approved networks resolve and connect; public and unapproved paths fail | Not run | Network owner |
| Authorisation | Each identity can do only its role's operations | Not run | Security owner |
| Audit | Operations appear in the workspace and alerts reach responders | Not run | Monitoring owner |
| Recovery | Recover a deleted secret and, outside production, a deleted vault | Not run | Platform operator |
| Rotation | Rotate a secret with no consumer outage | Not run | Application owner |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | No controls exist | Policy engineer |

## Operations

The platform owner must configure audit logging, alerts, role reviews, expiry
notifications and recovery rights. Application owners own caching, retries,
rotation and failover. The [runbook](../../runbooks/key-vault.md) covers access
loss, throttling, deletion recovery, regional failure and compromise. It is
untested, and thresholds, targets and approvers are your inputs.

Control-plane API versions before `2026-02-01`
[retire on 27 February 2027](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version).
Check any other tooling that manages the vault. Microsoft lists
[Azure CLI 2.90.0 or later and Az PowerShell 16.3.0 or later](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default).

## Known limitations

- No Azure test and no policy controls.
- No role assignments, alerts, expiry subscriptions, rotation, backup,
  Defender or regional recovery in code.
- Audit logging is off unless you set `diagnostic_settings`.
- Managed HSM, customer-managed key integrations and certificate authority
  design are not covered. Many customer-managed key integrations require purge
  protection.
- Pricing, service level agreement values and region and SKU availability were
  not checked.

## Related artefacts and sources

- [Reference architecture](../../reference-architectures/security/secrets-key-management-platform.md),
  [runbook](../../runbooks/key-vault.md),
  [Microsoft recommendations and our answer](../../standards/key-vault.md#also-advised-by-microsoft)
  and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
  (Recommended). No Key Vault ADR or selection guide exists.
- Microsoft publishes no Well-Architected service guide for Key Vault. The
  pillar grouping in the recommendations register is this repository's.
- Microsoft Learn, checked 2026-12-08 and not verified in a deployment:
  [secure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault),
  [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault),
  [service limits](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits),
  [network security](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security),
  [private link](https://learn.microsoft.com/en-us/azure/key-vault/general/private-link-service),
  [soft delete](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview),
  [Azure RBAC](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide).
