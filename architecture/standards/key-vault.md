---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Secrets and keys (Key Vault) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Secrets and keys (Key Vault), it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Test or runbook | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-001 (was KV-REQ-003) | Use a separate vault for each application, region and environment, and each tenant if multitenant. | No exception | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| KV-STD-002 (was KV-REQ-001) | Turn off public network access and connect through a private endpoint. | An approved GR-001 exception allows firewall rules or a network security perimeter. | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py), [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl), [test_secure_module_settings.py](../../scripts/tests/test_secure_module_settings.py), [key-vault.md](../../architecture/runbooks/key-vault.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| KV-STD-003 | Turn off the trusted Microsoft services firewall bypass (repository choice). | An approved exception names a listed Azure service that needs it. | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py) | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| KV-STD-004 (was KV-REQ-002) | Authorise access with Azure role-based access control, not access policies. | No exception | [key-vault](../../infra/terraform/modules/security/key-vault) | GR-005 | [GR_005_key_vault_rbac.py](../../infra/policy-as-code/checkov/key-vault/checks/GR_005_key_vault_rbac.py), [GR_005.rego](../../infra/policy-as-code/opa/key-vault/GR_005.rego), [GR_005_test.rego](../../infra/policy-as-code/opa/key-vault/GR_005_test.rego), [GR-005-key-vault-rbac.json](../../infra/policy-as-code/azure-policy/key-vault/GR-005-key-vault-rbac.json), [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py), [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl), [test_secure_module_settings.py](../../scripts/tests/test_secure_module_settings.py), [key-vault.md](../../architecture/runbooks/key-vault.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| KV-STD-005 (was KV-REQ-004) | Turn on purge protection.<br>**Evidence limits** Apply GR-006 to the disposable test exception. Record the owner, scope, safeguards, expiry and disposal evidence. The plan rule still denies disabled protection. Do not claim an exception as a pass. | The vault is a throwaway test vault, decided before creation. | [key-vault](../../infra/terraform/modules/security/key-vault) | GR-006 | [GR_006_key_vault_purge_protection.py](../../infra/policy-as-code/checkov/key-vault/checks/GR_006_key_vault_purge_protection.py), [GR_006.rego](../../infra/policy-as-code/opa/key-vault/GR_006.rego), [GR_006_test.rego](../../infra/policy-as-code/opa/key-vault/GR_006_test.rego), [GR-006-key-vault-purge-protection.json](../../infra/policy-as-code/azure-policy/key-vault/GR-006-key-vault-purge-protection.json), [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py), [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl), [key-vault.md](../../architecture/runbooks/key-vault.md), [GR-006-secrets-and-keys.md](../../architecture/standards/all-resources/GR-006-secrets-and-keys.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| KV-STD-006 (was KV-REQ-006) | Alert on access failures and deletions in the audit logs, and send them to a monitored destination (KV-STD-011 sets the log delivery). | No exception | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| KV-STD-007 | Tag the vault with non-blank cost_centre, owner, environment and data_classification (repository tag keys). | No exception | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py) | [Microsoft](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| KV-STD-008 | Put a CanNotDelete lock on the vault.<br>**Evidence limits** The example requests CanNotDelete by default. The reusable module accepts a null lock. Before release, match the planned lock parent to the vault ID and inspect the level. Stop for a missing or unresolved binding. A vault lock does not protect individual secret versions. | No exception | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md), [baseline.tftest.hcl](../../infra/terraform/examples/key-vault/tests/baseline.tftest.hcl) | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| KV-STD-009 (was KV-REQ-005) | Set soft-delete retention before creation, 90 days unless your organisation chooses less. It cannot be changed later.<br>**Evidence limits** The module passes soft_delete_retention_days to the vault and validates 7 to 90 days. Its default is 90. Check the approved value before creation and read it back afterwards. Input validation alone does not prove the Azure setting. | No exception | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md), [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py) | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview) | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| KV-STD-010 | Turn on Microsoft Defender for Key Vault. | A non-production environment, where the security owner accepts the risk. | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-key-vault-introduction) | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| KV-STD-011 | Send the AuditEvent log to a Log Analytics workspace in resource-specific mode (AZKVAuditLogs), set with the diagnostic-setting module. | The vault must keep an existing AzureDiagnostics setting, until its owner approves the move. | [diagnostic-setting](../../infra/terraform/modules/management/diagnostic-setting) | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/management/diagnostic-setting/tests/baseline.tftest.hcl) | [Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/monitor-key-vault-reference) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |

## Also required

These must be met too. They are this repository's own requirements, not Microsoft
recommendations. A linked test or runbook does not show that a test passed or that a
procedure has been exercised.

| ID | Requirement | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- |
| KV-REQ-007 | The vault and its private endpoint must carry the four required tags. | [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl) | Tagging is a deployment setting, not an operating step. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| KV-REQ-008 | Data roles must be assigned at vault scope with the narrowest role that works. | [key-vault.md](../../architecture/runbooks/key-vault.md) | No access test or review exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| KV-REQ-009 | Each secret, key and certificate must have a named owner with a tested rotation procedure. | [key-vault.md](../../architecture/runbooks/key-vault.md) | No rotation exercise has been run. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| KV-REQ-010 | Recovery of deleted vaults and items must be rehearsed. | [key-vault.md](../../architecture/runbooks/key-vault.md) | No recovery exercise has been run. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| KV-REQ-011 | Consumers must tolerate vault throttling through caching and retry with exponential backoff. | [key-vault.md](../../architecture/runbooks/key-vault.md) | No load test exists. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| KV-REQ-012 | Regional loss of a vault must be covered by a recovery design that meets agreed targets. | [key-vault.md](../../architecture/runbooks/key-vault.md) | Targets are not set and nothing has been exercised. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics) |
| KV-REQ-013 | Alerts for vault availability, latency, saturation and errors must reach a named responder. | [key-vault.md](../../architecture/runbooks/key-vault.md) | No alert has been created or tested. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| KV-REQ-014 | Tools that manage the vault must use control plane API version 2026-02-01 or later before 27 February 2027. | [key-vault.md](../../architecture/runbooks/key-vault.md) | No check reads the API versions that other tooling uses. | [OE:04](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/tools-processes) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 11 |
| Cost Optimization | 2 |
| Operational Excellence | 4 |
| Performance Efficiency | 1 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault).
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

30 recommendations: 4 in code, 24 for you to do, 2 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-001 | Use the Standard or Premium tier. | In code | [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). The module accepts only standard or premium, defaulting to standard; not deployed. The pillar grouping on this page is this repository's, not Microsoft's. |
| KV-MS-002 | Turn on soft delete and purge protection to stop accidental or malicious deletion. | In code | [main.tf](../../infra/terraform/modules/security/key-vault/main.tf), [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). Soft delete is on; purge protection is on by default and irreversible. Retention defaults to 90 days and cannot be changed after creation. Not deployed. |
| KV-MS-003 | For critical workloads, consider a multiregion strategy. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Not designed. Brazil South, Brazil Southeast, West US 3 and unpaired regions have no Microsoft cross-region replication. After a Microsoft-managed failover the vault is read-only and supports only limited actions. |
| KV-MS-004 | Retry with exponential backoff and cache secrets in memory where possible. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Client behaviour is the consumer's. |
| KV-MS-005 | Use a separate vault for each security or availability domain. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The pattern recommends one vault per application, region and environment. |
| KV-MS-006 | Test restores regularly and include secret recovery in disaster recovery plans. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Recovery steps are written; none has been tested. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-007 | Use one vault per application, region and environment, and per tenant in multitenant solutions. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [secrets-key-management-platform.md](../../architecture/reference-architectures/security/secrets-key-management-platform.md) |
| KV-MS-008 | Use managed identities for application and service connections. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The module creates no identities for consumers. |
| KV-MS-009 | Use Azure RBAC, not legacy access policies. | In code | [main.tf](../../infra/terraform/modules/security/key-vault/main.tf). Legacy access policies are off with no input to turn them on. Not deployed. Switching an existing vault to RBAC invalidates its access policies and can cause outages. |
| KV-MS-010 | Assign roles at vault scope rather than on individual keys, secrets or certificates. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The module creates no role assignments. |
| KV-MS-011 | Give people least privilege through just-in-time roles with approval, multifactor authentication and Conditional Access. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). Recommended in the pattern; Privileged Identity Management and Conditional Access are not designed. |
| KV-MS-012 | Disable public network access and use private endpoints. | In code | [main.tf](../../infra/terraform/modules/security/key-vault/main.tf). Public access off, network rules deny by default and a private endpoint. Trusted-services bypass is off by default; it applies even with public access disabled. You supply the subnet, DNS zone and links. Not deployed. |
| KV-MS-013 | Pin clients to TLS 1.2 or 1.3. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). The module sets no TLS minimum. |
| KV-MS-014 | Turn on audit logging and alert on the logs. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md), [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). The vault module creates no diagnostic setting by default and no alerts. The single-service root adds the AuditEvent setting through the diagnostic-setting module when you give it a workspace. No alerts. |
| KV-MS-015 | Enable Microsoft Defender for Key Vault. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Paid, and not configured by the module. Its response guidance still mentions access policies. |
| KV-MS-016 | Use Event Grid to react to vault events. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). No subscription is created. |
| KV-MS-017 | Use Azure Policy to govern vault configuration. | You do it | [KeyVault.md](../../infra/policy-as-code/KeyVault.md). Definitions for public network access and tags exist, default to Audit and are not assigned or evaluated. You verify the aliases and assign them. Built-in definitions are listed by Microsoft; their effects were not checked. |
| KV-MS-018 | Rotate secrets and keys, automate rotation and be able to rotate in an emergency. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Secret rotation is not built in. No automation exists. Microsoft suggests keys at least every two years and gives 60 to 90 days as an example for secrets. |
| KV-MS-019 | Do not store configuration or customer data in the vault. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md) |
| KV-MS-020 | Store certificates as certificate objects, not as secrets. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md) |
| KV-MS-021 | Restrict backup and restore permissions and alert on their use. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). No role design or alert exists. A backup copy cannot be revoked. |
| KV-MS-030 | Use a network security perimeter to define a logical network isolation boundary for PaaS resources. | Not covered | No perimeter is designed. The private Key Vault pattern records that SecuredByPerimeter mode overrides the trusted services bypass. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-022 | Separate vaults freely, because extra vaults carry no vault charge. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md). Private endpoints, logging and operations still add cost. Pricing was not checked. |
| KV-MS-023 | Weigh the higher cost of HSM protection before choosing it. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [variables.tf](../../infra/terraform/modules/security/key-vault/variables.tf). The module defaults to standard. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-024 | Document recovery and a manual fallback for rotation. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Untested. |
| KV-MS-025 | Alert on availability, latency, saturation and error codes. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Microsoft's example thresholds are recorded; no alert is created. |
| KV-MS-026 | Back up vault items, and back up secrets only with a critical business justification. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md), [key-vault.md](../../architecture/runbooks/key-vault.md). Microsoft conflict. The secure Key Vault page says to enable native backup; the backup page limits secret backup to critical need. Record a decision per vault. No backup is configured. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| KV-MS-027 | Cache, spread traffic across vaults and regions and stagger deployments to stay within limits. | You do it | [key-vault.md](../../architecture/runbooks/key-vault.md). Use the service limits page for figures; the reliability and throttling pages give some that conflict with it. |
| KV-MS-028 | Do public-key operations locally with cached public key material. | Not covered | Client cryptography design is not described. |
| KV-MS-029 | Prefer Microsoft Entra authentication to the target service over stored credentials. | You do it | [private-key-vault.md](../../architecture/patterns/security/private-key-vault.md) |

### Requirements not taken from this guide

These requirements meet no recommendation above. Each is our own choice or rests
on another page; do not read it as a recommendation of this guide:

KV-REQ-007, KV-REQ-014.
