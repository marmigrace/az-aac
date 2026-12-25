---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Secrets and keys (Key Vault) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Secrets and keys (Key Vault).

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-002 (was KV-REQ-001) | Must | Turn off public network access. | A vault reachable from the internet exposes its secrets to anyone who can obtain a token or guess a name. | The vault shows public network access as disabled, and the firewall has no rule and no network security perimeter exception. | None | An approved GR-001 exception allows firewall rules or a network security perimeter. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) |
| KV-STD-003 | Must | Turn off the trusted service firewall bypass. | The bypass lets a listed Azure service reach the vault from outside your network, and the list does not cover every service. | The vault shows the bypass as none. Any exception names the Azure service and the approver. | `false`<br>Input `trusted_service_access_enabled`<br>Our choice: Microsoft lets a trusted service bypass the firewall and treats it as optional. This standard turns it off unless an exception names the service. | An approved exception names a listed Azure service that needs it. | [Our choice](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security) |
| KV-STD-012 | Must | Use a private endpoint to reach the vault. | A private endpoint keeps vault traffic on a private address inside your network. | The vault has an approved private endpoint in a subnet of the intended network. A name lookup from a client in that network returns the private address. | None | An approved GR-001 exception allows firewall rules or a network security perimeter. | [Microsoft recommends](https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/key-vault-security-baseline) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-004 (was KV-REQ-002) | Must | Use Azure role-based access control, not access policies, to authorise access. | A vault set to access policies is managed outside Azure role assignments, so its access is not reviewed with the rest of your access. | The vault shows the role-based access control permission model. No access policy exists. An existing vault does not change model when the management API is upgraded. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) |
| KV-REQ-008 | Must | Assign data roles at vault scope with the narrowest role that works. | A broad role lets a compromised identity read or change every secret in the vault. | Each data role assignment sits at the vault and names the narrowest built-in role that does the job. No identity holds a role wider than it uses. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-REQ-009 | Must | Give each secret, key and certificate a named owner and a tested rotation procedure. | A secret that nobody owns or rotates stays valid after it leaks or after the person who needed it has left. | Each item lists its owner and rotation interval, and a dated rotation test shows that the consumers kept working with the new version. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/secrets/secure-secrets) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-REQ-011 | Must | Keep consumers tolerant of vault throttling through caching and retry with exponential backoff. | Consumers that read the vault on every request hit its limits and fail when the vault answers with throttling errors. | Each consumer caches the secrets it reads and retries throttled requests with exponential backoff. A load test shows the consumer stays inside the vault limits. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/overview-throttling) |
| KV-REQ-012 | Must | Plan recovery from regional loss of a vault to meet agreed targets. | Failover support differs by region, and a vault that cannot be reached stops every workload that reads it. | A recovery design names the recovery targets and how the vault is restored or replaced after a regional loss. A dated exercise shows that the targets are met. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-005 (was KV-REQ-004) | Must | Turn on purge protection. | Without it anyone with the right permission can purge a deleted vault or item before the retention period ends. | The vault shows purge protection as enabled. Enabling it cannot be undone. | `true`<br>Input `purge_protection`<br>Our choice: Microsoft treats purge protection as optional and says it cannot be disabled once on. This standard turns it on unless the vault is a throwaway test vault. | The vault is a throwaway test vault, decided before creation. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) |
| KV-STD-009 (was KV-REQ-005) | Must | Set soft-delete retention before creating the vault, 90 days unless your organisation chooses less. | Deleted vaults and items can be recovered only inside the retention period, and the period cannot be changed after creation. | The vault shows the approved retention in days, between 7 and 90, read back after creation. Input validation alone does not prove the Azure setting. | `90` days<br>Input `soft_delete_retention_days`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview) | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview) |
| KV-REQ-010 | Must | Rehearse recovery of deleted vaults and items. | A recovery that was never tried can fail when a vault is gone and workloads are down. | A dated recovery record shows a deleted vault and a deleted item restored inside the retention period. It shows the role assignments and event subscriptions rebuilt, because recovery does not restore them, and that the intended consumers read the recovered data. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-006 (was KV-REQ-006) | Must | Alert on access failures and deletions in the audit logs. | A failed access or a deletion that nobody sees is the first sign of an attack or a mistake. | An alert rule on the vault audit log covers access failures and deletions and names an action group. A responder acknowledged a test notification. The log goes to the monitored destination set by KV-STD-011. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/key-vault/general/alert) |
| KV-STD-011 | Must | Send the AuditEvent log to a Log Analytics workspace in resource-specific mode. | Without the audit log nobody can show who read, changed or deleted a secret, key or certificate. | A diagnostic setting sends the AuditEvent category to the workspace in resource-specific mode, and rows appear in AZKVAuditLogs. | None | The vault must keep an existing AzureDiagnostics setting, until its owner approves the move. | [Our choice](https://learn.microsoft.com/en-us/azure/key-vault/general/monitor-key-vault-reference) |
| KV-REQ-013 | Must | Alert a named responder on vault availability, latency, saturation and errors. | A vault that slows or fails stops the workloads that read it, and nobody learns of it until users complain. | Alert rules cover availability, latency, saturation and error rate and name an action group. A responder acknowledged a test notification. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/alert) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-010 | Must | Turn on Defender for Key Vault. | Without it nobody is told of unusual or harmful attempts to reach the vault. | The Defender for Key Vault plan is on for the subscription that holds the vault. | None | A non-production environment, where the security owner accepts the risk. | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-key-vault-introduction) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-001 (was KV-REQ-003) | Must | Use a separate vault for each application, region and environment, and each tenant if multitenant. | One vault shared by many workloads gives each of them the access, throttling limit and failure of the others. | Each vault names one application, one region and one environment, and one tenant for a multitenant service. No vault holds secrets of two of these. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) |
| KV-STD-008 | Must | Put a CanNotDelete lock on the vault. | A lock stops an ordinary delete request from removing a vault that workloads still use. | A lock with level CanNotDelete exists on the vault itself. A lock covers the control plane only, so it does not protect individual secret versions. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-REQ-014 | Must | Use control plane API version 2026-02-01 or later in every tool that manages the vault before 27 February 2027. | Microsoft retires the older control plane versions on that date, and a tool that still uses one then fails. | An inventory lists the control plane API version that each provider, SDK, script and command line tool uses. None is older than 2026-02-01 after the date. Data plane API versions are not affected. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KV-STD-007 | Must | Tag the vault with non-blank cost_centre, owner, environment and data_classification. | Without tags nobody can find the owner or the cost of the vault. The four key names are this project's choice. | The vault carries all four tag keys with non-blank values. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) |
| KV-REQ-007 | Must | Tag the vault and its private endpoint with the four required tag keys. | Without tags nobody can find the owner of the vault or of the endpoint that serves it. | The vault and its private endpoint carry cost_centre, owner, environment and data_classification with non-blank values. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| KV-STD-001 | You set it | Not checked | None | No test or policy checks how many applications use a vault. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| KV-STD-002 | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py), [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl), [test_secure_module_settings.py](../../scripts/tests/test_secure_module_settings.py), [key-vault.md](../../architecture/runbooks/key-vault.md) | The setting is checked on the plan. No Azure test reads it back after apply. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| KV-STD-003 | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py) | The setting is checked on the plan only. No policy control names it. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| KV-STD-004 | [key-vault](../../infra/terraform/modules/security/key-vault) | GR-005 | [GR_005_key_vault_rbac.py](../../infra/policy-as-code/checkov/key-vault/checks/GR_005_key_vault_rbac.py), [GR_005.rego](../../infra/policy-as-code/opa/key-vault/GR_005.rego), [GR_005_test.rego](../../infra/policy-as-code/opa/key-vault/GR_005_test.rego), [GR-005-key-vault-rbac.json](../../infra/policy-as-code/azure-policy/key-vault/GR-005-key-vault-rbac.json), [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py), [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl), [test_secure_module_settings.py](../../scripts/tests/test_secure_module_settings.py), [key-vault.md](../../architecture/runbooks/key-vault.md) | An existing vault keeps its current model until someone changes it, so check each vault. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| KV-STD-005 | [key-vault](../../infra/terraform/modules/security/key-vault) | GR-006 | [GR_006_key_vault_purge_protection.py](../../infra/policy-as-code/checkov/key-vault/checks/GR_006_key_vault_purge_protection.py), [GR_006.rego](../../infra/policy-as-code/opa/key-vault/GR_006.rego), [GR_006_test.rego](../../infra/policy-as-code/opa/key-vault/GR_006_test.rego), [GR-006-key-vault-purge-protection.json](../../infra/policy-as-code/azure-policy/key-vault/GR-006-key-vault-purge-protection.json), [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py), [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl), [key-vault.md](../../architecture/runbooks/key-vault.md), [GR-006-secrets-and-keys.md](../../architecture/standards/all-resources/GR-006-secrets-and-keys.md) | Apply GR-006 to the disposable test exception. Record the owner, scope, safeguards, expiry and disposal evidence. The plan rule still denies disabled protection. Do not claim an exception as a pass. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| KV-STD-006 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | No alert rule exists in code and none has been tested. The alert design, retention and cost belong to the monitoring owner. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| KV-STD-007 | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py) | | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| KV-STD-008 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md), [baseline.tftest.hcl](../../infra/terraform/examples/key-vault/tests/baseline.tftest.hcl) | The example requests CanNotDelete by default. The reusable module has no lock unless you pass one, because its input defaults to null. The 11 December 2026 lock test used an explicitly configured lock. Before release, match the planned lock parent to the vault ID and inspect the level. Stop for a missing or unresolved binding. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| KV-STD-009 | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md), [test_key_vault_planned_vault.py](../../infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py) | The module passes soft_delete_retention_days to the vault and validates 7 to 90 days. Its default is 90. Check the approved value before creation and read it back afterwards. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| KV-STD-010 | You set it | Not checked | None | The plan is a subscription setting outside the module. No code or policy turns it on. Its cost is the adopter's and is not stated here. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| KV-STD-011 | [diagnostic-setting](../../infra/terraform/modules/management/diagnostic-setting) | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/management/diagnostic-setting/tests/baseline.tftest.hcl) | The vault module has a diagnostic settings input that is empty by default, so nothing is sent unless you pass one. The 11 December 2026 Azure test read 14 audit rows. Whether each category is delivered is not tested. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| KV-STD-012 | [key-vault](../../infra/terraform/modules/security/key-vault) | Not checked | None | The module takes a subnet and a private DNS zone as required inputs. The Azure test reads the Approved endpoint connection and compares the private DNS A record with the endpoint address (15 December 2026, East US); both are mapped to KV-STD-002. Name resolution from a client in the network is not tested. Version 1 held this outcome in KV-STD-002. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| KV-REQ-007 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/security/key-vault/tests/baseline.tftest.hcl) | Tagging is a deployment setting, not an operating step. The test does not show that the endpoint tags are applied. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| KV-REQ-008 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | No access test or review exists. The module creates no role assignment. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| KV-REQ-009 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | One certificate rotation was rehearsed in a throwaway vault on 25 December 2026, with a small local server as the consumer. No secret or key rotation, automatic renewal or real workload has been tested. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| KV-REQ-010 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | No recovery exercise has been run. The lock and diagnostic tests do not show recovery. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| KV-REQ-011 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | No load test exists. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| KV-REQ-012 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | Targets are not set and nothing has been exercised. Object backup restores only inside the same subscription and geography. Test kit exception, accepted by the repository owner on 26 December 2026. A throwaway vault has no agreed recovery targets to test against. The requirement still applies to adopters. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics) |
| KV-REQ-013 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | No alert has been created or tested. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| KV-REQ-014 | You set it | Not checked | [key-vault.md](../../architecture/runbooks/key-vault.md) | No check reads the API versions that other tooling uses. The provider version does not show the API version. An upgrade of the API does not move an existing vault off access policies. | [OE:04](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/tools-processes) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 12 |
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
| KV-MS-017 | Use Azure Policy to govern vault configuration. | You do it | [KeyVault.md](../../infra/policy-as-code/KeyVault.md). Definitions for public network access and tags exist, default to Audit and were evaluated in Azure with that effect. None is left assigned. You assign them. Built-in definitions are listed by Microsoft; their effects were not checked. |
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

KV-REQ-007, KV-REQ-014, KV-STD-003, KV-STD-007, KV-STD-008, KV-STD-010, KV-STD-011, KV-STD-012.
