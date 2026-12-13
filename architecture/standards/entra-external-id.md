---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Entra External ID standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Entra External ID.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-001 | Must | Record customer sign-in endpoints and application trust boundaries. | Unexpected endpoints can bypass intended controls. | Review hosted or custom routes, registered redirects and approved client flows. | Approved exception only | Our choice |
| EID-STD-002 | Must | Block default-domain bypass where a custom-domain web application firewall is required.<br>Applies when: A custom-domain web application firewall is the chosen protection. | Alternate sign-in paths can bypass the edge policy. | Test the protected and default domains and record supported blocking or an approved exception. | If blocking is unsupported, require a named risk owner, expiry, compensating controls and a dated bypass test. Retest before expiry. | [Our choice](https://learn.microsoft.com/en-us/entra/architecture/deployment-external-operations) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-003 | Must | Use an external tenant for customer identity workloads. | A workforce tenant does not match the chosen customer model. | Inspect tenant type and app registration scope. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-create-external-tenant-portal) |
| EID-STD-004 | Must | Separate production customer identity configuration from non-production. | A test change can interrupt live sign-in or expose customer data. | Review tenant boundaries, credentials, roles and release paths. | Approved exception only | Our choice |
| EID-STD-005 | Must | Require multifactor authentication for administrator and customer journeys covered by the security baseline. | Stolen credentials can otherwise grant access. | Test the actual authentication method and approach, including emergency access. | Unsupported customer journeys need explicit risk acceptance covering exposed data, actions and compensating controls. | [Our choice](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-multifactor-authentication-customers) |
| EID-STD-006 | Must | Restrict privileged tenant roles to authorised administrators. | Broad directory roles can change customer access. | Review standing and activated roles, emergency access and denied privileged operations. | Approved exception only | Our choice |
| EID-STD-007 | Must | Require access-token validation at every protected application API. | Sign-in or a token for another resource does not authorise this API. | Test signature, issuer, expiry, audience, tenant and required scope or role. Reject ID tokens as API credentials. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/identity-platform/access-tokens) |
| EID-STD-008 | Must | Require customer-level resource authorisation in the application API. | An access token from a shared tenant does not grant access to another customer's data. | Test allowed and denied requests across distinct customer accounts and inadequate permissions. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/identity-platform/claims-validation) |
| EID-STD-009 | Must | Remove client credentials from public application registrations. | Browser and mobile applications cannot protect a client secret. | Inspect registrations and app artefacts for secrets or private keys. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/architecture/deployment-external-operations) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-010 | Must | Protect confidential client and federation credentials in an approved secret store.<br>Applies when: The client or federation uses confidential credentials. | Leaked or expired credentials compromise sign-in. | Review access, credential type, rotation and expiry alerts. Prefer certificates where supported. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-011 | Must | Test sign-in dependencies against [your: availability and latency targets]. | Provider, domain or extension failures can block sign-in. | Test degraded dependency behaviour and timeouts without bypassing access checks. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-012 | Must | Rehearse recovery of external tenant configuration and customer account access. | Microsoft Entra Backup and Recovery does not support external tenants. | Record configuration reconstruction, permitted recovery data, re-registration and account re-linking. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/backup/backup-difference-report-recovery-model) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-013 | Must | Collect authentication and directory activity logs at the approved monitoring destination. | Unobserved failures and privileged changes delay response. | Test log availability, retention, alerts and access to customer records. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-014 | Must | Apply bot and sign-up abuse controls to public customer identity journeys. | Automated sign-up and credential abuse cause fraud or service exhaustion. | Test supported bot, rate and fraud controls and measure false positives. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/architecture/deployment-external-operations) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-015 | Must | Review authentication approach and runtime support before changing user flows. | A method supported in one approach may fail in another. | Record API or SDK support for sign-in, MFA, passkeys and recovery where used. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-multifactor-authentication-customers) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-016 | Must | Record the approved country or region before creating an external tenant. | The selected country or region cannot be changed later. | Review the privacy and residency decision against the tenant creation setting. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-create-external-tenant-portal) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| EID-STD-017 | Should | Review monthly active users and extension demand against [your: customer identity budget]. | Usage, messaging and dependencies may increase cost. | Compare peak requests, SMS, tenant charges and dependency costs. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| EID-STD-001 | You set it | Not checked | None | Scope: External tenants for customer identity, not workforce B2B or legacy Azure AD B2C. App registrations, user flows, token trust and supported extensions. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| EID-STD-002 | You set it | Not checked | None | Test both domains through the protected path and attempt direct access to the default domain. If blocking is unsupported, stop until the risk owner records the compensating control, scope and expiry. A successful custom domain sign-in cannot prove bypass prevention. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| EID-STD-003 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| EID-STD-004 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| EID-STD-005 | You set it | Not checked | None | Test administrators, emergency access and each covered customer journey separately. Retain sign-in evidence for each required challenge and denial. The customer MFA reference does not substantiate administrative coverage. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| EID-STD-006 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| EID-STD-007 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| EID-STD-008 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| EID-STD-009 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| EID-STD-010 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| EID-STD-011 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [PE:01](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-targets) |
| EID-STD-012 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| EID-STD-013 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| EID-STD-014 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| EID-STD-015 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| EID-STD-016 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| EID-STD-017 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 13 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 3 |
