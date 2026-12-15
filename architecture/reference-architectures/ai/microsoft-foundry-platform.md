---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Microsoft Foundry technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Offline example only. Azure tests NOT RUN |
| Version | 0.2 |
| Domain | AI. Depends on identity, networking, data, security and management |
| Owner | Platform service owner, unverified |
| Last reviewed | 2026-12-08. Repository context and source status are below |

This is a design for a shared Microsoft Foundry platform that several teams can
use for AI models and agents. Use it if you run, or plan to run, that platform.
It is not an application design or a retrieval-augmented generation (RAG)
solution. The [Foundry pattern](../../patterns/ai/foundry-standard.md) covers
an account and a project. Model deployment needs an explicit choice.
The example creates no agents or tools. Azure approval and testing remain open.

Product statements link to Microsoft Learn. Quoted extracts are in the
[claims file](../../../sources/claims/microsoft-foundry-platform.yaml).

## What Microsoft Foundry is

Microsoft Foundry brings agents, models and tools under
[one Azure management grouping](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry).
You need these terms to read the design.

| Term | Meaning |
| --- | --- |
| Foundry resource | The top-level scope. It is the [administrative, security and monitoring boundary](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) |
| Project | A scope inside a resource that organises work and controls access to Foundry APIs and tools |
| Model deployment | A model made available to call, with a deployment type and capacity |
| Deployment type | Sets [where prompts are processed and how you pay](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) |
| Standard | Pay per token |
| Provisioned | Reserved capacity, bought in provisioned throughput units (PTUs) |
| Batch | Discounted processing of requests that can wait |
| Quota | The limit on how much capacity you can use |
| Agent | A model with instructions and tools that can take action |
| Responses API | The current API for model responses and agents. It replaces the Assistants API |
| Hub | Earlier resource model. Existing hub-based projects remain accessible in the Foundry (classic) portal. Microsoft focuses new investments on Foundry projects ([overview](https://learn.microsoft.com/azure/foundry/what-is-foundry)) |

For serverless model deployments, processing may occur globally, within a
Microsoft-defined data zone or within an Azure geography. A geography can
contain several regions. These options do not govern managed compute.

## Start here

Do these steps in order. The adopting organisation names the person in each
role. Use a non-production subscription and synthetic data until step 7.

| Step | Do this | Role | It worked when |
| --- | --- | --- | --- |
| 1 | Read [Data loss, irreversible choices and retirement](#data-loss-irreversible-choices-and-retirement) | Platform owner | Delete, purge and network choices have a named approver |
| 2 | Decide who shares what: subscriptions, resources, projects and deployments (FND-DEC-004) | Platform and security owners | The layout is written down with its isolation limits |
| 3 | Decide the allowed deployment types and whether instant access is off (FND-DEC-005) | Data owner | An allow list of SKU names is recorded |
| 4 | Create a trial resource with private access and keys disabled (FND-DEC-002) | Platform, network and identity owners | A Microsoft Entra ID call succeeds from inside the network. A call with a key returns HTTP 401 (an old key can keep working for up to several hours). A call from outside fails |
| 5 | Assign the deployment-type policy and try to create a type that is not allowed | Governance owner | Azure refuses the deployment |
| 6 | Deploy one allowed model with a version well away from retirement. Turn on diagnostic logs | Platform owner | A Microsoft Entra ID call succeeds. The log shows token counts, and the caller where available. The caller can be empty (allow up to two hours) |
| 7 | Close the [open items](#open-items) and pass the [promotion gates](#promotion-gates-and-acceptance) | All owners | Evidence is recorded for each gate |

Run the [offline example checks](../../../infra/terraform/examples/microsoft-foundry/README.md)
before seeking approval for step 4. The [runbook](../../runbooks/microsoft-foundry.md)
covers isolation, model controls and recovery. The example leaves the model unset.
Confirm instant access separately. Step 6 needs approval for the model, region,
quota, safety policy and budget. Agree support and escalation before step 7.

## Business need and platform outcome

The recommended outcome is a governed interface for eligible teams to use
model, agent and project capabilities (FND-SRC-001). The adopting organisation
supplies the business case, approval, scope, sponsor and measurable outcomes.
None is recorded here.

## Applicability and boundaries

Use this design for teams that need a shared AI capability with agreed identity,
data and operating boundaries. Consider a separate or isolated service where
consumers cannot meet the shared contract. Do the same where they need
different residency, model safety or isolation. The owner must decide.

Accounts that only serve prebuilt or customisable APIs, with no model
deployments or projects, belong to the
[Azure AI services design](azure-ai-services-platform.md). A shared model front
door belongs to the [AI gateway design](azure-ai-gateway-platform.md).

Consumers keep their workload prompts, agents, data, evaluation and release
decisions. This design does not specify a RAG solution or promise model safety.

The design assumes the enterprise supplies a landing zone, identity, network,
telemetry, data and cost services. Their availability, compatibility and
ownership are unverified. Region, API versions, eligible models, quota,
privacy, content handling, residency and support obligations are unknown. These
gaps can change the architecture. The platform and data owners must resolve
them before selecting a variant.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised project administrators and application teams. Management, model and agent interfaces, subject to feature and API version verification. No published endpoints or versions are agreed | Platform and consumer owners TBD. No agreement |
| Variants and prerequisites | Model-only and agent-enabled use are options to assess, not supported offerings. Identity, connectivity, classification, quota and region suitability are prerequisites | Platform, security and consumer owners TBD |
| Expectations | Availability, latency, throughput, support hours, retention, recovery objectives and capacity allocation TBD. No service commitment | Service owner and agreement unverified |
| Boundaries | The platform governs access, lifecycle and telemetry (recommended). Consumers own their application, content and safety evaluation. Enterprise teams provide dependencies. Exact hand-offs and escalation TBD | All acceptance unverified |

## Requirements and traceability

The requirements below describe the scope of this design. They are not approved
enterprise obligations. Guardrails are repository requirements, subject to scope
and capability. Targets and acceptance evidence are missing unless stated.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| FND-SRC-001 | Public-safe scope request for this design, 2026-12-08 | Scope supplied. Approval record and requirements version unverified |
| FND-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository source of truth. Applicability assessed below |
| FND-SRC-003 | [Microsoft Foundry overview](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry) | Checked 2026-12-15: unified management and transition guidance. Existing hub-based projects remain accessible in the Foundry (classic) portal, while new investment focuses on Foundry projects |
| FND-SRC-004 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), dated 2026-12-07. [AI pattern index](../../patterns/ai/README.md) | The architecture decision record (ADR) is Recommended, not accepted. See the [Foundry pattern](../../patterns/ai/foundry-standard.md) for the offline scope |
| FND-SRC-005 | [Model deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) | Checked 2026-12-08: processing location by deployment type, and restriction with Azure Policy |
| FND-SRC-006 | [Model retirements](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) | Checked 2026-12-08: retired model errors and upgrades at retirement |
| FND-SRC-007 | [Provisioned throughput](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput) and [recover or purge deleted resources](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources) | Checked 2026-12-08: provisioned billing while deployed and after resource deletion |

| Requirement and source | Acceptance | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- |
| FND-REQ-001: Define model, agent and project consumer interfaces (FND-SRC-001, FND-SRC-003) | Interface and eligibility agreement TBD | Contract, FND-DEC-001, FND-DEC-004. [Account and project](../../patterns/ai/foundry-standard.md). Agents remain separate | Consumer compatibility review. No evidence |
| FND-REQ-002: Control network flows (FND-SRC-001, FND-SRC-002) | GR-001 applies. Flow and exception approval TBD | FND-DEC-002. [Private Link](../../patterns/networking/privatelink-standard.md) needs Foundry endpoints and DNS | Network owner: DNS, reachability and denial tests not run |
| FND-REQ-003: Protect data, transport and access (FND-SRC-002) | GR-002. Classification, TLS and key criteria TBD | FND-DEC-002, FND-DEC-005, FND-DEC-006, security model. [Isolation checks](../../runbooks/microsoft-foundry.md#check-isolation) | Security owner: access, encryption and transport verification missing |
| FND-REQ-004: Allocate cost metadata (FND-SRC-002) | GR-003 keys. Values TBD | FND-DEC-003, FND-DEC-007. [Account and project tags](../../../infra/terraform/modules/ai/microsoft-foundry/README.md) | FinOps owner: effective tags and cost reconciliation missing |
| FND-REQ-005: Plan availability and recovery (FND-SRC-001) | Service level objective, recovery time objective (RTO), recovery point objective (RPO) and retention TBD | FND-DEC-003. [Rollback procedure](../../runbooks/microsoft-foundry.md#rollback). Full recovery design open | Operations owner: dependency failure and recovery exercise missing |
| FND-REQ-006: Govern capacity, performance and operations (FND-SRC-001) | Quota, budget and performance criteria TBD | FND-DEC-003, FND-DEC-007, operating model | Service owner: capacity, incident and load evidence missing |

This document is the source of its FND-REQ and FND-DEC identifiers. The cited
repository files are authoritative for their own IDs. The
[requirement trace](../../../docs/architecture/connectivity-desktop-ai/requirements.md#microsoft-foundry)
links the [Foundry standard](../../standards/microsoft-foundry.md) to configuration
tests and operating procedures. Record the tested revision with the trial evidence.
Azure access, model behaviour, safety and recovery tests remain open.

## Data loss, irreversible choices and retirement

Read this before the design detail.

- **Purge is permanent.** A purged resource
  [cannot be recovered, and its data and keys are lost](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources).
- **Recovery lasts 48 hours.** A deleted resource can be recovered only within
  48 hours. Its name cannot be reused in that time unless you purge it.
- **Recovery has dependencies.** The resource group must exist. A deleted key
  vault (for customer-managed keys) or customer-managed storage account must be
  restored first. Keep keys, vault and storage until the window closes or an
  authorised purge completes.
- **Provisioned deployments keep billing.** They bill from creation to
  deletion, even when idle. On a deleted resource they bill until it is purged.
  Delete deployments before deleting the resource.
- **Deleted agent conversations are gone.** Deleted conversation data
  [cannot be recovered](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions).
  By default it is deleted after 60 days.
- **Outbound networking is fixed at creation.** You cannot add or change agent
  virtual network injection later.
  [You must redeploy Foundry](https://learn.microsoft.com/azure/foundry/how-to/configure-private-link).
- **A destroy or replace plan might purge.** The [example provider](../../../infra/terraform/examples/microsoft-foundry/providers.tf)
  disables immediate purge on destroy. Check every other root separately.
  Have a second person review the plan and verify retention in the approved trial (FND-OPEN-006).
- **The Assistants API is retired.** Microsoft documents it as
  [retired](https://learn.microsoft.com/en-us/previous-versions/azure/foundry-classic/openai/how-to/assistant),
  without a date on that page. Move existing workloads to Foundry Agent Service
  with the
  [migration guide](https://learn.microsoft.com/azure/foundry/agents/how-to/migrate).
  The migration tool does not move past threads, runs or messages. Do not count
  on reading old history through the old API.
- **Models retire.** Requests to a retired model fail with `410 Gone`. gpt-4o
  `2024-05-13` retires on 14 January 2027. Do not start a new deployment on it.

## Platform architecture

### Topology and flows

Logical view, guidance, 2026-12-12, owner unassigned. This view separates the project, model and optional agent runtime from external identity, tool and state dependencies. The direct and gateway paths are alternatives, not simultaneous access grants.
Editable source: [microsoft-foundry-platform-logical.mmd](../../diagrams/microsoft-foundry-platform-logical.mmd).
Solid arrows are required in this view. Dashed paths are conditional.

```mermaid
flowchart LR
  accTitle: Microsoft Foundry interaction flows
  accDescr: Consumers and operators use the Foundry project. Model invocation, optional agent tools and state, and monitoring are separate flows.
  client["External: authorised consumer"]
  operator["External: project operator"]
  entra["External: Microsoft Entra ID"]
  gateway["Optional: approved AI gateway"]
  subgraph foundry["Foundry resource trust boundary"]
    project["Project and access scope"]
    model["Approved model deployment"]
    agent["Optional: agent runtime"]
  end
  state["Optional: service or customer-owned state"]
  tools["Optional: separately authorised tools"]
  logs["External: approved monitoring"]
  client -->|"Get token"| entra
  client -.->|"Direct model or agent request if approved"| project
  client -.->|"Gateway route if selected"| gateway
  gateway -.->|"Scoped model request"| project
  project -.->|"Model response to gateway"| gateway
  gateway -.->|"Model response to consumer"| client
  operator -->|"Manage authorised project"| project
  project -->|"Invoke approved deployment"| model
  model -->|"Model response"| project
  project -->|"Direct model response"| client
  project -.->|"Invoke agent if selected"| agent
  agent -.->|"Agent model request"| model
  model -.->|"Model response to agent"| agent
  agent -.->|"Agent response"| client
  agent -.->|"Write state"| state
  state -.->|"Read state"| agent
  agent -.->|"Approved tool request"| tools
  tools -.->|"Tool result"| agent
  project -->|"Approved metadata"| logs
```

A project operator manages the resource, while consumers use the chosen model or agent interface. Model access, agent tool access and data persistence require separate permission and network decisions.

Recommended flows:

1. A consumer authenticates and calls the selected model or agent interface.
2. A project operator manages permitted resources.
3. An agent may reach external tools or data, only under a separately assessed
   integration.
4. The platform sends approved operational signals to external monitoring.

Identity, management and data planes, tool destinations and consumer networks
are separate trust boundaries. Exact interfaces, identity support, telemetry
content and direction, network paths and regional placement are unverified.
Baseline and target deployments are unknown. This is a logical recommendation
only.

### Deployment paths

This view shows a supported private ingress candidate, then separates inference, agent tool access and persisted state. Select the eligible network configuration for the chosen model and agent features.

![Foundry private inference path, optional agent-tool access and optional persisted agent state.](../../diagrams/microsoft-foundry-platform-deployment.drawio.svg)

A model deployment and its project are in the Foundry resource, not in the caller subnet. The tool's downstream requests need their own controls. State storage and retention depend on the feature. Do not enable both direct access and gateway-only access by default.

[Editable Draw.io source](../../diagrams/microsoft-foundry-platform-deployment.drawio). This is guidance,
not evidence of deployment. Actual visual inspection and configuration
validation remain open.

### Components, standards and interfaces

| Building block | Role and requirements | Interface and dependency | Owner and evidence |
| --- | --- | --- | --- |
| Foundry resource, projects, models and agents | Shared capability. FND-REQ-001, FND-REQ-005, FND-REQ-006 | Management and consumer APIs. Versions, model and agent availability TBD | Platform owner TBD. FND-SRC-003 |
| Identity and access | Authorise users, workloads and administrators. FND-REQ-002, FND-REQ-003 | Microsoft Entra ID and managed identity (FND-DEC-002) | Identity owner TBD |
| Connectivity | Restrict paths. FND-REQ-002, FND-REQ-003 | Private endpoint, DNS, approved ingress and egress | Network owner TBD. GR-001. ADR-0001 is Recommended |
| Agent state stores | Files, search indexes and conversations. FND-REQ-003, FND-REQ-005 | Microsoft-managed or your own resources (see below) | Platform and data owners TBD |
| Data and tools | Consumer-owned content and optional external integrations. FND-REQ-001, FND-REQ-002, FND-REQ-003 | Contracts, permissions, residency and handling TBD | Consumer and data owners TBD |
| Monitoring and governance | Operations and cost. FND-REQ-004, FND-REQ-005, FND-REQ-006 | External logs, alerts, policy and cost reporting. Contents and retention TBD | Operations and governance owners TBD |

### Resource, project and deployment layout

Decide this before creating anything (FND-DEC-004). Projects do not give the
same isolation as separate resources. Microsoft's
[multitenant guide](https://learn.microsoft.com/azure/architecture/guide/multitenant/service/foundry-models)
compares these layouts. Its "tenant" is a consumer here.

| Layout | Pick it when | What it costs you |
| --- | --- | --- |
| One resource, a project and deployment per consumer | Consumers can share a network and administrative boundary | Capacity is shared. No network-level isolation between consumers |
| One resource, one shared deployment | Consumers can share one model, version and filter setting | Weakest isolation. You build throttling and metering yourself |
| A resource per consumer, one subscription | A consumer needs its own network or role boundary | More resources to run. Consumers can still compete for subscription quota |
| A resource per consumer, own subscription | A consumer needs its own quota and the strongest isolation | Most operating work |

Quota is a
[subscription-level limit, not a tenant-level one](https://learn.microsoft.com/azure/foundry/foundry-models/quotas-limits).
For models on subscription-level quota management, Global Standard deployments
of one model and version share one pool. Microsoft lists limits of 100 Foundry
resources per region per subscription, 250 projects per resource and 32 model
deployments per resource. Check the current page before sizing.

Role assignments made on the resource, resource group or subscription apply to
every project below. Giving a caller access to one agent does not isolate
project files. Use
[separate projects as trust boundaries](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry)
where callers must not share files.

### Model deployment, retirement and agent model

#### Where prompts are processed

Choosing a region does not by itself control where prompts are processed. Data
at rest stays in the designated geography for these deployment types. Standard
and Regional Provisioned can process requests between regions within that
geography. Do not promise processing in one region (FND-SRC-005).

| SKU names | Prompts may be processed in |
| --- | --- |
| `GlobalStandard`, `GlobalProvisionedManaged`, `GlobalBatch` | Any Azure region |
| `DeveloperTier` | Any Azure region, with no data-residency guarantee |
| `DataZoneStandard`, `DataZoneProvisionedManaged`, `DataZoneBatch` | Within the Microsoft-defined US, EU or APAC data zone where supported |
| `Standard`, `ProvisionedManaged` | The Azure geography you choose |

Microsoft suggests starting with Global Standard for most workloads. This design
does not adopt that default. The data owner must choose the permitted types
before a model is deployed. Enforce an allow list of SKU names with Azure
Policy. A deny list that only matches "Global" misses `DeveloperTier`. Microsoft
shows [how to block a type with Azure Policy](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types).
These types do not apply to open-source and custom models on managed compute, so
assess those separately. No policy assignment exists in this repository.

#### Calls without a deployment

A policy that only denies deployment SKUs cannot govern a call without a
deployment. Microsoft documents model and provider policy controls for
[instant access](https://learn.microsoft.com/en-us/azure/foundry/concepts/instant-models),
which is in preview. It calls a supported model by name with no deployment. It
is currently limited to projects in West US 3, draws on a global quota pool and
cannot take per-model guardrails. An account-wide default responsible AI policy
can apply uniformly. Do not infer support for any specific policy definition
without testing its scope and effect.

Recommendation: turn it off unless the data owner approves it. Either:

- Use Azure Policy at subscription level, or
- Set an empty `instant.modelAllowList` on each account (API version
  `2026-01-15-preview`).

The same page says Auto (model router without a deployment) works in every model
router region. Whether these two settings also stop Auto is unverified
(FND-OPEN-007).

Before offering a model-only or agent variant, test denied deployed model
names, instant model names and Auto, including direct calls from consumer
identities. Treat unknown enforcement as a blocked variant, not a passed
control. Record the provider, API, account, project, deployment type and policy
scope for each test. Apply the same checks to approved gateway access.

#### Retirement and upgrades

When a model version retires, Microsoft upgrades Global Standard, Data Zone
Standard and Standard deployments (FND-SRC-006). There are exceptions:

- Provisioned deployments are not upgraded. Migrate them yourself.
- A deployment set to `NoAutoUpgrade` stops working at retirement.
- Batch deployments need side-by-side migration: deploy the new model, resubmit
  jobs, then retire the old one.
- Preview models are either force-upgraded or removed.

Choose `versionUpgradeOption` for each deployment:

| Value | Effect | Pick it when |
| --- | --- | --- |
| `OnceNewDefaultVersionAvailable` | Upgrades when a new default version is set | Consumers accept version changes at any time |
| `OnceCurrentVersionExpired` | Upgrades only at retirement | Consumers need one version until it retires, and can test before then |
| `NoAutoUpgrade` | Never upgrades. Stops at retirement | An unplanned change is worse than an outage, and someone owns the migration date |

Record each model's retirement date in the service contract. Look up dates in
the Microsoft model retirement schedule or the Models API `deprecation` fields,
both described in FND-SRC-006. Also set an Azure Service Health alert on
`Azure OpenAI Service`.

Known dates in Azure public cloud, subject to change:

- 14 January 2027: gpt-4o `2024-05-13`.
- 14 April 2027: gpt-4o `2024-08-06` and `2024-11-20`, gpt-4o-mini
  `2024-07-18` and gpt-4.1-mini `2025-04-14`.

#### Agents

Base new work on Foundry projects and Responses API agents. Microsoft focuses
new investment on Foundry projects in the new portal. Its transition table maps
the previous hub-based resource model to the current Foundry resource. Existing
hub-based projects remain accessible in the Foundry (classic) portal
(FND-SRC-003).

Agent Service keeps state. Choose where
([storage options](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)):

| State | Basic setup (default) | Standard setup |
| --- | --- | --- |
| Files and attachments | Microsoft-managed storage | Your Azure Blob Storage |
| Vector stores and indexes | Microsoft-managed vector search | Your Foundry IQ (Azure AI Search) |
| Conversations and agent definitions | Microsoft-managed storage | Your Azure Cosmos DB |
| Conversation retention | Deleted after 60 days | 60 days by default. You can change it |
| [Customer-managed keys](https://learn.microsoft.com/azure/foundry/agents/faq) | Not supported | Supported |

Pick standard setup when you need to own the data, change retention or use your
own keys. You then pay for, secure and recover those resources. The [standard setup page](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup) has conflicting capacity descriptions.
It states at least 3000 RU/s, then five baseline containers requiring 1000 RU/s each, and elsewhere describes three Cosmos DB containers.
RU/s means request units per second. Classic, current and hosted state layouts differ.
Before sizing or budgeting, verify the selected template, schema, generated containers and multi-project capacity with current authoritative guidance.
Do not substitute a 5000 RU/s floor or multiply a published floor without that verification. Backup, recovery, file retention and offboarding of
agent state are not designed. Do not offer the agent variant until they are
(FND-OPEN-008).

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | The enterprise owner supplies placement and governance scopes. The platform owner confirms boundaries | Placement and ownership TBD |
| Identity | The identity owner supplies lifecycle and access. Consumers request only the access they need | Feature support without keys unverified |
| Networking | The network owner supplies DNS, routing and controls. Consumers test their paths | Private access support unverified for each feature in use |
| Governance | The governance owner supplies policy, exceptions and the tag catalogue. The platform documents scope | Assignment and exception authority unverified |
| Monitoring | The monitoring owner supplies collection and routing. The platform triages service incidents. Consumers triage content and application incidents | Signals, retention and escalation agreement TBD |

## Technical design and decisions

These are recommendations for this design, not accepted ADRs. Check version,
region and feature support for each. Shared dependencies can create common
failure and cost domains.

| Decision | Requirements | Recommendation and trade-off | Status and owner |
| --- | --- | --- | --- |
| FND-DEC-001 | FND-REQ-001, FND-REQ-003 | Provide a governed shared project and model interface. Assess agents as an option. Separate services improve isolation but add management and cost | Recommended. Platform owner TBD |
| FND-DEC-002 | FND-REQ-002, FND-REQ-003 | Default to private endpoints, public network access disabled, Microsoft Entra ID only and least privilege (details below). More isolation adds DNS and integration work. ADR-0001 is Recommended and not evidence of support or approval | Recommended. Network, identity and security owners TBD |
| FND-DEC-003 | FND-REQ-004, FND-REQ-005, FND-REQ-006 | Agree capacity, cost, monitoring and recovery ownership before onboarding. Shared capacity is simpler to run but causes contention | Recommended. Service and FinOps owners TBD |
| FND-DEC-004 | FND-REQ-001, FND-REQ-003 | Choose a [layout](#resource-project-and-deployment-layout). Start from a project and deployment per consumer, unless one needs its own boundary | Open. Platform and security owners TBD |
| FND-DEC-005 | FND-REQ-003 | Allow only approved deployment types. Turn instant access off unless approved | Recommended. Data owner TBD |
| FND-DEC-006 | FND-REQ-003 | The platform owns content safety settings. Consumers cannot relax them without approval | Recommended. Security and platform owners TBD |
| FND-DEC-007 | FND-REQ-004, FND-REQ-006 | Choose how to split capacity, throttle and meter each consumer | Open. Service and FinOps owners TBD |

### Identity, keys and network (FND-DEC-002)

**Identity.** Use Microsoft Entra ID, with managed identities for Azure
workloads. Microsoft recommends it because
[a key grants full access without role restrictions](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).
Token authentication
[needs a custom subdomain](https://learn.microsoft.com/azure/foundry/concepts/authentication-authorization-foundry)
on the resource.

**Keys.** Set `disableLocalAuth` to `true`, after checking that every feature in
use works without keys (FND-OPEN-002). The change
[can take several hours](https://learn.microsoft.com/azure/ai-services/disable-local-auth).
Test with an old key and expect HTTP 401.

**Roles.** Separate roles alone do not stop key use. The
[Foundry User role can list account keys](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/ai-machine-learning).
Disable keys, and give callers that only use agents the Foundry Agent Consumer
role. For callers that only use models, choose a role that cannot list keys
(FND-OPEN-009). Foundry User, Owner, Account Owner and Project Manager were
formerly named Azure AI roles.

**Inbound network.** Use a
[private endpoint and disable public access](https://learn.microsoft.com/azure/foundry/how-to/configure-private-link),
as GR-001 requires by default. An exception needs a reason, compensating
controls, an approver and an expiry date. Configure
[private DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)
for each endpoint suffix you use:
`privatelink.cognitiveservices.azure.com`, `privatelink.openai.azure.com` and
`privatelink.services.ai.azure.com`.

**Outbound network (agents).** Decide before creating the resource. Virtual
network injection needs a subnet of /27 or larger, delegated to
`Microsoft.App/environments`. Private endpoints to Foundry IQ, Storage and
Cosmos DB are not created for you. Bing Grounding, Websearch and SharePoint
Grounding use public endpoints, and you can block them with Azure Policy. Some
features, including outbound injection for workflow agents, are not supported.
Check the [limitations](https://learn.microsoft.com/azure/foundry/how-to/configure-private-link).
Limit other outbound traffic to approved destinations. Foundry Network control
covers hosted agents and prompt agents on the Microsoft Copilot harness, not
all agents or model deployments. It does not govern downstream requests made
by tools. Use network and identity controls at those destinations and test
changes in a new agent session. See the
[guardrail configuration guidance](https://learn.microsoft.com/azure/foundry/guardrails/how-to-create-guardrails).

**Logs and alerts.** Turn on
[diagnostic logs](https://learn.microsoft.com/azure/foundry/how-to/diagnostic-logging)
and keep the Azure Activity log. Choose approved categories and inspect their
actual fields before enabling content-bearing diagnostics. Retain only the
approved metadata and restrict access. Alert on changes to keys, network rules and role assignments, and
on resource, deployment and purge operations.

### Content safety (FND-DEC-006)

Foundry Models apply
[default safety policies](https://learn.microsoft.com/azure/foundry/guardrails/default-safety-policies)
to all models except transcription models. Document attack detection is off by
default. Approval requirements vary by control. Decide who may create, assign
and change guardrails. [Guardrail precedence depends on agent type](https://learn.microsoft.com/azure/foundry/guardrails/how-to-create-guardrails).
For prompt agents without the Microsoft Copilot harness, the agent guardrail overrides the model guardrail.
For hosted agents, the agent guardrail applies at the agent boundary. The model deployment guardrail still applies to its model calls.
Verify composition for the selected agent and harness. Control agent changes too. A caller can also name a custom guardrail for one
request with the `x-policy-id` header. It overrides the deployment's guardrail
for that call. This is not available for image input, where the default
guardrail is used. How to stop or restrict this override is not designed
(FND-OPEN-010), so FND-DEC-006 is not yet achievable. The platform setting does
not replace consumer evaluation.

### Data handling and retention (FND-DEC-005)

The [privacy guidance for models sold by Azure](https://learn.microsoft.com/azure/foundry/responsible-ai/openai/data-privacy)
is scoped to those models. Do not extrapolate it to every provider, external
tool or preview. Distinguish inference without saved history from persisted
Responses history, uploaded files, vector stores, agent state, fine-tuning
assets and stored completions. Direct Responses service-managed state does
not currently offer customer-owned storage. Assess the feature-specific key
and deletion support separately from agent storage.

Abuse monitoring can retain flagged content for authorised review. Microsoft
announced a future change to modified abuse monitoring for models released on
or after 1 November 2026, with the effective date yet to be announced. An
existing approval is not proof that a new model is exempt. Check the selected
model, terms and approval before using sensitive content.

Default to operational metadata, not captured prompts and outputs. The data
owner must approve the data inventory, processing location, retention,
permissions, deletion and logging for every path, including tool calls and
retrieved content. Test with synthetic markers that unapproved content does
not appear in application, gateway or resource logs. A model deployment type
alone does not prove end-to-end residency.

### Capacity and metering (FND-DEC-007)

Tags (GR-003) alone cannot split token spend on a shared deployment.

| Option | Pick it when | Limit |
| --- | --- | --- |
| A deployment per consumer | Few consumers, each needs its own capacity or version | Per-resource deployment limit and subscription quota apply |
| A gateway such as Azure API Management with [token limits and token metrics](https://learn.microsoft.com/azure/architecture/guide/multitenant/service/foundry-models) | Consumers share deployments and need throttling or showback | Counters are per gateway, region or workspace. Metric dimensions over the limit are silently discarded |
| Neither, with request logs only | Consumers trust each other and approximate usage is enough | No throttling. Caller identity can be empty in some records |

### Alternatives and variants

| Option | Requirements and decisions | Fit and impact |
| --- | --- | --- |
| Model-only | FND-REQ-001, FND-REQ-003. FND-DEC-001 | Narrow interface with fewer integration boundaries. No agent orchestration. Support unverified |
| Agent-enabled | FND-REQ-001, FND-REQ-002, FND-REQ-003. FND-DEC-001, FND-DEC-002 | Only where needed and assessed. Adds state stores, tool access, content and egress risks. Feature and regional support unverified |
| Separate platform instance or alternative | FND-REQ-002 to FND-REQ-006. FND-DEC-001 to FND-DEC-004 | May suit stronger isolation or different obligations. Adds cost and operating work. No selection made |

## Security and threat model

The formal threat model and risk acceptance are missing. The security owner
leads that assessment with platform, data and consumer owners. The controls
below are recommendations, not verified mitigation.

| Risk | Requirements and controls | Mitigation and owner | Verification and residual risk |
| --- | --- | --- | --- |
| FND-T01: unauthorised access to projects and model interfaces | FND-REQ-002, FND-REQ-003. GR-001, GR-002 | Keys disabled, managed identity, least-privilege roles, private endpoint (FND-DEC-002). Identity and network owners | Allowed and denied access tests missing. Privilege and configuration risk unaccepted |
| FND-T02: sensitive prompts, outputs or logs cross privacy or residency boundaries | FND-REQ-003. GR-002 | Classify data. Assess retention, region, deployment type, instant access and logging before use. Data owner | Data-flow and provider terms review missing. Residency and privacy unaccepted |
| FND-T03: unsafe model output, prompt injection or agent tool misuse | FND-REQ-001 to FND-REQ-003. No specific guardrail found | Platform controls content safety settings (FND-DEC-006). Consumers evaluate outputs and tool permissions. Security reviews egress and human oversight | Adversarial evaluation missing. Model safety and external or public content remain risks |
| FND-T04: shared capacity exhaustion or dependency failure | FND-REQ-005, FND-REQ-006. No specific guardrail found | Split capacity (FND-DEC-007). Plan incidents and recovery with owners | Quota, load and recovery evidence missing. Availability risk unaccepted |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| FND-REQ-001 to FND-REQ-006 | [Account and project](../../patterns/ai/foundry-standard.md) in the [AI pattern index](../../patterns/ai/README.md) | The optional Standard model deployment belongs to the account. Platform and engineering owners verify quota, safety and access. Agent state and tools remain outside this pattern. |
| FND-REQ-002, FND-REQ-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md): Recommended | Network design input, not a service pattern. Private access and DNS support need testing |

## Well-Architected Framework and evidence

This is a platform-level assessment, not certification. FND-SRC-003 supports the
high-level service scope, not the recommendations below.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | FND-REQ-005, FND-REQ-006. FND-DEC-003 | Shared dependencies and quota contention. Recovery and targets unverified |
| Security | FND-REQ-002, FND-REQ-003. FND-DEC-002, FND-DEC-005, FND-DEC-006 | Private paths and identity add complexity. Privacy, content safety and isolation evidence missing |
| Cost Optimization | FND-REQ-004, FND-REQ-006. FND-DEC-003, FND-DEC-007 | Shared capacity may improve utilisation. Cost allocation and budget unknown |
| Operational Excellence | FND-REQ-005, FND-REQ-006. FND-DEC-003 | Central operations simplify support but need agreed incident and change ownership |
| Performance Efficiency | FND-REQ-001, FND-REQ-006. FND-DEC-001, FND-DEC-003 | Model and feature selection affect latency and capacity. Representative tests and quotas missing |

See the [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars).
No product behaviour is asserted from that link. Further product claims need
primary-source verification. Before recommending this design,
ask for an evidence-verifier review of region and version, networking, identity,
safety, quotas, privacy and residency. No independent review is claimed.

### Cost drivers

Prices are not recorded and are unverified. See
[billing concepts](https://learn.microsoft.com/azure/foundry/concepts/billing-concepts).

Charges that follow use:

- Tokens on standard and batch deployments, at rates that depend on the
  deployment type.
- Some agent tools, such as Code Interpreter and file search.
- Hosted agent session compute.
- Azure Monitor logs and alerts.

Charges that are fixed or committed:

- Provisioned deployments bill hourly for each PTU until deleted, even when
  idle.
- A reservation commits you for one month or one year at a lower rate. It
  [does not guarantee capacity](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput),
  so deploy first.

Also count dependent resources such as search, storage, Cosmos DB, Application
Insights and networking. They do not all appear when cost analysis is scoped to
the Foundry resource.

## Operating model and consumer lifecycle

| Activity | Platform responsibility (recommended) | Consumer or dependency responsibility and gap |
| --- | --- | --- |
| Onboarding | Check prerequisites, access, capacity and contract | Classify inputs, request roles, test the supported interface. Use the [runbook](../../runbooks/microsoft-foundry.md). Agreement remains open |
| Operations | Monitor availability, quota, cost, abuse and dependencies. Route incidents and recovery | The consumer owns application safety and incidents. The monitoring owner supplies signals. Agree targets and rehearse the [inference checks](../../runbooks/microsoft-foundry.md#control-inference) |
| Change and transition | Assess model, API and dependency changes and retirement dates. Communicate and plan staged rollout | The consumer tests compatibility. Migration, rollback triggers and approvals TBD. If rollback is not possible, agree the recovery path first |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review or expiry date and notice | The risk owner accepts explicitly. Schedule and approval evidence missing |
| Offboarding a consumer | Follow the first procedure below | The consumer and data owner decide retention, export and disposal. Evidence missing |
| Retiring the platform | Follow the second procedure below | All consumers have left |

### Offboard one consumer

Do not delete or purge a shared resource to offboard one consumer.

1. Get the data owner's retention, export and disposal decision. Confirm any
   export opens.
2. Remove that consumer's role assignments and gateway access. Check that its
   calls are refused.
3. Delete only its agents, data and dedicated deployments, then its project.
   Check that other consumers' calls still succeed.
4. Review reservations. A reservation continues when a deployment is deleted.

### Retire the platform

1. Confirm no consumer remains and the data owner has authorised deletion.
2. Delete all model deployments. This stops provisioned billing (FND-SRC-007).
3. Delete the resource. Recovery is possible for 48 hours.
4. Keep any customer-managed key, vault, key access and storage until that
   window closes or an authorised purge completes.
5. Purge only if separately authorised. It is irreversible.
6. Review reservations separately (FND-SRC-007).

Restrict delete and purge rights to named operators and alert on both. The
[Azure AI services design](azure-ai-services-platform.md) describes the same
recovery limits for its accounts.

## Deployment and guardrails

| Requirements | Pattern or component | Entry point, inputs and evidence |
| --- | --- | --- |
| FND-REQ-001 to FND-REQ-006 | [Foundry module](../../../infra/terraform/modules/ai/microsoft-foundry/README.md) | The [example](../../../infra/terraform/examples/microsoft-foundry/README.md) takes the account and project names, region, group, tags and optional model settings. Review the [mock plans](../../../infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl). The owners supply network access, role grants and approved model policy. |

Use a separate state key for the account. Cross-domain composition belongs in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md).
The registry endpoint example cannot supply Foundry endpoints.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| FND-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | [Public access check](../../../infra/policy-as-code/checkov/microsoft-foundry/checks/GR_001_foundry_network.py) | [Rule](../../../infra/policy-as-code/opa/microsoft-foundry/GR_001.rego) and [tests](../../../infra/policy-as-code/opa/microsoft-foundry/GR_001_test.rego) | [Definition](../../../infra/policy-as-code/azure-policy/microsoft-foundry/GR-001-microsoft-foundry-public-access.json). Assignment unverified | Partial. Public access setting on the `AIServices` account only. Network owners verify endpoint approval, DNS and allowed and denied client paths. |
| FND-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | No Foundry check found | No Foundry policy or test found | Definition and assignment unverified | Encryption, TLS, identity and keys need service evidence. Security and policy owners |
| FND-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | No Foundry check found | No Foundry policy or test found | Definition and assignment unverified | Taggability, values and allocation need verification. FinOps and policy owners |

The [offline checks](../../../docs/architecture/connectivity-desktop-ai/validation.md)
cover planned public access and policy structure. Policy owners must verify
the Azure Policy alias, assignment and enforcement in the approved environment.
Terraform checks the supplied tag values. Cost allocation still needs evidence.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) and the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| FND-REQ-003, FND-T01 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), FND-STD-004 | [GR-004 definition](../../../infra/policy-as-code/azure-policy/microsoft-foundry/GR-004-microsoft-foundry-local-auth.json), matching Checkov and OPA check disableLocalAuth for AIServices accounts only. Audit effect, aliases and assignment remain unverified. Prove key rejection after propagation and effective grants separately. |
| FND-REQ-002/003, FND-T01/02/03 | [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md), [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) and [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md), FND-STD-002–005/008/009 | Verify narrow caller roles, protected state, content-bearing logs, tool destinations and approved processing. FormRecognizer and other kinds are outside this GR-004 match. |
| FND-REQ-005/006, FND-T04 | [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md), FND-STD-007/010/011 | Verify supported models, state recovery, exact approved changes and drift. Agent state and request-override adoption blocks remain open. |

## Promotion gates and acceptance

These gates need agreement with the repository owner. All are open.

| Gate | Required evidence | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and open items reviewed | Platform architect and owner. Unverified |
| Architecture approval | Threat model, choices, exceptions and responsibilities accepted separately | Architecture, security, engineering and operations. No acceptance |
| Deployable | Pattern, entry point, controls, tests, service version and operating arrangements verified | Engineering, security and operations. No acceptance |
| Environment authorisation | Actual configuration, assignments, region, operational handover and deployment authority checked | Environment and service owners. No evidence |

Approval, deployability and deployment are three different things.

## Validation checklist

- [ ] Confirm requirements, acceptance criteria, traceability and source revision.
- [ ] Agree the contract, enterprise responsibilities and service expectations.
- [ ] Review the threat model, guardrails, residual risks and all five WAF pillars.
- [ ] Verify product features, versions, region, patterns, deployment and control tests.
- [ ] Accept lifecycle, recovery, promotion and environment evidence.

## Open items

| ID | Related | Gap and action | Owner | Evidence and status |
| --- | --- | --- | --- | --- |
| FND-OPEN-001 | All requirements. FND-DEC-001 to FND-DEC-003 | Confirm scope, approval record, owners, contract and targets | Programme and platform owners | Agreement and dated review TBD. Open |
| FND-OPEN-002 | FND-REQ-001 to FND-REQ-003. FND-DEC-001, FND-DEC-002 | Verify features, network, identity, keyless support, region and version, privacy, residency and quotas with primary sources | Platform owner and evidence verifier | [Source review](../../../docs/architecture/connectivity-desktop-ai/evidence-review.md) covers the offline variant. Confirm selected features. Open |
| FND-OPEN-003 | FND-REQ-002 to FND-REQ-004. FND-T01 to FND-T03 | Threat model, safety, guardrail implementation, tests and risk acceptance | Security, engineering and policy owners | Assessment and test evidence TBD. Open |
| FND-OPEN-004 | FND-REQ-005, FND-REQ-006. FND-DEC-003, FND-DEC-007 | Confirm capacity, operations, recovery, cost and deployment and state ownership | Service and engineering owners | [Runbook](../../runbooks/microsoft-foundry.md) available. Owner agreement and exercises outstanding. Open |
| FND-OPEN-005 | All | Inspect the existing logical and deployment diagrams. Review sources, links and traceability revision | Architecture owner | Editable and rendered views exist above. Semantic and rendered visual inspection remain pending. Open |
| FND-OPEN-006 | FND-REQ-005 | Verify retention after an authorised deletion and check purge settings in every root | Engineering owner | Open |
| FND-OPEN-007 | FND-DEC-005 | Check the instant access policy definition, and whether it or the account setting stops Auto | Data and governance owners | Open |
| FND-OPEN-008 | FND-REQ-003, FND-REQ-005 | Design agent state backup, recovery, retention, offboarding and cost. Check which setup private networking requires | Platform, data and network owners | Blocks the agent variant. Open |
| FND-OPEN-009 | FND-DEC-002 | Choose and test a model caller role that cannot list keys | Identity owner | Open |
| FND-OPEN-010 | FND-DEC-006 | Decide and test how to stop or restrict a caller's `x-policy-id` guardrail override | Security and platform owners | Open |

## Related artefacts and sources

- [AI domain patterns](../../patterns/ai/README.md). No AI service guide or selection guide found.
- [ADR catalogue](../../standards/decisions/README.md). No accepted Foundry ADR found.
- [Guardrails](../../standards/all-resources/). Lifecycle gaps are above.
- [Microsoft Foundry overview](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry), checked during authoring 2026-12-08.
- No consuming workload architecture found. Consumers own composition.
