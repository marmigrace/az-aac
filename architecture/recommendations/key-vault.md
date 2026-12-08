---
type: recommendations
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Key Vault: Microsoft recommendations and our answer

Generated from the YAML file beside this page. Do not edit by hand.

Source: [Microsoft guidance for Azure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault).
There is no Well-Architected service guide for this service, so these rows
come from the pages above and below, not from a service guide.
Also used: <https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/general/overview-throttling>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/general/backup>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/general/autorotation>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/general/alert>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/keys/secure-keys>.
Also used: <https://learn.microsoft.com/en-us/azure/key-vault/secrets/secure-secrets>.
Summaries are in our words; read the source before relying on a row.

30 recommendations: 4 in code, 23 for you to do, 3 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

## Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-001 | Use the Standard or Premium tier. | In code | [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). The module accepts only standard or premium, defaulting to standard; not deployed. The pillar grouping on this page is this repository's, not Microsoft's. |
| KV-MS-002 | Turn on soft delete and purge protection to stop accidental or malicious deletion. | In code | [main.tf](../../infra/terraform/modules/security/key-vault/main.tf), [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). Soft delete is on; purge protection is on by default and irreversible. Retention defaults to 90 days and cannot be changed after creation. Not deployed. |
| KV-MS-003 | For critical workloads, consider a multiregion strategy. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Not designed. Brazil South, Brazil Southeast, West US 3 and unpaired regions have no Microsoft cross-region replication. After a Microsoft-managed failover the vault is read-only and supports only limited actions. |
| KV-MS-004 | Retry with exponential backoff and cache secrets in memory where possible. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Client behaviour is the consumer's. |
| KV-MS-005 | Use a separate vault for each security or availability domain. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The pattern recommends one vault per application, region and environment. |
| KV-MS-006 | Test restores regularly and include secret recovery in disaster recovery plans. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Recovery steps are written; none has been tested. |

## Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-007 | Use one vault per application, region and environment, and per tenant in multitenant solutions. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [secrets-key-management-platform.md](../../architecture/reference-architectures/security/secrets-key-management-platform.md) |
| KV-MS-008 | Use managed identities for application and service connections. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The module creates no identities for consumers. |
| KV-MS-009 | Use Azure RBAC, not legacy access policies. | In code | [main.tf](../../infra/terraform/modules/security/key-vault/main.tf). Legacy access policies are off with no input to turn them on. Not deployed. Switching an existing vault to RBAC invalidates its access policies and can cause outages. |
| KV-MS-010 | Assign roles at vault scope rather than on individual keys, secrets or certificates. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The module creates no role assignments. |
| KV-MS-011 | Give people least privilege through just-in-time roles with approval, multifactor authentication and Conditional Access. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). Recommended in the pattern; Privileged Identity Management and Conditional Access are not designed. |
| KV-MS-012 | Disable public network access and use private endpoints. | In code | [main.tf](../../infra/terraform/modules/security/key-vault/main.tf). Public access off, network rules deny by default and a private endpoint. Trusted-services bypass is off by default; it applies even with public access disabled. You supply the subnet, DNS zone and links. Not deployed. |
| KV-MS-013 | Pin clients to TLS 1.2 or 1.3. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The module sets no TLS minimum. |
| KV-MS-014 | Turn on audit logging and alert on the logs. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md), [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). The module creates no diagnostic setting by default and no alerts. |
| KV-MS-015 | Enable Microsoft Defender for Key Vault. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Paid, and not configured by the module. Its response guidance still mentions access policies. |
| KV-MS-016 | Use Event Grid to react to vault events. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). No subscription is created. |
| KV-MS-017 | Use Azure Policy to govern vault configuration. | Not covered | No Key Vault definition, assignment, Checkov check or OPA policy exists. Built-in definitions are listed by Microsoft; their effects were not checked. |
| KV-MS-018 | Rotate secrets and keys, automate rotation and be able to rotate in an emergency. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Secret rotation is not built in. No automation exists. Microsoft suggests keys at least every two years and gives 60 to 90 days as an example for secrets. |
| KV-MS-019 | Do not store configuration or customer data in the vault. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md) |
| KV-MS-020 | Store certificates as certificate objects, not as secrets. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md) |
| KV-MS-021 | Restrict backup and restore permissions and alert on their use. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). No role design or alert exists. A backup copy cannot be revoked. |
| KV-MS-030 | Use a network security perimeter to define a logical network isolation boundary for PaaS resources. | Not covered | No perimeter is designed. The private Key Vault pattern records that SecuredByPerimeter mode overrides the trusted services bypass. |

## Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-022 | Separate vaults freely, because extra vaults carry no vault charge. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). Private endpoints, logging and operations still add cost. Pricing was not checked. |
| KV-MS-023 | Weigh the higher cost of HSM protection before choosing it. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). The module defaults to standard. |

## Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-024 | Document recovery and a manual fallback for rotation. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Untested. |
| KV-MS-025 | Alert on availability, latency, saturation and error codes. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Microsoft's example thresholds are recorded; no alert is created. |
| KV-MS-026 | Back up vault items, and back up secrets only with a critical business justification. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Microsoft conflict. The secure Key Vault page says to enable native backup; the backup page limits secret backup to critical need. Record a decision per vault. No backup is configured. |

## Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-027 | Cache, spread traffic across vaults and regions and stagger deployments to stay within limits. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Use the service limits page for figures; the reliability and throttling pages give some that conflict with it. |
| KV-MS-028 | Do public-key operations locally with cached public key material. | Not covered | Client cryptography design is not described. |
| KV-MS-029 | Prefer Microsoft Entra authentication to the target service over stored credentials. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md) |

## Requirements not taken from this guide

These entries in [the requirement register](../../architecture/requirements/key-vault.yaml)
meet no recommendation above. Each is our own choice or rests on another page;
do not read it as a recommendation of this guide:

KV-REQ-007, KV-REQ-014.
