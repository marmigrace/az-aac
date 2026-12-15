---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# App Configuration standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision App Configuration.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-003 | Must | Use private endpoints for reader and publisher access.<br>Applies when: The tier supports private endpoints. | Unrestricted clients can attempt to read internal configuration. | Confirm the store resolves privately and test both a runtime refresh and a release from approved networks. | `true`<br>Input `use_private_endpoint`<br>Our choice: Keep configuration traffic private. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-private-endpoint) |
| APPCFG-STD-004 | Must | Disable public network access to the store.<br>Applies when: The store offers this control. | An alternative public route can bypass the intended boundary. | Check the setting is off and an authenticated request from outside the permitted network fails. | `Disabled`<br>Input `public_network_access`<br>Our choice: Reduce exposure to unauthorised clients. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-005 | Must | Assign App Configuration Data Reader to read-only applications.<br>Applies when: The workload only reads configuration. | Write access allows a compromised reader to change feature behaviour. | Verify refresh succeeds and an attempted write fails under the application identity. | `App Configuration Data Reader`<br>Input `reader_role`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-enable-rbac) | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-enable-rbac) |
| APPCFG-STD-006 | Must | Disable access key authentication after migrating every client to Entra ID. | Disabling key access deletes all keys and can interrupt dependent applications. | Confirm no key usage over [your: observation window], then verify identity access works with keys disabled. | `false`<br>Input `access_keys_enabled`<br>Our choice: Remove shared credentials. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-app-configuration/howto-disable-access-key-authentication) |
| APPCFG-STD-007 | Must | Store secret values in Key Vault instead of configuration entries.<br>Applies when: A setting needs a secret. | A configuration export can expose plain credentials. | Check settings contain references only and verify the application identity resolves each authorised secret. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-008 | Must | Require encrypted transport for every configuration read or write. | A readable response can expose sensitive workload settings. | Verify both deployment and runtime clients reject invalid certificates and insecure transport. | None | Approved exception only | Our choice |
| APPCFG-STD-009 | Must | Test key rotation while the current encryption key still works.<br>Applies when: The store uses a customer-managed key. | Losing key access can block decryption. | Verify the store identity can use the next key and read a protected value after rotation. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-customer-managed-keys) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-010 | Must | Define safe behaviour when the store cannot serve a refresh. | An outage can leave a harmful feature enabled. | Test startup and refresh during disconnection and verify the approved fallback or safe stop for each critical setting. | None | Approved exception only | Our choice |
| APPCFG-STD-017 | Must | Test refresh demand at peak application scale. | A simultaneous refresh can overwhelm the store. | Trigger a representative restart and confirm request volume and throttling stay within [your: service limits]. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-001 | Must | Set the soft-delete retention period when creating the store.<br>Applies when: The selected tier supports soft delete. | The retention period cannot change after creation. | Compare the deployed period with [your: approved retention period] before onboarding applications. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-soft-delete) |
| APPCFG-STD-002 | Must | Enable purge protection after reviewing the retention decision.<br>Applies when: The selected tier supports purge protection. | Disabling protection later is impossible and an incorrect retention period can delay name reuse. | Check the agreed retention and verify purge protection is on. | `true`<br>Input `purge_protection`<br>Our choice: Preserve the recovery window. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-app-configuration) |
| APPCFG-STD-011 | Must | Rehearse recovery of the store with its external dependencies. | Restored settings alone do not restore access or connectivity. | Rebuild roles, identities, private connectivity and subscriptions as applicable, then test a real client refresh. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-012 | Must | Alert on prolonged configuration refresh failures. | Clients can silently run stale settings. | Simulate a failed refresh and verify notification before [your: maximum configuration age]. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-013 | Must | Alert on unexpected changes to protected settings. | A changed flag can disable a safeguard without a code release. | Trace an unplanned test change to the affected key, actor and security responder without logging its value. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-014 | Must | Review the support status of every management interface used by automation. | An expired preview version can halt store provisioning. | Compare each pinned interface with the published lifecycle and record a migration date for retiring versions. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-015 | Must | Review the deletion list before a strict import.<br>Applies when: The import uses strict mode. | A strict KVSet import can delete unrelated settings across labels. | Compare every existing key and label with the input file and obtain approval for each removal. | `false`<br>Input `strict_import`<br>Our choice: Avoid unintended deletions. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-app-configuration/howto-import-export-data) |
| APPCFG-STD-016 | Must | Retain a tested rollback version for each configuration release. | A bad setting can affect all clients at once. | Revert to a known snapshot or controlled export in a rehearsal and verify the expected client behaviour. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-snapshots) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APPCFG-STD-018 | Must | Apply the four GR-003 tags to every taggable resource at creation.<br>Applies when: The resource supports tags. | Missing tags leave shared charges unallocated. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. | None | Approved exception only | Our choice |
| APPCFG-STD-019 | Should | Review store costs against the measured configuration refresh rate. | Frequent polling across many instances can exhaust a tier allowance. | Compare observed requests, replica usage and storage with the chosen tier and [your: freshness target]. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| APPCFG-STD-001 | [app-configuration](../../infra/terraform/modules/integration/app-configuration) | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl) | Verify the selected retention period meets the agreed recovery window before store creation. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| APPCFG-STD-002 | [app-configuration](../../infra/terraform/modules/integration/app-configuration) | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl) | No App Configuration recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| APPCFG-STD-003 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| APPCFG-STD-004 | [app-configuration](../../infra/terraform/modules/integration/app-configuration) | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl) | Verify private resolution and public access denial from representative clients. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| APPCFG-STD-005 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APPCFG-STD-006 | [app-configuration](../../infra/terraform/modules/integration/app-configuration) | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl) | Verify all clients use identity authentication and previously issued keys fail. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APPCFG-STD-007 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration access test is recorded. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| APPCFG-STD-008 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration encryption check is recorded. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| APPCFG-STD-009 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration encryption check is recorded. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| APPCFG-STD-010 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| APPCFG-STD-011 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| APPCFG-STD-012 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration alert test is recorded. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| APPCFG-STD-013 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration threat detection test is recorded. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| APPCFG-STD-014 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration lifecycle check is recorded. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| APPCFG-STD-015 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration release check is recorded. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| APPCFG-STD-016 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration release check is recorded. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| APPCFG-STD-017 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No App Configuration resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test), [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs) |
| APPCFG-STD-018 | [app-configuration](../../infra/terraform/modules/integration/app-configuration) | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl) | Verify deployed store tags against the approved cost catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| APPCFG-STD-019 | You set it | Not checked | [app-configuration-operations.md](../../architecture/runbooks/app-configuration-operations.md) | No comparison of measured usage with service costs is recorded. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 9 |
| Cost Optimization | 3 |
| Operational Excellence | 4 |
| Performance Efficiency | 1 |
