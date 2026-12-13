---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# App Service standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision App Service.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-002 | Must | Use a separate private endpoint for each app slot, including production.<br>Applies when: The app supports private endpoints. | A private production app can still have an exposed staging site. | Resolve the application and deployment hostnames from the approved networks and confirm they use that slot's private address. | `true`<br>Input `use_private_endpoint`<br>Our choice: Keep release traffic inside approved networks. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | [Our choice](https://learn.microsoft.com/en-us/azure/app-service/overview-private-endpoint) |
| APP-STD-003 | Must | Disable direct public access to each app origin.<br>Applies when: The origin offers a public access switch. | Direct requests can bypass the approved front end. | Confirm public access is disabled on the app and each slot, then verify external requests fail. | `Disabled`<br>Input `public_network_access`<br>Our choice: Reduce exposure to unauthorised clients. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/app-service-web-apps) |
| APP-STD-004 | Must | Route outbound dependencies through the approved network path. | Inbound isolation leaves application egress uncontrolled. | From the running app, confirm each required dependency resolves and connects through the agreed route. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-005 | Must | Disable basic authentication for publishing. | Reusable deployment credentials let a leaked password change production code. | Check both publishing credentials switches are off and the release identity can still deploy. | `false`<br>Input `basic_publishing_auth`<br>Our choice: Prevent password-based releases. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/app-service/configure-basic-auth-disable) |
| APP-STD-006 | Must | Assign a separate managed identity to each app that calls supported Azure services.<br>Applies when: The destination supports managed identity. | Shared identities extend a compromise to unrelated data. | Inspect the identity and test access to its assigned resource and denial elsewhere. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/app-service-web-apps) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-007 | Must | Require Transport Layer Security (TLS) 1.2 or later for application and deployment traffic. | Old protocols expose session data. | Check each endpoint rejects protocols below the approved minimum. | `1.2`<br>Input `minimum_tls_version`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/app-service/overview-security) | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/app-service/overview-security) |
| APP-STD-008 | Must | Enable secure web traffic only. | Callers can otherwise submit data over an unencrypted connection. | Verify the HTTPS Only setting is on and plain requests cannot serve application content. | `true`<br>Input `https_only`<br>Our choice: Require an encrypted application connection. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-009 | Must | Enable zone redundancy on the hosting plan.<br>Applies when: The service must survive a zone outage and the plan supports zones. | Losing a zone can take every worker offline. | Check regional and plan eligibility, the enabled setting and surviving worker capacity under load. | `true`<br>Input `zone_redundant`<br>Our choice: Keep workers available during a zone outage. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-app-service) |
| APP-STD-010 | Must | Test the combined peak load of apps sharing a plan.<br>Applies when: Several apps share workers. | A busy neighbour can exhaust worker capacity. | Compare response times and worker utilisation during concurrent peaks with [your: service targets]. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-001 | Must | Store required container data on persistent storage.<br>Applies when: The web app writes data it must keep. | Linux custom containers can lose local writes on restart. | Restart a test container and confirm files needed for recovery survive. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container) |
| APP-STD-011 | Must | Rehearse rebuilding the app from the approved release. | An app backup alone may omit linked databases or external settings. | Verify the rebuilt app can serve a test request with restored configuration and independently recovered data. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-012 | Must | Alert on sustained failures of a representative application request. | A running worker may still fail to serve users. | Trace an induced dependency failure through application logs to the responder within [your: alert window]. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-013 | Must | Enable Defender for App Service for eligible apps.<br>Applies when: The selected hosting plan supports this protection. | An active attack can escape ordinary availability monitoring. | Confirm the plan covers the app and a sample alert reaches the security responder. | `true`<br>Input `defender_enabled`<br>Our choice: Detect suspicious activity against the web app. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/app-service-web-apps) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-014 | Must | Run each app on a supported language runtime.<br>Applies when: The app uses a platform runtime. | Unsupported runtimes can lose security fixes. | Match the deployed runtime to the support schedule and check the owner has a dated upgrade plan. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/app-service/language-support-policy) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-015 | Must | Test rollback before routing traffic to a new release. | A deployment can change settings or break image pulls. | Redeploy the previous build in a test environment and confirm the expected version responds. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APP-STD-016 | Must | Apply the four GR-003 tags to every taggable resource at creation.<br>Applies when: The resource supports tags. | Missing tags leave shared charges unallocated. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. | None | Approved exception only | Our choice |
| APP-STD-017 | Should | Review idle worker capacity after demand changes. | Unused capacity can keep shared plan costs high. | Compare allocated workers, peak demand and resilience headroom with the last capacity decision. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| APP-STD-001 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| APP-STD-002 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| APP-STD-003 | [app-service](../../infra/terraform/modules/compute/app-service) | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) | Verify refused access to the live origin from outside the permitted network. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| APP-STD-004 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| APP-STD-005 | [app-service](../../infra/terraform/modules/compute/app-service) | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) | Test rejection of basic publishing credentials at both FTP and SCM endpoints. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| APP-STD-006 | [app-service](../../infra/terraform/modules/compute/app-service) | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) | Check deployed identity isolation and verify effective privileges for each dependency. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APP-STD-007 | [app-service](../../infra/terraform/modules/compute/app-service) | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) | Verify rejection of older TLS versions on application and deployment endpoints. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| APP-STD-008 | [app-service](../../infra/terraform/modules/compute/app-service) | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) | Test HTTP handling and the HTTPS response at the deployed origin. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| APP-STD-009 | [app-service](../../infra/terraform/modules/compute/app-service) | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) | Verify regional and plan support, available capacity and behaviour during a zone outage. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| APP-STD-010 | You set it | Not checked | None | No App Service resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test), [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling) |
| APP-STD-011 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| APP-STD-012 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service alert test is recorded. | [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| APP-STD-013 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service threat detection test is recorded. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| APP-STD-014 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service lifecycle check is recorded. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| APP-STD-015 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service release check is recorded. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| APP-STD-016 | [app-service](../../infra/terraform/modules/compute/app-service) | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) | Verify deployed app and plan tags against the approved cost catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| APP-STD-017 | You set it | Not checked | [app-service-operations.md](../../architecture/runbooks/app-service-operations.md) | No App Service cost check is recorded. | [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 9 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 1 |
