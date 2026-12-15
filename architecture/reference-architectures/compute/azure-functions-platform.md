---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Functions platform

This is guidance for offering [Azure Functions](https://learn.microsoft.com/azure/azure-functions/functions-overview)
to several teams as a shared platform service. Azure Functions runs your code
when an event happens, without you managing servers. The narrow implementation below supplies selected configuration.

**Use it if** you run, or plan to run, event-driven code and need agreed
hosting, access, network and operating rules. It does not design your functions,
event schemas or application.

**Decide these first:**

1. Who owns the platform, and who owns each app.
2. Which hosting plan and runtime. The default for new serverless apps is the
   Flex Consumption plan.
3. How callers, triggers and storage are authenticated and reached.
4. How you release, roll back and recover.
5. What it may cost, and who watches the spend.

Then follow [Start here](#start-here).

**Check these before you design or change anything:**

- By default, a Flex Consumption deployment or configuration change restarts all
  instances. Running executions are
  [forcefully terminated](https://learn.microsoft.com/azure/azure-functions/flex-consumption-site-updates).
- You cannot move an existing app into or out of Flex Consumption in place. You
  create a new app and redeploy the code.
- Function apps on the end-of-life v3 runtime on Linux Consumption
  [stop running after 30 September 2026](https://learn.microsoft.com/azure/azure-functions/functions-versions).
  That date has passed.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Not deployable |
| Version | 0.1 |
| Domain | Compute, with integration, security and operations dependencies |
| Owner | Compute platform owner recommended. Unassigned |
| Last reviewed | 2026-12-08. Repository context and the cited pages. Independent source check pending |

## Business need and applicability

The [compute guide](../../tech-select-guide/technology-selection-guide-compute.md)
identifies Functions for event-driven code and short-lived processes. This
document recommends a shared hosting and integration contract. It does not cover
function, event schema or application design.

Each workload team must check trigger behaviour, execution duration,
dependencies and operating constraints for its chosen plan. The guide's examples
are not universal limits. The sponsor, deployed baseline, target and demand are
unknown. Your organisation supplies them.

### How Functions works

| Term | Meaning |
| --- | --- |
| Function app | The Azure resource that holds and runs your functions |
| Trigger | The event that starts a function, such as an HTTP request, timer or queue message |
| Binding | A declared connection that reads data into a function or writes it out |
| Hosting plan | How the app gets compute, scales and is billed |
| Flex Consumption | The serverless hosting plan Microsoft recommends. Linux only |
| Isolated worker model | .NET code runs in its own process, separate from the Functions host |
| Host storage | The storage account every function app needs to operate |
| Cold start | The delay while a new instance starts |
| Idempotent | Processing the same event twice has the same result as processing it once |
| Dead-letter or poison queue | Where a message goes after it repeatedly fails |

### Platform service contract

| Element | Recommended interface or gap |
| --- | --- |
| Consumers and interfaces | Authorised teams deploy function apps and configure approved triggers and bindings through agreed interfaces. Clients, API versions and eligibility TBD |
| Variants and prerequisites | See the rules and plan tables below. Consumers provide event source, runtime, identity, dependency, capacity and recovery needs. No variant is agreed |
| Expectations | Support hours, availability, latency, throughput, recovery time and recovery point objectives (RTO and RPO) and execution targets TBD. No service level objective agreed |
| Ownership | The platform team is recommended to own hosting, deployment access and platform telemetry. The consumer owns code, trigger semantics, event handling and application recovery. Source, storage and provider responsibilities must be agreed |

Sharing happens at the subscription, network and monitoring level. A Flex
Consumption plan holds only one app, so each app has its own plan.

**Plan and runtime rules:**

- For new serverless apps, use Flex Consumption, as
  [Microsoft recommends](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale).
- Check every candidate plan and runtime, including container hosting where
  appropriate, for compatibility.
- The Consumption plan is legacy.
- Do not create new apps on Linux Consumption. Microsoft's table calls it
  "Retired", while the same page says it is retiring on 30 September 2028.
- Move existing Linux Consumption apps to Flex Consumption before that date.
  Apps on Windows Consumption are not currently affected by it.
- Only runtime 4.x is
  [supported](https://learn.microsoft.com/azure/azure-functions/functions-versions).
  Support for 1.x ended on 14 September 2026, and 2.x and 3.x are unsupported.
  Migrate those apps now.
- Do not use the .NET in-process model. Its support ended on 10 November 2026
  ([supported languages](https://learn.microsoft.com/azure/azure-functions/supported-languages), FN-SRC-007).
  Move such apps to the isolated worker model.
- Target .NET 10 or later, or .NET Framework 4.8.1 on a plan that supports
  Windows. Check end-of-support dates on
  [supported languages](https://learn.microsoft.com/azure/azure-functions/supported-languages).
- Microsoft pages differ. The supported languages table lists .NET 11, .NET 10
  and .NET Framework 4.8.1. The
  [isolated worker guide](https://learn.microsoft.com/azure/azure-functions/dotnet-isolated-process-guide)
  and [Flex Consumption page](https://learn.microsoft.com/azure/azure-functions/flex-consumption-plan)
  still list .NET 8 and 9.
- Linux Consumption apps must move to Flex Consumption before they can use
  .NET 10 or later.

**Check these Flex Consumption limits before you choose it**
([source](https://learn.microsoft.com/azure/azure-functions/flex-consumption-plan)):

- Linux only. Windows and .NET Framework apps need another plan.
- The hosting options page lists Linux worker-only containers on Flex as
  preview (FN-SRC-004). Do not treat that as full custom-container support.
  Use a compatible generally available container hosting plan for that need.
- No deployment slots.
- One app per plan.
- Not available in all regions.
- The Blob storage trigger supports only the Event Grid source.
- No in-place migration to or from another plan.

**Choose a plan:**

| Plan | Choose it when | Operating system | Deployment slots, including production |
| --- | --- | --- | --- |
| Flex Consumption | New serverless apps with variable load | Linux | None |
| Premium | Apps run nearly continuously, need prewarmed instances or larger instances, or share a plan | Linux or Windows | 3 |
| Dedicated (App Service) | You have spare App Service capacity, or need predictable billing or manual scale | Linux or Windows | 1 to 20, by tier |
| Container Apps | You want to control the container image, or run beside other containers | Linux containers | Not supported |
| Consumption (legacy) | Existing apps that depend on Windows | Windows (Linux retired or retiring) | 2 |

| Plan | Private endpoint in, virtual network out | Execution timeout, default and maximum | Billing basis |
| --- | --- | --- | --- |
| Flex Consumption | Both | 30 minutes, unbounded | Executions, active instance memory, always-ready instances |
| Premium | Both | 30 minutes, unbounded | Core and memory time, at least one warm instance |
| Dedicated | Both | 30 minutes, unbounded with Always On | App Service plan rates |
| Container Apps | No private endpoint listed. Outbound is managed by the environment | 30 minutes, unbounded with at least one replica | Container Apps plan |
| Consumption | Neither | 5 minutes, 10 minutes | Executions, time and memory |

Source: [hosting options](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale).
On every plan, an HTTP triggered function has at most 230 seconds to respond.
"Unbounded" is not a promise to finish. Scale-in and platform updates give
running executions a limited grace period.

## Start here

The offline [Flex Consumption example](../../../infra/terraform/examples/functions/README.md)
covers the narrow Python 3.12 profile described under
[Implementation and guardrails](#implementation-and-guardrails) (untested in
Azure). The full onboarding and validation steps below are not automated here.
Use the linked Microsoft Learn pages to carry them out in a non-production
environment.

1. **Confirm fit.** Read the plan tables and Flex limits above. Done when the
   trigger, duration, region and runtime are all supported, and recorded.
2. **Name owners** for the platform, app, event source, security, network,
   operations and cost. Done when each has a name in your records.
3. **Choose the plan and runtime** (FN-DEC-001). Done when the choice and any
   reason for not using Flex Consumption are recorded.
4. **Set up host storage, identity and network** (FN-DEC-002). Done when the app
   starts using a managed identity and private names resolve to private
   addresses.
5. **Deploy a test function** from a versioned pipeline run. Done when the
   function appears in the app. A successful deployment alone does not prove the
   package is valid.
6. **Fire its trigger**, and also try a caller that must be refused. Done when
   the allowed call runs once and the refused call fails.
7. **Check telemetry.** Done when you can find that execution, and a forced
   failure, in your monitoring.
8. **Roll back once** (see [Operating model](#operating-model-deployment-and-guardrails)).
   Done when the previous version runs again and passes steps 6 and 7.

## Requirements and traceability

For provisioning requirements and verification steps, see the [Functions standard](../../standards/functions.md).

- FN-SRC-001: the linked compute guide and the authoring request.
- FN-SRC-002: [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), read 2026-12-08.
- FN-SRC-003: [Functions overview](https://learn.microsoft.com/azure/azure-functions/functions-overview).
- FN-SRC-004: [hosting options](https://learn.microsoft.com/azure/azure-functions/functions-scale).

Other pages are listed under [Additional sources](#additional-sources). The
author read them on 2026-12-08, and quotes are held in
`sources/claims/azure-functions-platform.yaml`. No independent check or source
approval has happened. Behaviour in your configuration remains **unverified**.
The authoring request is not a versioned requirement or approval.

| Requirement and source | Design response | Passes when | Owners |
| --- | --- | --- | --- |
| FN-REQ-001 (FN-SRC-001, FN-SRC-003, FN-SRC-004): provide a versioned execution and event interface | FN-DEC-001, contract | Each chosen runtime, trigger, plan, region and limit is recorded, and a test trigger runs on them | Platform and consumer |
| FN-REQ-002 (FN-SRC-002): protect identities, event paths and data | FN-DEC-002, GR-001, GR-002 | Allowed access succeeds, denied access fails, and encryption and transport settings match the approved baseline | Security and network |
| FN-REQ-003 (FN-SRC-001): establish recovery and delivery responsibilities | FN-DEC-003 | RTO, RPO, retry and replay owners are agreed, and a failure and recovery exercise meets them | Operations and consumer |
| FN-REQ-004 (FN-SRC-001, FN-SRC-002): manage scale, spend and attribution | FN-DEC-004, GR-003 | A load test stays within agreed concurrency and budget, and required tags are present | Platform and FinOps |
| FN-REQ-005 (FN-SRC-001): operate deployment and dependency changes | FN-DEC-003, FN-DEC-004 | A rollback and an alert have each been exercised from a written runbook | Operations and release |

All of this evidence is missing. The IDs are local to v0.1. Enterprise
requirement IDs, the repository revision and machine-readable traceability are
unverified. Acceptance is not agreed.

## Platform architecture and decisions

Logical view, guidance, version 0.1, reviewed 2026-12-15, owner unassigned.
It separates HTTP callers from event sources and distinguishes host storage,
optional deployment-package storage, data services and Key Vault. Editable source:
[functions-platform-logical.mmd](../../diagrams/functions-platform-logical.mmd).

```mermaid
flowchart LR
  accTitle: Azure Functions logical architecture
  accDescr: HTTP callers receive function responses. Source-specific events activate functions. The app uses host storage, data services and Key Vault.
  operator["External: operators, consumer teams and release pipeline"]
  http["External: HTTP callers"]
  events["External: event sources"]
  entra["External: Microsoft Entra ID"]
  subgraph app["Trust boundary: function app on a hosting plan"]
    fn["Recommended: functions<br/>managed identity"]
  end
  hostStorage["Recommended: host storage"]
  packageStorage["Optional: deployment package storage"]
  data["External: data services"]
  vault["External: Azure Key Vault"]
  monitor["External: Application Insights and monitoring"]
  operator -->|"configure and deploy"| app
  http -->|"HTTPS request"| fn
  fn -->|"HTTP response"| http
  events -->|"Trigger input (source-specific)"| fn
  fn -->|"get token"| entra
  fn -->|"Write host state"| hostStorage
  hostStorage -->|"Read host state"| fn
  packageStorage -->|"Read package when configured"| fn
  fn -->|"read and write"| data
  fn -->|"read secrets"| vault
  fn -->|"telemetry"| monitor
```

Operators and consumer teams configure and deploy the app. HTTP callers receive
responses from HTTP-triggered functions. Event sources activate event-triggered
functions according to their source-specific delivery model. The app reads and
writes host state, may read a deployment package when configured, accesses data
and secrets through its identity, and sends telemetry. The drawing is logical
and does not establish a deployed configuration. The deployment view below
separates network paths. The logical source passed validation and was rendered.
Visual inspection remains open. Follow the [diagram standard](../../diagrams/README.md).

Each connection is controlled separately: management, event delivery, data and
secrets. Storage and event infrastructure are dependencies. This platform does
not assume it supplies them. Delivery, duplicates, ordering, retries,
dead-lettering and replay depend on the source and its configuration. Consumer
and source owners must verify them.

| Component | Role and dependency |
| --- | --- |
| Function app and hosting plan | Execution interface and capacity (FN-REQ-001, FN-REQ-004). Runtime, version, scale, duration and networking support to be verified per workload |
| Trigger, binding and storage | Event and state interfaces (FN-REQ-001, FN-REQ-003). Compatibility, storage ownership and failure behaviour TBD |
| Identity, network and secrets | FN-REQ-002. Enterprise owners supply scoped permissions, DNS, network paths and secrets |
| Telemetry and release | FN-REQ-005. External monitoring, deployment, registry if applicable and rollback dependencies are unverified |

| Decision | Recommendation and trade-off | Status |
| --- | --- | --- |
| FN-DEC-001 | Default new serverless apps to Flex Consumption. Confirm plan and runtime through a trigger and dependency compatibility review, and record why another plan is needed. It is Linux only with no deployment slots. Simpler operations may restrict control | Recommended. Platform owner unconfirmed |
| FN-DEC-002 | Use managed identity, private access and authenticated callers by default, as set out below. More setup, and deployment must be able to reach a private app | Recommended. Security and network owners |
| FN-DEC-003 | Agree retry, idempotency, replay, state recovery, zone redundancy and region recovery with event and consumer owners. Retries may increase downstream load | Recommended. Operations and consumer owners |
| FN-DEC-004 | Measure scale, cold start and cost for representative demand. Set a maximum instance count. Always-ready capacity or another plan changes spend and latency | Recommended. Platform and FinOps owners |

### Deployment view

Illustrate private HTTP ingress, event execution and dependency access for an eligible plan. Event-source networking depends on its trigger.

![Functions event and dependency paths. Illustrate private HTTP ingress, event execution and dependency access for an eligible plan. Event-source networking depends on its trigger.](../../diagrams/functions-platform-deployment.drawio.svg)

The trigger row is conceptual, not a universal push topology. Identity and telemetry are shown in the logical view.

[Editable Draw.io source](../../diagrams/functions-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### FN-DEC-002: identity and network defaults

**What you get if you change nothing.** Clients can connect over HTTP or HTTPS.
With no access restriction rules, the app accepts traffic from any address. HTTP
functions require an access key unless set to `anonymous`
([securing Functions](https://learn.microsoft.com/azure/azure-functions/security-concepts)).
Flex Consumption deployment storage uses a connection string by default
([deployment settings](https://learn.microsoft.com/azure/azure-functions/flex-consumption-how-to#configure-deployment-settings)).

**Recommended defaults:**

| Path | Default |
| --- | --- |
| Inbound to the app | Disable public network access and use a private endpoint where the plan and trigger allow it |
| HTTP callers | Authenticate with Microsoft Entra ID, through App Service authentication or API Management. Keys alone are not enough |
| Outbound | Use virtual network integration to reach private dependencies |
| Host and deployment storage | Private access and [managed identity](https://learn.microsoft.com/azure/azure-functions/manage-connections), with shared key access disabled where all uses allow it |
| Triggers and bindings | Identity-based connections where the extension supports them |
| Other secrets | Key Vault references, with rotation. Record why identity could not be used. See [secrets and key management](../security/secrets-key-management-platform.md) |
| Transport | HTTPS only, minimum TLS 1.2 or higher (GR-002) |
| Management endpoints | Disable FTP and remote debugging, restrict the `scm` deployment endpoint, and isolate the `/admin` endpoints |

A public webhook or any other public access is an exception under GR-001. Record
the reason, compensating controls, accountable approver and review or expiry
date.

**Conditions to check:**

- The Consumption plan has no private endpoint or outbound virtual network
  support
  ([networking options](https://learn.microsoft.com/azure/azure-functions/functions-networking-options)).
- A private endpoint covers inbound traffic only. Virtual network integration
  covers outbound only.
- With network restrictions in place, deployment must come from inside the
  virtual network or an allowed address.
- Flex Consumption needs a dedicated subnet of at least /27, delegated to
  `Microsoft.App/environments`. Register the `Microsoft.App` resource provider.
  You cannot change the subnet size after assignment.
- Managed identity for host storage is fully supported on Flex Consumption and
  Dedicated. Premium and Consumption need a workaround for Azure Files.
- Blob, Event Hubs, Durable Functions and timer triggers rely on host storage.
  Check their extension versions support managed identity.
- Azure Files mounts on Flex Consumption authenticate with a storage account
  access key.

**Test it.** From an allowed client, call the app and expect success. Call from a
public network, without a token, and with the wrong identity, and expect refusal.
Confirm each private name resolves to a private address from the app and the
client.

### FN-DEC-003: failure and recovery

- Make functions idempotent where possible, so retries do not duplicate effects.
- Azure Functions is a
  [single-region service](https://learn.microsoft.com/azure/reliability/reliability-functions).
  For region recovery, you deploy to a second region and build the failover.
- Zone redundancy is available on Flex Consumption, Premium and Dedicated, not
  Consumption. Region support varies.
- For Flex Consumption and Premium, host storage must use zone-redundant storage
  (ZRS).
- On Flex Consumption, zone redundancy keeps at least two always-ready instances
  for each scaling function or group. The app no longer scales to zero.
- On Premium, you can enable zone redundancy only when you create the plan.
- Whether your workload needs zone or region resilience is your organisation's
  decision.

### Limits to verify for FN-DEC-004

The platform owner is recommended to check these against the
[Flex Consumption page](https://learn.microsoft.com/azure/azure-functions/flex-consumption-plan)
before onboarding. Values can change.

| Limit (Flex Consumption) | Value read 2026-12-08 |
| --- | --- |
| Instance memory | 512 MB, 2,048 MB or 4,096 MB |
| Maximum instance count | Settable from 1 to 1,000. It applies to each function group and excludes always-ready instances |
| Regional compute quota, shared by all Flex apps in a subscription | 250 cores (512,000 MB) by default. Lower for trial and student subscriptions. An increase can be requested |
| App start | Times out after 30 seconds |

Set a maximum instance count on every app to protect downstream services. Allow
for the number of function groups when you calculate it. On Premium, HTTP
triggers restricted to a private endpoint scale to at most 20 instances.

Landing zone, governance, identity, DNS, monitoring, event and data services are
supplied externally. The [Flex profile](../../patterns/compute/functions-standard.md) leaves these dependencies to their owners. If you use container
images, assess the [private ACR pattern](../../patterns/containers/private-acr.md)
separately. Its standalone registry passed an
[Azure component test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md),
while private pulls from Functions remain unverified.

## Security and Well-Architected assessment

The threat model and risk acceptance are missing. Residual risks and the
accountable approver are unverified.

| Threat | Requirement | Who tests what |
| --- | --- | --- |
| A public or key-only HTTP endpoint is invoked by an unwanted caller | FN-REQ-002 | Security and network owners test refusal of public and unauthenticated calls |
| A compromised event or deployment identity causes malicious executions | FN-REQ-002, FN-REQ-005 | Identity and release owners test scoped access and package provenance |
| Event loss, duplicates or replay corrupt state | FN-REQ-003 | Consumer and event owners test failure paths and reconcile data |
| Secrets or payloads in logs break confidentiality | FN-REQ-002 | Security and operations owners review telemetry and access |

Your code must also validate data from every trigger and input binding. The
platform does not do it.

| Pillar | Response and gap |
| --- | --- |
| Reliability | FN-REQ-003: test retries, recovery and dependency failures. Targets and evidence missing |
| Security | FN-REQ-002: apply the FN-DEC-002 defaults. Integrations and threat review unverified |
| Cost Optimization | FN-REQ-004: build a budget from the cost drivers below. Demand and budget unknown |
| Operational Excellence | FN-REQ-005: version runtime and deployment, monitor triggers and failures. Candidate runbook exists. Rehearsal missing |
| Performance Efficiency | FN-REQ-004: measure startup, concurrency and downstream capacity against the limits above |

### Cost drivers

The FinOps owner is recommended to own the estimate. Prices are not given here.

| Driver | Charge type | Your choice |
| --- | --- | --- |
| Flex executions and active instance memory | Usage. On demand has monthly free grants | Instance size and concurrency |
| Flex always-ready instances, including those zone redundancy adds | Standing baseline plus usage. No free grants | How many, if any |
| Premium plan | Standing baseline (at least one warm instance) plus usage from scale-out | Plan size and instance count |
| Dedicated plan | Standing | Plan size and instance count |
| Host and deployment storage | Billed separately | Redundancy |
| Application Insights telemetry | Usage | Log levels, [sampling](https://learn.microsoft.com/azure/azure-monitor/app/opentelemetry-sampling) and retention |
| Bandwidth and the services behind triggers and bindings | Billed separately | Sources and data paths |
| Private endpoints and other network components | Not checked | Network design |

Sources: [Flex Consumption billing](https://learn.microsoft.com/azure/azure-functions/flex-consumption-plan),
[Premium billing](https://learn.microsoft.com/azure/azure-functions/functions-scale)
and [other related costs](https://learn.microsoft.com/azure/azure-functions/functions-consumption-costs).

## Operating model, deployment and guardrails

Runbooks, support, escalation and exception review are not agreed.

1. **Onboard.** The consumer supplies triggers, dependencies and ownership. The
   platform team checks compatibility and permissions.
2. **Operate.** Monitor executions, backlogs, failures and spend with event
   source owners.
3. **Change.** Test runtime, trigger and binding versions before release. On any
   plan, roll back code if a release fails. Coordinate replay or data repair where
   rollback alone is not enough. A procedure is given below for Flex Consumption
   only.
4. **Offboard.** Stop event delivery, revoke access, and arrange data retention
   or disposal.

### Release and roll back on Flex Consumption

Choose a site update strategy
([source](https://learn.microsoft.com/azure/azure-functions/flex-consumption-site-updates)):

- **Recreate** (default): faster. It causes brief downtime and terminates running
  executions. Use it when interruption is acceptable or the change is breaking.
- **Rolling update**
  ([public preview](https://learn.microsoft.com/azure/azure-functions/flex-consumption-plan)):
  drains instances in batches. Executions have up to 60 minutes to finish,
  and HTTP responses remain limited to 230 seconds. An app running on one
  instance can still experience interruption. Changes must be backward
  compatible, including event schemas and stateful orchestration versions.
  Check the selected deployment type and regional availability before relying
  on rolling updates. The site update and plan pages differ on availability.
  Test interruption and replay rather than promise zero downtime.

There is no feature that rolls back a site update. To
[recover from a bad deployment](https://learn.microsoft.com/azure/azure-functions/functions-rollback-deployments),
re-run the last successful pipeline run.

1. Keep deployments in a pipeline, with dependency versions locked. Put app
   settings in source control and apply them in the deployment. The platform
   cannot restore app settings, so without this a re-run rolls back code only.
2. Re-run the last successful run. It rebuilds from that commit and uses current
   secrets.
3. Restore resource configuration separately if it changed outside the pipeline,
   such as networking or identity.
4. Check that the previous behaviour is back by firing a test trigger.
5. Coordinate replay or data repair where code rollback is not enough.

### Implementation and guardrails

[Profile](../../patterns/compute/functions-standard.md), [standard](../../standards/functions.md), [module](../../../infra/terraform/modules/compute/functions/README.md), [example](../../../infra/terraform/examples/functions/README.md) and [runbook](../../runbooks/functions-operations.md) exist.

The delivered profile creates a Linux Flex Consumption Python 3.12 app with a supplied user-assigned identity.
It configures managed-identity host and package storage access, TLS and disabled public access.
Its maximum-instance input accepts 40–1,000. The broader product range above is not the module input contract.
Network and storage owners supply app/storage private endpoints, DNS and subnet delegation. Identity owners supply grants.
Packages, triggers, replay correctness and cold-start storage access still need verification.

[Named mock assertions](../../../infra/terraform/modules/compute/functions/tests/requirements.tftest.hcl) inspect planned settings.
They do not prove Azure paths, effective permissions, recovery or operational acceptance.

The reference landing zone does not compose this profile. Agree protected state ownership before use.

| Guardrail and requirement | Checkov, OPA and tests, Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, FN-REQ-002 | Profile mocks inspect public access, TLS, hosting profile, identity/storage settings and tags. Live enforcement unverified | Check triggers, DNS, egress, access and assignment. Policy and network owners |
| GR-002, FN-REQ-002 | Profile mocks inspect public access, TLS, hosting profile, identity/storage settings and tags. Live enforcement unverified | Verify encryption, TLS and identity for all dependencies. Security and policy owners |
| GR-003, FN-REQ-004 | Profile mocks inspect public access, TLS, hosting profile, identity/storage settings and tags. Live enforcement unverified | Verify tags and cost allocation. Governance and policy owners |

The [control inventory](../../../infra/policy-as-code/README.md) lists partial
controls for several other services and none for Functions. The [virtual network GR-001 control](../../../infra/policy-as-code/VNet.md)
may apply to an integration subnet. It checks only for a network security group
and disabled default outbound access, and does not match every resource type. Its
fit with a delegated Functions subnet is unverified. No live assignment or test
result is inferred.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/functions.md), [profile](../../patterns/compute/functions-standard.md) and [runbook](../../runbooks/functions-operations.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | FUNC-STD-005, FUNC-STD-006 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | FUNC-STD-005 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | FUNC-STD-005 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | FUNC-STD-012, FUNC-STD-014 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | FUNC-STD-001, FUNC-STD-011 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | FUNC-STD-013, FUNC-STD-015 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | FUNC-STD-001, FUNC-STD-009 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | FUNC-STD-017 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | FUNC-STD-002, FUNC-STD-004, FUNC-STD-014 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Promotion gates and open items

These gates are recommended. All acceptance is missing.

| Gate | Who | Checks |
| --- | --- | --- |
| Design | Platform architect | Scope, traceability and sources |
| Architecture | Architecture, security, engineering and operations | Threats and responsibility split |
| Deployable | Engineering and operations | Implementation, controls, tests and runbooks |

Verifying a deployment in a particular environment is a separate step.

| Open item | Action |
| --- | --- |
| FN-OPEN-001 | Platform and consumers agree the contract, triggers and targets |
| FN-OPEN-002 | Evidence owner independently checks FN-SRC-003 to FN-SRC-016 and plan-specific behaviour |
| FN-OPEN-003 | Security and policy owners assess threats and controls |
| FN-OPEN-004 | Engineering and operations provide diagrams, implementation, recovery and test evidence |
| FN-OPEN-005 | Evidence owner confirms the status of Linux Consumption and of .NET 8 and 9, where Microsoft pages differ. Also the status of rolling updates: the Flex Consumption plan page says public preview, but the site update page does not and refers to regions where they are generally available |

All are open, and review dates are unverified. No checks, cloud deployment or
approval is recorded.

## Additional sources

- FN-SRC-004: [Hosting options](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale)
- FN-SRC-005: [.NET isolated worker guide](https://learn.microsoft.com/en-us/azure/azure-functions/dotnet-isolated-process-guide)
- FN-SRC-006: [Flex Consumption plan](https://learn.microsoft.com/azure/azure-functions/flex-consumption-plan)
- FN-SRC-007: [Supported languages](https://learn.microsoft.com/azure/azure-functions/supported-languages)
  (including the in-process end of support date)
- FN-SRC-008: [Runtime versions](https://learn.microsoft.com/azure/azure-functions/functions-versions)
- FN-SRC-009: [Networking options](https://learn.microsoft.com/azure/azure-functions/functions-networking-options)
- FN-SRC-010: [Securing Azure Functions](https://learn.microsoft.com/azure/azure-functions/security-concepts)
- FN-SRC-011: [Connections](https://learn.microsoft.com/azure/azure-functions/manage-connections)
  and [Flex deployment settings](https://learn.microsoft.com/azure/azure-functions/flex-consumption-how-to#configure-deployment-settings)
- FN-SRC-012: [Site update strategies](https://learn.microsoft.com/azure/azure-functions/flex-consumption-site-updates)
- FN-SRC-013: [Recover from a bad deployment](https://learn.microsoft.com/azure/azure-functions/functions-rollback-deployments)
- FN-SRC-014: [Reliability in Azure Functions](https://learn.microsoft.com/azure/reliability/reliability-functions)
- FN-SRC-015: [Consumption-based costs](https://learn.microsoft.com/azure/azure-functions/functions-consumption-costs)
- FN-SRC-016: [Sampling with OpenTelemetry](https://learn.microsoft.com/azure/azure-monitor/app/opentelemetry-sampling)
