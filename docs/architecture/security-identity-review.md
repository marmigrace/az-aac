# Batch 22 security and identity assurance checkpoint

Targeted review on 12 December 2026 of the four security reference architectures at [starting revision](https://github.com/marmigrace/az-aac/tree/f1531745e3c67ab138c726b089035815c4a5200b). Tracks [issue 180](https://github.com/marmigrace/az-aac/issues/180). This is not independent acceptance or full claim verification.

| Finding | Severity | Correction | Evidence still required |
| --- | --- | --- | --- |
| ID-01 | High | Reconcile managed identity standard, pattern, component, root, tag checks, runbook and 11 December test; remove contradictory stale claims. | Workload token exchange, target grants and denial, tenant controls. |
| ID-02 | High | Constrain shared identities to one workload/environment under MI-STD-001; direct grants for time-sensitive changes; reattach recreated identities. | Revocation timing and actual target containment exercise. |
| KV-01 | High | Record object-by-object backup, version limits, restore boundaries, independent copies and compromise sequence. | Recovery rehearsal and consumer transaction, backup custody and version inventory. |
| KV-02 | Medium | Reconcile configuration and diagnostics evidence without claiming live policy assignment or consumer access. | Private DNS, allowed/denied data calls, alert delivery and policy assignment. |
| DF-01 | High | Distinguish serverless container posture from runtime detection; verify actual coverage and signal delivery. | Real signal and coverage reconciliation per resource. |
| DF-02 | High | Review cost and coverage before Defender portal migration; resource exceptions are not retained. | Per-subscription cost and coverage approval, reconcile after migration. |
| EI-01 | High | Validate access tokens at resource API and enforce subject, actor, tenant and operation/customer-data permissions. | Cross-customer negative tests, wrong token and app-only denial. |
| EI-02 | High | Check default-domain bypass, proxy recovery and separate M2M entitlement. | Sign-in flows, bypass denial, renewal and support-assisted recovery. |

## Primary source evidence

Opened on 12 December 2026. Exact quotes are short anchors, not proof of all claims.

| Finding | Microsoft Learn page | Quote |
| --- | --- | --- |
| ID-02 | [Managed identity best practices](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations) | "maintain a cache per resource URI for around 24 hours" |
| ID-02 | [WAF identity and access](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) | "Limit access exclusively to as necessary." |
| KV-01 | [Key Vault backup](https://learn.microsoft.com/en-us/azure/key-vault/general/backup) | "backup more than 500 past versions"; "fully independent of the original." |
| KV-02 | [Secure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | "Disable public network access and use Private Endpoints only" |
| KV-02 | [API version migration](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version) | "All Key Vault control plane API versions before `2026-02-01` retire on February 27, 2027." Existing warning confirmed. |
| DF-01 | [Serverless container posture](https://learn.microsoft.com/en-us/azure/defender-for-cloud/posture-for-serverless-containers) | "Runtime threat detection and active response aren't included." |
| DF-02 | [Defender portal migration](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-portal/plan-management-changes-defender-portal) | "Existing resource-level configurations aren't preserved" |
| EI-01 | [Access tokens](https://learn.microsoft.com/en-us/entra/identity-platform/access-tokens) | "The resource server should validate the access token" |
| EI-01 | [Claims validation](https://learn.microsoft.com/en-us/entra/identity-platform/claims-validation) | "The actor (client app) is authorized." |
| EI-02 | [External tenant overview](https://learn.microsoft.com/en-us/entra/external-id/customers/overview-customers-ciam) | "you must use the M2M Premium add-on" |
| EI-02 | [Custom domains](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-custom-url-domain) | Rechecked configuration prerequisites; support-assisted unblocking unverified. |

Repository evidence: [managed identity test](../../infra/tests/azure/managed-identity/evidence-2026-12-11.md), [Key Vault test](../../infra/tests/azure/key-vault/evidence-2026-12-11.md) and [Key Vault diagnostics](../../infra/tests/azure/key-vault/evidence-2026-12-11-diagnostics.md). No new Azure run.

## Validation boundary

The four logical diagram sources are mirrored in their document fences. The diagrams are guidance and use conceptual nodes; icon-based focused deployment views and rendered visual review are not claimed here. Full repository tests cannot run locally because GitHub DNS resolution fails. Leave source maturity unchanged. New primary sources are candidates, not approved sources. Verify all remaining claims, rendered diagrams, and independent reviewer acceptance before closing the batch. Two additional source URLs could not be opened: Defender for Containers support and workload identities Conditional Access; no new claims depend on them. No Terraform, policy, workflow, billing, or deployment changes.
