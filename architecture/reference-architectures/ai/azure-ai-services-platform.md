---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure AI services (Foundry Tools) platform reference architecture

This design shows a platform team how to offer prebuilt AI APIs (application
programming interfaces) to workload teams. Examples are speech, translation and
document reading. It is guidance. A [Document Intelligence profile](../../patterns/ai/services-standard.md) provides one account example, with no Azure verification.

- **Is it for you?** Yes, if your applications call a prebuilt or customisable
  AI API and use no generative model deployments. Check
  [Applicability and boundaries](#applicability-and-boundaries).
- **What can go wrong for good?** Purge, a lost encryption key and some naming
  choices cannot be undone. Read
  [Data loss, irreversible choices and retirement](#data-loss-irreversible-choices-and-retirement)
  first.
- **What must you decide?** Decisions AIS-D1 to AIS-D11 in
  [Technical design and decisions](#technical-design-and-decisions).
- **What do you do next?** Follow the [onboarding order](#onboarding-order).
- **Urgent date:** Azure Language Studio retires on 20 March 2027.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Scoped account example, Azure tests not run |
| Version | 0.4 |
| Domain | AI, with dependencies on identity, networking, data, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

The [claims file](../../../sources/claims/azure-ai-services-platform.yaml)
records quoted extracts for the product statements. No person has checked the
sources, so `sources_checked` is empty.

## Business need and platform outcome

The recommended outcome is one repeatable way to offer prebuilt AI APIs to
several workload teams. Access, network, quota, data handling and cost are then
decided once. No business case, baseline, target estate, funding or approval has
been supplied.

Foundry Tools, which this design also calls Azure AI services, are prebuilt and
customisable APIs and models
([overview](https://learn.microsoft.com/azure/ai-services/what-are-ai-services)).
The overview lists these current services:

| Service | What it does |
| --- | --- |
| Speech | Speech to text, text to speech, translation and speaker recognition |
| Translator | Translates text between languages |
| Language | Natural language understanding |
| Vision | Analyses images and videos. Check the retirements below |
| Document Intelligence | Turns documents into data |
| Content Understanding | Analyses various media types. Check the boundary below |
| Content Safety | Detects unwanted content |
| Custom Vision | Custom image recognition. Support is for existing customers until 25 September 2028 |
| Immersive Reader | Helps people read and understand text |

The overview also lists Foundry IQ (Azure AI Search). The
[Azure AI Search design](azure-ai-search-platform.md) covers search.

## Applicability and boundaries

Use this design for applications that call a prebuilt or customisable AI API. It
is one common design for the account and its controls, not a design for each
API. Other designs cover:

- models, agents and projects: [Microsoft Foundry design](microsoft-foundry-platform.md)
- search: [Azure AI Search design](azure-ai-search-platform.md)
- a shared model front door: [AI gateway design](azure-ai-gateway-platform.md)

Foundry resources can use the same resource type as the accounts here. Apply
this boundary rule, which is a design recommendation:

| Account | Governing design |
| --- | --- |
| Single-service or multi-service account that only serves prebuilt or customisable APIs, with no model deployments or projects | This design |
| Any account that has, or is to have, a model deployment, agent or project, including a multi-service one | [Microsoft Foundry design](microsoft-foundry-platform.md) |

Do not allow model deployments on accounts governed by this design. A model
deployment here means a deployment of a generative or foundation model. It does
not mean a custom model trained within one of these APIs. Content Understanding
features that use generative models need your own model deployments
([Content Understanding](https://learn.microsoft.com/azure/ai-services/content-understanding/overview)).
Those accounts belong to the Microsoft Foundry design.

A deployment check alone does not show that an account serves no models. Instant
access (preview) lets a Foundry project call a model with no deployment, in West
US 3 during preview. Model router Auto also works without a deployment, in every
model router region
([instant access](https://learn.microsoft.com/azure/foundry/concepts/instant-models)).
The platform team therefore:

1. Withholds the right to create deployments and projects from consumers.
2. Checks at onboarding and each review that the account has no deployments and
   no projects.
3. Turns instant access off. Microsoft documents an Azure Policy at
   subscription level, or an empty `modelAllowList` in the account's `instant`
   setting
   ([instant access](https://learn.microsoft.com/azure/foundry/concepts/instant-models)).

Whether model router Auto can be called on an account with no project is
unverified (AIS-OPEN-020). Test denied project creation, deployment creation,
instant model calls and Auto on the selected account kind and API. Do not infer
that a deployment inventory proves the boundary. If Content Understanding
requires a foundation model deployment or project, apply the Foundry design to
the model-enabled dependency and assess its identity, residency and cost. The account `kind` values on each side, and a role or
policy that enforces the rule, are unverified (AIS-OPEN-010). Until they are
verified, the check is manual.

Some services train custom models on your own data, and many can run in
containers on premises
([overview](https://learn.microsoft.com/azure/ai-services/what-are-ai-services)).
Container hosting is outside this design.

The adopting organisation supplies region, naming, tag values, targets,
approvals and risk acceptance. This design assumes it can provide enterprise
identity, connectivity, DNS (Domain Name System), governance and monitoring.
Their readiness is unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams call account endpoints. Decide the eligible APIs, versions and SDKs (software development kits) for each use case. | Platform and consumer roles recommended. |
| Variants and prerequisites | Single-service or multi-service account, custom models and customer-managed keys are options, not an approved catalogue. Use case, data classification, region, expected request rate and cost owner are inputs. | Platform, security and consumer roles. Agreement unverified. |
| Expectations | Availability, support hours, recovery point objective (RPO), recovery time objective (RTO), retention, rate limits and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | The platform team should own accounts, access, network and quota. Consumers own the use-case assessment, input data, output handling and quality testing. | Responsibility agreement unverified. |

## Requirements and traceability

AIS-REQ-001–006 are recommended design needs, not signed requirements. Their
source is the repository's resource coverage and guardrails (rules named GR-001
and so on). No workload acceptance criteria are supplied. Decisions AIS-D1–D11
are local recommendations, not architecture decision records (ADRs).

| ID | Requirement | Response | Acceptance and validation |
| --- | --- | --- | --- |
| AIS-REQ-001 | Offer APIs that fit a stated use case and are not retiring. | AIS-D1, AIS-D2. | Use-case record and API lifecycle check absent. Platform and consumer. |
| AIS-REQ-002 | Control identity and network access. | AIS-D3, AIS-D4, AIS-D5, AIS-D10, GR-001, GR-002. | Allowed and denied access, DNS and key rejection tests not run. Security and network. |
| AIS-REQ-003 | Protect content and results, including where they are processed. | AIS-D6, AIS-D7, GR-002. | Data approval and key recovery tests absent. Data owner and security. |
| AIS-REQ-004 | Recover from deletion and regional outage to an agreed level. | AIS-D8. | RPO, RTO and recovery tests absent. Service owner. |
| AIS-REQ-005 | Manage rate limits and cost. | AIS-D9, GR-003. | Load profile, budget and tag checks absent. Platform and finance. |
| AIS-REQ-006 | Operate and trace the service before promotion. | AIS-D11, operating model, deployment and guardrails. | [Operating procedure](../../runbooks/ai-services-operations.md) exists. Effective control and runtime evidence remain absent. Operations and engineering. |

## Data loss, irreversible choices and retirement

Read this before the design detail.

### Deletion and purge

- **Purging a resource is permanent.** Its data and keys are lost
  ([recover or purge](https://learn.microsoft.com/azure/ai-services/recover-purge-resources)).
  The Contributor role (assigned at subscription level) and Cognitive Services
  Contributor can purge
  ([recover or purge](https://learn.microsoft.com/azure/ai-services/recover-purge-resources)).
- **The recovery window is short.** A deleted resource can be recovered only
  within 48 hours of deletion
  ([recover or purge](https://learn.microsoft.com/azure/ai-services/recover-purge-resources)).
  Follow [Recover a deleted account](#recover-a-deleted-account).
- **The name is held after deletion.** You cannot create another resource with
  the same name for 48 hours unless you purge it
  ([recover or purge](https://learn.microsoft.com/azure/ai-services/recover-purge-resources)).
  Do not plan a replacement that deletes and recreates an account without
  allowing for this.
- **A custom subdomain cannot be changed once set**
  ([custom subdomains](https://learn.microsoft.com/azure/ai-services/cognitive-services-custom-subdomains)).
  Agree naming before creating the account.
- **An infrastructure destroy or replacement might purge the account.** Whether
  the AzureRM provider, the AzAPI provider or a module purges on destroy by
  default is unverified (AIS-OPEN-016). Until it is checked, treat every destroy
  or replace plan as able to purge. Turn purge-on-destroy off where the tool has
  that setting. Have a second person review such plans, and apply a delete lock
  where agreed.

### Customer-managed keys

The Content Safety
[encryption page](https://learn.microsoft.com/azure/ai-services/content-safety/how-to/encrypt-data-at-rest)
records these ways to lose access to data:

- **Deleting the key can destroy the data.** Without soft delete and purge
  protection on the key vault, you cannot recover the data after deleting the
  key.
- **Revoking access to the key** blocks access to all data in the resource.
- **Disabling the account's system-assigned managed identity** removes its
  access to the key vault. Data encrypted with your keys is then no longer
  accessible.
- **Moving the resource, resource group or subscription to another Microsoft
  Entra tenant** does not move the managed identity. Your keys might no longer
  work.

### Cost that continues

- **Provisioned deployments keep billing.** This design does not allow model
  deployments, but check for them before deleting an account. They bill from
  creation to deletion
  ([provisioned throughput](https://learn.microsoft.com/azure/foundry/openai/concepts/provisioned-throughput)).
  Charges for those on a deleted resource continue until it is purged
  ([recover or purge](https://learn.microsoft.com/azure/ai-services/recover-purge-resources)).
  Delete deployments before deleting the resource.
- **A purchased commitment plan is non-refundable.** Commitment tiers are not
  available on multi-service resources
  ([commitment tiers](https://learn.microsoft.com/azure/ai-services/commitment-tier)).
- **Web and connected container plans** run for a calendar month. To stop
  renewal, set auto-renewal to **Do not auto-renew**. Do this before midnight
  (UTC) on the last day of the month, or you pay for the next month
  ([commitment tiers](https://learn.microsoft.com/azure/ai-services/commitment-tier)).
- **Disconnected container plans** run for a calendar year and are charged in
  full at purchase. You have until midnight (UTC) on the last day of the
  commitment to end the plan
  ([commitment tiers](https://learn.microsoft.com/azure/ai-services/commitment-tier)).
- What deleting the account does to a plan is unverified (AIS-OPEN-015). Record
  the renewal date and owner when buying a plan.

### Speech customisation assets

Keep your own copy of training data, model definitions and other customisation
assets. Do not rely on the service to keep them safe.

### Retirements

Do not use services that Microsoft lists as retiring or retired for new
applications
([overview](https://learn.microsoft.com/azure/ai-services/what-are-ai-services)).
The overview does not show every retirement, so also check each API's own
overview.

| What | Date | Action |
| --- | --- | --- |
| Azure Language Studio, which moves to Microsoft Foundry ([SDK overview](https://learn.microsoft.com/azure/foundry/how-to/develop/sdk-overview)) | 20 March 2027 | Move Language Studio work now. |
| Document Intelligence API v2.1 ([Document Intelligence](https://learn.microsoft.com/azure/ai-services/document-intelligence/overview)) | 15 September 2027 | Move to v4.0. |
| Image Analysis 4.0 in Azure Vision. Calls fail after retirement ([Image Analysis](https://learn.microsoft.com/azure/ai-services/computer-vision/overview-image-analysis)) | 25 September 2028 | Do not start new work. Use the migration options linked from that page. |
| Custom Vision, supported for existing customers ([Custom Vision](https://learn.microsoft.com/azure/ai-services/custom-vision-service/overview)) | Until 25 September 2028 | Plan migration. |
| The Azure Language capabilities listed below ([SDK overview](https://learn.microsoft.com/azure/foundry/how-to/develop/sdk-overview)) | 31 March 2029 | Plan migration. |
| Document Intelligence API v3.0 ([Document Intelligence](https://learn.microsoft.com/azure/ai-services/document-intelligence/overview)) | 30 March 2029 | Move to v4.0. |

The Language capabilities retiring on 31 March 2029 are Key Phrase Extraction,
Sentiment Analysis and Opinion Mining, Custom Text Classification,
conversational language understanding (CLU), custom question answering (CQA),
Orchestration Workflow, Summarization and Entity Linking.

The overview marks Anomaly Detector, Content Moderator, Language Understanding,
Metrics Advisor, Personalizer and QnA Maker as retired.

## Platform architecture

### Topology and flows

Logical view, version 0.4, 2026-12-08, guidance maturity, owner unverified. It
answers how an application reaches an account and what the account depends on.
Editable source:
[azure-ai-services-platform-logical.mmd](../../diagrams/azure-ai-services-platform-logical.mmd).
Solid arrows show required flows in this view. Dashed arrows are optional. The
diagram has not been rendered or visually inspected, and shows no deployed
component.

```mermaid
flowchart LR
  accTitle: Foundry Tools account and access flows
  accDescr: The application calls the account through a private endpoint. Operators use a management path. Storage and key access are optional.
  subgraph consumer["Consumer boundary"]
    app["External: consumer application with managed identity"]
  end
  operators["External: operators and deployment pipeline"]
  dns["External: private DNS zones for each endpoint suffix used"]
  entra["External: Microsoft Entra ID"]
  pe["Recommended: private endpoint"]
  subgraph platform["Platform boundary"]
    account["Recommended: Foundry Tools account with custom subdomain"]
  end
  kv["Optional: Azure Key Vault for customer-managed key"]
  logs["Recommended: monitoring destination"]
  data["Optional: customer storage for training and input data"]

  app -->|"resolve endpoint name"| dns
  app -->|"get token"| entra
  app -->|"API request with content"| pe
  pe -->|"private connection"| account
  account -->|"API response"| pe
  pe -->|"Analysis result"| app
  operators -->|"manage account, network rules and roles"| account
  account -.->|"use encryption key"| kv
  kv -.->|"key response"| account
  account -->|"resource logs"| logs
  account -.->|"Request input data; path unverified"| data
  data -.->|"Training or input files"| account
```

Text view:

1. An application resolves the account name and gets a token.
2. It sends content to the account through a private endpoint, then receives the
   result.
3. Operators manage the account on a separate privileged path.

A key vault is involved only where you choose customer-managed keys. Customer
storage is involved only where an API reads training or input data from it.
Sharing one account between consumers is not isolation between them.

### Deployment paths

This view shows the private API route for an eligible client, independent account management and optional training or input data access. Authentication and outbound support must be verified for each API.

![Foundry Tools private API, account-management and optional storage paths. Verify authentication and outbound support for each API.](../../diagrams/azure-ai-services-platform-deployment.drawio.svg)

The managed account remains outside the client subnet. Choose API-specific endpoints and keyless authentication where supported. If foundation models or projects are required, assess those dependencies under the Microsoft Foundry design. A lack of deployments alone does not prove no model use.

[Editable Draw.io source](../../diagrams/azure-ai-services-platform-deployment.drawio). This is guidance,
not evidence of deployment. Actual visual inspection and configuration
validation remain open.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Foundry Tools account | Endpoint, configuration and quota, AIS-REQ-001/005. | Resource type `Microsoft.CognitiveServices/accounts` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/accounts)). | Platform. |
| Identity | Caller and operator access, AIS-REQ-002. | Microsoft Entra ID and managed identities (AIS-D3). | Identity, security and platform. |
| Network and DNS | Controlled reachability, AIS-REQ-002. | Private endpoint and DNS (AIS-D4, AIS-D5). [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended. | Network and platform. |
| Key vault | Optional key custody, AIS-REQ-003. | AIS-D7. | Security. |
| Training and input data storage | Optional source of custom model training data or input files, AIS-REQ-002/003. | Managed identity and private access where the API supports them (AIS-D10). The data owner sets retention. | Consumer owns data and retention. Platform and network own the access path. |
| Monitoring | Diagnosis, AIS-REQ-006. | Diagnostic settings provide resource logs for identifying issues and debugging ([diagnostic logging](https://learn.microsoft.com/azure/ai-services/diagnostic-logging)). | Monitoring and platform. |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | The enterprise team supplies subscription and policy scope. The platform team defines account boundaries. | Placement and region unverified. |
| Identity | The identity team provides identities. The platform team grants scoped roles. Consumers manage application identities. | Role design (AIS-OPEN-013), reviews and emergency access unverified. |
| Networking | The network team provides paths and DNS. Consumers test from their clients. | End-to-end resolution and egress rules unverified. |
| Governance | The governance team sets assignments and exceptions. Consumers supply classification and cost owner. | Policy scope and exceptions unverified. |
| Monitoring | The monitoring team provides collection and alert routing. | Signals, retention and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Recommended choice and trade-off | Owner |
| --- | --- | --- | --- |
| AIS-D1 | AIS-REQ-001 | Select each API for a stated use case. Check its lifecycle and API version before onboarding. Do not start new work on a retiring service. | Platform and consumer. |
| AIS-D2 | AIS-REQ-001/005 | Use one account for each cost owner by default. Choose single-service or multi-service from access, cost, quota and blast-radius needs. Sharing reduces resources but widens the reach of a role or key. Multi-service resources have no commitment tiers. Share only with a tested usage attribution method (AIS-OPEN-019). | Platform and finance. |
| AIS-D3 | AIS-REQ-002 | Use Microsoft Entra ID with managed identities, then disable key authentication. Clients that only support keys need change or an exception. | Security and platform. |
| AIS-D4 | AIS-REQ-002 | Use private endpoints and deny public access by default under GR-001. This adds DNS work and can block dependent Azure services. | Network and security. |
| AIS-D5 | AIS-REQ-002 | Plan DNS and client endpoints for each API before onboarding it. | Network and consumer. |
| AIS-D6 | AIS-REQ-003 | Before onboarding each API, agree which data may be sent and where it is processed and kept. Agree where a person must check results. | Data owner and consumer. |
| AIS-D7 | AIS-REQ-003 | Use service-managed encryption unless a documented requirement calls for customer-managed keys (GR-002). Customer-managed keys add a dependency that can cut off all data. | Security. |
| AIS-D8 | AIS-REQ-004 | Design recovery for each API against agreed failure scenarios. A second region adds cost, model copying and client switching. | Service owner and consumer. |
| AIS-D9 | AIS-REQ-005 | Measure peak request rate, then choose tier, rate limit, autoscale and any commitment. Higher limits can raise the bill. | Platform and finance. |
| AIS-D10 | AIS-REQ-002/003 | Limit what the account itself can call. Document each outbound flow and restrict destinations where the API supports it. Read stored data with a managed identity rather than shared access signature URLs where supported. Some APIs or features might not work with these limits. | Security, network and consumer. |
| AIS-D11 | AIS-REQ-004/006 | Alert on risky account changes and on service health, with a responder who can act within the 48-hour recovery window. This adds alert handling and log cost. | Operations and security. |

### Identity (AIS-D3)

- Microsoft Entra authentication always needs a custom subdomain name. Regional
  endpoints do not work with it. Managed identities are supported
  ([authentication](https://learn.microsoft.com/azure/ai-services/authentication)).
- You can disable key authentication to enforce Microsoft Entra authentication.
  Propagation can take up to several hours, so old keys may still be accepted
  ([disable local authentication](https://learn.microsoft.com/azure/ai-services/disable-local-auth)).
  Confirm the change with a request that is rejected.

#### Speech clients

**Default:** do not enable key-based access as a standing exception for Speech.
Validate the chosen SDK, method, endpoint and network with a synthetic resource
before changing production. Where keyless authentication cannot be supported,
block the variant or obtain a scoped, time-limited exception from the security
owner. Check ConversationTranslator separately. The custom subdomain choice
cannot be reversed on that resource.

Microsoft's pages do not agree clearly for this case (AIS-OPEN-005):

- The custom subdomain page says Speech uses custom subdomains with private
  endpoints only, and regional endpoints otherwise
  ([custom subdomains](https://learn.microsoft.com/azure/ai-services/cognitive-services-custom-subdomains)).
- The Speech page says to create a custom domain name for Microsoft Entra
  authentication
  ([Speech authentication](https://learn.microsoft.com/azure/ai-services/speech-service/how-to-configure-azure-ad-auth)).
- The same page says `ConversationTranslator` does not support Microsoft Entra
  authentication.

#### Role design

This is a design recommendation. Give each calling application a data-plane role
(permission to call the API) that cannot list or regenerate keys.

Do not grant these roles to calling applications. Each can list keys
([built-in roles](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/ai-machine-learning)):

- Cognitive Services User. Microsoft's
  [authentication page](https://learn.microsoft.com/azure/ai-services/authentication)
  assigns this role in its example, so do not copy that step.
- Cognitive Services Contributor.
- Cognitive Services Language Owner.
- Foundry User.

The built-in roles in the table below are candidates to test. Their definitions
contain no key listing action
([built-in roles](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/ai-machine-learning)).
Whether each one fits your calls is unverified (AIS-OPEN-013).

| Caller | Candidate role | Check |
| --- | --- | --- |
| Speech | Cognitive Services Speech User | It can also write and delete transcriptions. |
| Language | Cognitive Services Language Reader | Test every Language operation you call. |
| Immersive Reader | Cognitive Services Immersive Reader User | It allows creating reader sessions. |
| Other services | None identified | Find a role or define a custom one. |

Before granting a role:

1. Run `az role definition list --name "<role name>"`, or open **Access control
   (IAM)**, **Roles**, **View** in the Azure portal
   ([list role definitions](https://learn.microsoft.com/azure/role-based-access-control/role-definitions-list)).
2. Confirm that `actions` includes neither
   `Microsoft.CognitiveServices/accounts/listkeys/action` nor a wildcard that
   covers it.
3. Assign it, then confirm that the caller's request succeeds and that it cannot
   list keys. Check inherited assignments too.

Limit key listing, key regeneration, account changes (including key
authentication and network rules), deletion and purge to named operator roles.
The operator role names are unverified (AIS-OPEN-013).

### Network and DNS (AIS-D4, AIS-D5)

From
[virtual networks](https://learn.microsoft.com/azure/ai-services/cognitive-services-virtual-networks):

- Resources accept connections from any network by default.
- A deny rule also blocks requests from other Azure services, the Azure portal,
  and logging and metrics services. Plan and test each of those paths.
- Private endpoints are supported.
- Clients use the same connection string through a private endpoint as through
  the public endpoint, except Speech, which needs a separate endpoint.
- Each resource supports up to 100 virtual network rules, which can be combined
  with IP rules.

One resource can expose more than one endpoint suffix, so configure private DNS
for each one the workload uses
([private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)).
Check the GR-001 warning about linking private DNS zones before doing so.

Which monitoring and Azure service paths still work under a deny rule, and the
exception each needs, are unverified (AIS-OPEN-012). Onboarding is not complete
until a test request appears in the monitoring destination.

### Outbound access (AIS-D10)

GR-001 requires outbound and service-to-service paths to be limited and
documented. The following are design requirements. Product support for each is
unverified (AIS-OPEN-011):

- Restrict the account's outbound calls to an approved list of destination names
  where the API supports it.
- Decide and record whether trusted Azure services may bypass the network rules.
  Do not allow it without a named need.
- For training and input data, use a managed identity and a private path to the
  storage account. Treat a shared access signature URL as an exception with a
  short expiry.
- Do not pass caller-supplied URLs to an API without validating them.

### Data handling and encryption (AIS-D6, AIS-D7)

- Custom Vision does not replicate data outside the chosen region, except for
  one region, `NorthCentralUS`
  ([Custom Vision](https://learn.microsoft.com/azure/ai-services/custom-vision-service/overview)).
  Do not assume the same behaviour for other APIs.
- Require TLS (Transport Layer Security) 1.2 or higher for every connection to
  the account and its dependencies (GR-002). What the account enforces, and
  whether the minimum is configurable, are unverified (AIS-OPEN-014).
- Content Safety encrypts data automatically when it is persisted
  ([encryption at rest](https://learn.microsoft.com/azure/ai-services/content-safety/how-to/encrypt-data-at-rest)).
- For a customer-managed key, the key vault must be in the same region and
  Microsoft Entra tenant as the resource. It can be in another subscription
  ([encryption at rest](https://learn.microsoft.com/azure/ai-services/content-safety/how-to/encrypt-data-at-rest)).
- For Content Safety, you cannot enable the key when you create the resource.
  Plan a second step, and send no data before it is done
  ([encryption at rest](https://learn.microsoft.com/azure/ai-services/content-safety/how-to/encrypt-data-at-rest)).
- Rotating a key does not finish the job. Update the resource to the new key URI
  ([encryption at rest](https://learn.microsoft.com/azure/ai-services/content-safety/how-to/encrypt-data-at-rest)).

Before enabling a customer-managed key, the security team does the following.
These are design requirements:

1. Turns on soft delete and purge protection on the key vault. Check that both
   show as enabled.
2. Grants the account's managed identity only the key permissions it needs.
3. Names a key custodian and records the ownership, recovery and availability
   plan (GR-002).
4. Writes the rotation procedure, including the key URI update.
5. Sets a notification ahead of any key expiry. Do not rely on change alerts to
   warn of it.
6. Tests the path from the service to the vault, including with the vault
   firewall on. Check that the account can still read its data.

The effect of key expiry and the network path to a firewalled vault are
unverified (AIS-OPEN-022).

### Recovery (AIS-D8)

#### Recover a deleted account

You have 48 hours from deletion, and a purged resource cannot be recovered
([recover or purge](https://learn.microsoft.com/azure/ai-services/recover-purge-resources)).
The role needed to recover is unverified (AIS-OPEN-021). Confirm it before you
need it.

1. If the resource group was deleted, create it again.
2. If the resource used customer-managed keys and its key vault is deleted,
   restore the vault.
3. If the resource used customer-managed storage and the storage account is
   deleted, restore the storage account.
4. Restore the resource. In the Azure portal, open the service for that API
   type, select **Manage deleted resources**, then **Recover**. Or run:

   ```azurecli
   az resource create --subscription {subscriptionID} -g {resourceGroup} -n {resourceName} --location {location} --namespace Microsoft.CognitiveServices --resource-type accounts --properties "{\"restore\": true}"
   ```

5. Wait a couple of minutes and refresh. It worked when the resource appears in
   the resource list.

These steps and prerequisites come from
[recover or purge](https://learn.microsoft.com/azure/ai-services/recover-purge-resources).

#### Regional outage

Failover behaviour differs by API. Only these are recorded:

| API | Recorded behaviour | Recommended response |
| --- | --- | --- |
| Document Intelligence | A resource and its operations stay in one region. Resilience needs at least two resources in different regions, with custom models and classifiers synchronised by you ([disaster recovery](https://learn.microsoft.com/azure/ai-services/document-intelligence/how-to-guides/disaster-recovery)). | Where required, deploy two and test the copy and client switch. |
| Speech | Keys, data, models and deployments belong to one region. Custom speech and custom voice have no automatic failover ([resiliency and recovery](https://learn.microsoft.com/azure/ai-services/speech-service/resiliency-and-recovery-plan)). | Keep your own copies of customisation assets. Plan a second-region resource and client switch. |
| Custom Vision | Parts of the service are maintained across regions ([Custom Vision](https://learn.microsoft.com/azure/ai-services/custom-vision-service/overview)). | Do not treat this as a recovery commitment. |
| Others | Not checked (AIS-OPEN-003). | Agree an application fallback before relying on the API. |

Keep your own copy of training data, model definitions and account
configuration. This is a design recommendation.

### Rate limits and cost (AIS-D9)

- The general default rate limit is 10 transactions per second, raised by
  support request
  ([autoscale](https://learn.microsoft.com/azure/ai-services/autoscale)). Limits
  for a particular API may differ (AIS-OPEN-003).
- Autoscale of rate limits is off by default for new resources and is not
  available on the free tier. Turning it on can raise the bill because more
  calls succeed
  ([autoscale](https://learn.microsoft.com/azure/ai-services/autoscale)).
- A paid tier alone does not mean autoscale is available. Of the current
  services, the page lists Vision, Language (some features only), Custom Vision
  (Prediction) and Immersive Reader
  ([autoscale](https://learn.microsoft.com/azure/ai-services/autoscale)). The
  page also still names retired services. Check support for each API before
  relying on autoscale.
- Pricing tiers and billing follow transaction volume, and many services have an
  F0 free tier for trying the service
  ([overview](https://learn.microsoft.com/azure/ai-services/what-are-ai-services)).
- Handle throttling in clients with bounded retries and a fallback. Set budgets
  and alerts for each cost owner. These are design recommendations.
- Account tags and budgets cannot split a shared account between consumers. See
  AIS-D2.

Estimate these cost drivers. Per-API charges and prices are unverified
(AIS-OPEN-009):

| Driver | Bills while idle? | Fixed by an earlier choice |
| --- | --- | --- |
| Transactions, including extra calls allowed by autoscale | No | Tier |
| Commitment plan | Yes, for the committed term | Purchase is non-refundable |
| Custom model training and hosting | Hosting might. Check each API | API choice |
| Provisioned deployment (not allowed under this design) | Yes | Account boundary rule |
| Second-region resource and model copies | Might. Check each API | AIS-D8 |
| Private endpoints and private DNS | Expect yes. Check | AIS-D4 |
| Log ingestion and retention | Retention does | AIS-D11 |
| Key vault and keys | Check | AIS-D7 |
| Customer storage for training and input data | Yes, while data is kept | Retention |

### Alternatives and variants

| Option | IDs | When to consider it and the trade-off |
| --- | --- | --- |
| Single-service account | AIS-D2 | You need a narrower access and cost boundary, or a commitment tier. More resources to run. |
| Multi-service account | AIS-D2 | You want fewer resources. Shared access and quota boundary, and no commitment tiers. |
| Containers on premises | AIS-D1, AIS-D6 | Possible for many services. Needs a separate hosting design and a terms check. |
| A model through the Foundry design | AIS-D1 | A prebuilt API does not fit. Outside this design. |

## Security and threat model

Assets include submitted content, results, custom models, training data, keys,
role assignments and logs. Trust boundaries are application-to-account,
operator-to-management and platform-to-dependencies. A formal threat model,
responsible AI assessment and residual-risk acceptance are missing. The security
owner leads that work.

| Risk | Requirements and controls | Recommended mitigation | Test and residual risk |
| --- | --- | --- | --- |
| AIS-T1: sensitive content goes to an unapproved API or region | AIS-REQ-003. GR-002 covers transport and storage only | Approve each use (AIS-D6). Limit which identities can call which account. | Approval and access tests absent. Misuse by an approved caller remains. |
| AIS-T2: a leaked key allows use and cost outside the application | AIS-REQ-002, GR-002 | Disable keys (AIS-D3). Until then, store them in a managed secret store and rotate them. | Rejection test not run. The propagation delay remains. |
| AIS-T3: a wrong or biased result drives an automated action | AIS-REQ-001, no guardrail | Test with representative data, define a fallback and require human review where agreed. | Quality testing absent. Model error remains. |
| AIS-T4: unintended public or cross-consumer reach | AIS-REQ-002, GR-001 | Use private endpoints, deny public access and separate accounts where needed. | Reachability tests absent. Misconfiguration remains. |
| AIS-T5: deletion, purge or lost key destroys data or service | AIS-REQ-003/004, GR-002 | Restrict delete and purge rights, protect the key vault and managed identity, keep copies of training data and alert on deletion (AIS-D11). | Recovery not exercised. Loss after purge or the 48-hour window remains. |
| AIS-T6: throttling or unplanned spend | AIS-REQ-005, GR-003 for allocation only | AIS-D9, budgets and alerts. | Load test absent. Shared quota contention remains. |
| AIS-T7: data leaves through calls the account makes | AIS-REQ-002/003, GR-001 | Restrict outbound destinations and trusted service bypass, and validate caller-supplied URLs (AIS-D10). | Outbound tests absent. APIs without an outbound restriction remain exposed. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| AIS-REQ-001–006 | [Document Intelligence pattern](../../patterns/ai/services-standard.md), guidance and account configuration example. | The [module](../../../infra/terraform/modules/ai/ai-services/README.md) creates one FormRecognizer S0 account. Other APIs require separate assessment. |

## Well-Architected Framework and evidence

This is a platform assessment only, not certification, against the
[Well-Architected Framework (WAF) pillars](https://learn.microsoft.com/azure/well-architected/pillars).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | AIS-REQ-004, AIS-D8 | A second region adds cost and work. Zone behaviour, service level agreement (SLA) terms and most APIs are unverified. |
| Security | AIS-REQ-002/003, AIS-D3–D7 | Private access and keyless sign-in add dependencies. Threat and access tests are missing. |
| Cost Optimization | AIS-REQ-005, AIS-D2, AIS-D9 | Autoscale and commitments can increase spend. Prices and volumes are unknown. |
| Operational Excellence | AIS-REQ-006, AIS-D1 | API retirements and custom model lifecycle need tracking. An [operations runbook](../../runbooks/ai-services-operations.md) exists. Procedures remain untested in Azure. |
| Performance Efficiency | AIS-REQ-005, AIS-D9 | Rate limits and latency need load tests against each API. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Follow the order below. | Supply use case, data classification, request rate, region and cost owner. Run allowed and denied tests. | Intake and acceptance unverified. |
| Operations | Watch errors, throttling, cost, access and retirement notices. Resource logs can take up to two hours to become queryable ([diagnostic logging](https://learn.microsoft.com/azure/ai-services/diagnostic-logging)), so do not rely on them alone for urgent alerts. | Own result quality, fallbacks and custom models. | [Operator checks](../../runbooks/ai-services-operations.md) exist. Alert delivery and support agreement remain unverified. |
| Change and transition | Review API version, network, identity and tier changes. Plan rollback. | Retest quality and clients. | No change plan. Some choices above cannot be reversed. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review date. | The risk owner accepts explicitly. The consumer plans migration. | No exceptions or approvals recorded. |
| Offboarding | Follow the order below. | The data owner confirms export, retention and deletion obligations. | Procedure not exercised. |

### Onboarding order

This is a design recommendation. The named role does each step. The exact Azure
roles for operators are unverified (AIS-OPEN-013).

1. **Consumer:** supply use case, data classification, request rate, region and
   cost owner. Done when the data owner has approved the use (AIS-D6).
2. **Platform and consumer:** check the API's lifecycle, version and boundary
   rule (AIS-D1). Done when no retirement or model deployment need blocks it.
3. **Platform and network:** agree the account type (AIS-D2), custom subdomain
   name and DNS plan (AIS-D5). The name cannot change later.
4. **Platform:** create the account with the custom subdomain. Done when the
   endpoint shows that name.
5. **Security:** if a customer-managed key is required, complete the
   [key steps](#data-handling-and-encryption-ais-d6-ais-d7). Send no data before
   the account shows the key.
6. **Platform and monitoring:** set diagnostic logs, alerts, tags and any agreed
   delete lock. Done when a test alert reaches the responder.
7. **Network:** create the private endpoint and DNS records. Test that clients
   resolve and reach the private address, then deny public access. Done when a
   public request is refused.
8. **Platform:** assign the caller role. Done when a Microsoft Entra sign-in
   call succeeds and the caller cannot list keys.
9. **Security and platform:** disable key authentication, unless an exception
   applies. Done when a request with a key is rejected.
10. **Platform and consumer:** confirm no deployments, no projects and instant
    access off. Done when a test request appears in the monitoring destination.

### Alerts and audit (AIS-D11)

These are design recommendations. The adopting organisation supplies thresholds,
retention and responders.

- Export the Activity log.
- Alert on network rule or public access changes and key authentication being
  re-enabled.
- Alert on key listing or regeneration, role changes and account deletion or
  purge.
- Alert on changes to the key vault, the key or the account's managed identity.
- Name a responder who can act on a deletion alert within 48 hours, using
  [the recovery steps](#recover-a-deleted-account).
- Consider a delete lock on the account and key vault.
- Add metric alerts for errors, throttling and latency, so urgent alerts do not
  depend on resource logs. Metric names for each API are unverified
  (AIS-OPEN-017).
- Set resource log retention and limit who can read the logs.

### Offboarding order

This is a design recommendation.

1. Confirm that no other consumer uses the account.
2. Check for commitment plans. Set each to **Do not auto-renew** before its
   [deadline](#cost-that-continues). If a plan exists, confirm with the billing
   owner or Microsoft support what deleting the account does (AIS-OPEN-015).
3. Export or dispose of custom models and training data as authorised.
4. Delete any custom model endpoints and any model deployments.
5. Remove consumer roles and private endpoints.
6. Delete the account. Recovery is possible for 48 hours.
7. Keep any customer-managed key, its key vault and the account's access to the
   key until the 48-hour window closes or an authorised purge completes. Keep
   them longer if retention obligations require it.
8. Purge only if authorised. Purge cannot be undone.
9. Check the next bill, including any commitment or reservation.

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| AIS-REQ-001–006 | [Document Intelligence pattern](../../patterns/ai/services-standard.md) and [module](../../../infra/terraform/modules/ai/ai-services/README.md). | The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is the composition location, not a verified root for this service. | [Example root](../../../infra/terraform/examples/ai-services/README.md) and [mock assertions](../../../infra/terraform/modules/ai/ai-services/tests/requirements.tftest.hcl) exist. No Azure evidence. Engineering owner. |

You can deploy the account resource with the AzAPI Terraform provider. It has
`publicNetworkAccess` and `customSubDomainName` properties
([template reference](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/accounts)).
An earlier outline recorded that the Azure Verified Modules index lists a
Cognitive Services account module. That was not rechecked, and its inputs have
not been assessed.

A built-in Azure Policy definition covers disabling key access
([disable local authentication](https://learn.microsoft.com/azure/ai-services/disable-local-auth)).
Its effects and any assignment are unverified. The repository module fixes FormRecognizer S0, a custom subdomain and system identity.
It disables public and local authentication, restricts outbound access, and sets network Deny with no bypass.
It creates no private endpoint, custom model, data-role grant, diagnostic setting or recovery capability.
Follow the operations runbook and verify each client path before use. Do not infer family-wide support from this profile.

In this table, OPA means Open Policy Agent.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| AIS-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Not found for this service. | Not found. | Not evidenced. | Review public access, endpoints and DNS manually. Network and security. |
| AIS-REQ-002/003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Not found. | Not found. | Built-in key access definition exists. Assignment not evidenced. | Check identity, TLS and key custody manually. Security. |
| AIS-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Verify tags and cost allocation. Governance and engineering. |

Manual review is not an implemented control.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) and the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| AIS-REQ-003, AIS-T1/7 | [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md), AIS-STD-005 | [GR-010 placement definition](../../../infra/policy-as-code/azure-policy/ai-services/GR-010-location.json), matching Checkov and OPA check account location only. Audit effect and unverified aliases do not prove processing, storage, logs or recovery locations. |
| AIS-REQ-002/003 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md) and [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md), AIS-STD-003/004 | Mock assertions check keys disabled for the Document Intelligence profile. Verify supported caller roles, key rejection and effective grants. |
| AIS-REQ-004/006 | [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md), AIS-STD-007–011 | Prove log delivery, recovery, supported API lifecycle, reviewed changes and drift for each selected API. No service-wide enforcement is claimed. |

## Promotion gates and acceptance

These suggested gates need agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Threat model, responsible AI assessment, trade-offs, exceptions and responsibilities accepted. | Architecture, security, data and operations: no acceptance evidence. |
| Deployable | Pattern, root, versions, control tests and runbooks verified. | Engineering, security and operations: no acceptance evidence. |
| Environment verification | Actual configuration, assignments, client paths and recovery checked for the intended environment. | Environment owner and operators: unverified. |

## Validation checklist

- [ ] Open the cited sources and set `sources_checked`.
- [ ] Agree requirements, measurable criteria, contract and owners.
- [ ] Confirm lifecycle, region, limits, data handling and recovery for each API.
- [ ] Test allowed and denied access, key listing, outbound limits, DNS and key
      rejection.
- [ ] Confirm that logs arrive and alerts reach a responder.
- [ ] Exercise deletion recovery and any second-region switch.
- [ ] Exercise onboarding and offboarding.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| AIS-OPEN-001 | Consumers and data owners approve each use. | Consumer and data owners |
| AIS-OPEN-002 | Engineering assesses the module and establishes control coverage, including provider resource names and the built-in policy's effects. | Engineering and policy owners |
| AIS-OPEN-003 | Unverified for each API: regional availability by tier, rate limits, regional failover (including Translator, Language, Vision, Content Safety and Content Understanding), data retention, processing location and responsible AI obligations. | Evidence verifier and platform |
| AIS-OPEN-004 | Unverified: availability zone behaviour and SLA terms. No service-wide reliability guide was found. | Evidence verifier and operations |
| AIS-OPEN-005 | Test whether Speech clients without private endpoints can use Microsoft Entra authentication, given the custom subdomain guidance. | Evidence verifier and identity |
| AIS-OPEN-006 | Unverified: customer-managed key support and required tier for APIs other than Content Safety. | Evidence verifier and security |
| AIS-OPEN-007 | Closed: the Language Studio, Language capability and Document Intelligence dates are listed above and quoted in the claims file. | Evidence verifier |
| AIS-OPEN-008 | Closed: the retired services are listed above and quoted in the claims file. | Evidence verifier |
| AIS-OPEN-009 | Unverified: current prices and per-API custom model training and hosting charges. | Finance |
| AIS-OPEN-010 | Unverified: account `kind` values for each side of the Foundry boundary, and a role or policy that blocks model deployments. | Evidence verifier, platform and policy owners |
| AIS-OPEN-011 | Unverified for each API: outbound restriction and allowed destination list, trusted Azure services bypass, and managed identity and private access to storage. | Evidence verifier, security and network |
| AIS-OPEN-012 | Unverified: which monitoring and Azure service paths work under a deny rule, and the exception each needs. | Network and monitoring |
| AIS-OPEN-013 | Test the candidate caller roles, find roles for the other services and name operator roles, including which can re-enable key authentication. | Security and identity |
| AIS-OPEN-014 | Unverified: the TLS version the account enforces and whether it is configurable. | Evidence verifier and security |
| AIS-OPEN-015 | Unverified: what deleting the account does to a commitment plan. | Finance and evidence verifier |
| AIS-OPEN-016 | Unverified: purge-on-destroy defaults in the AzureRM provider, the AzAPI provider and the Azure Verified Module. | Engineering and evidence verifier |
| AIS-OPEN-017 | Unverified: metric names for errors, throttling and latency for each API. | Operations and evidence verifier |
| AIS-OPEN-018 | Closed: the current services that support autoscale are listed above and quoted in the claims file. | Evidence verifier |
| AIS-OPEN-019 | For any shared account, agree and test how usage and cost are attributed to each consumer. | Platform and finance |
| AIS-OPEN-020 | Unverified: whether model router Auto can be called on an account with no project. | Evidence verifier and platform |
| AIS-OPEN-021 | Unverified: the role needed to recover a deleted account. | Evidence verifier and operations |
| AIS-OPEN-022 | Unverified: the effect of customer-managed key expiry, and the network path from the service to a firewalled key vault. | Evidence verifier and security |

## Related artefacts and sources

Sources are linked where used and quoted in the
[claims file](../../../sources/claims/azure-ai-services-platform.yaml). See also
the [Microsoft Foundry design](microsoft-foundry-platform.md),
[ADR catalogue](../../standards/decisions/README.md) and
[AI patterns](../../patterns/ai/README.md). No service guide or consuming
workload design has been identified.
