---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure API Center platform

Azure API Center is a catalogue of your organisation's APIs, wherever they run.
Publishers record APIs and Model Context Protocol (MCP) servers, and consumers
find them. MCP is an open standard that connects AI models and agents to
external data and services. API Center is not a runtime gateway: it does not
host or proxy APIs
([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-center)).

- **Use this design when** you need one inventory to find APIs and MCP servers,
  and an architecture review accepts API Center.
- **Do not use it when** you need a gateway or an API implementation, or when an
  existing inventory or manual process meets the same checks.
- **Decide** the plan and region, who can read, how records get in, what must
  pass before publication, and how to rebuild the catalogue.
- **Do next** the steps in [Start here](#start-here).

> **Warning: actions that remove records.** Deleting an integration with an API
> source deletes the APIs it synchronised, with their environment and
> deployments
> ([synchronise from API Management](https://learn.microsoft.com/en-us/azure/api-center/synchronize-api-management-apis)).
> Deleting an API in a linked API Management instance is also synchronised.
> A deleted API center might be recoverable only within 30 days
> ([backup and restore](https://learn.microsoft.com/en-us/azure/api-center/backup-restore)).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Exception candidate. Not deployable and not verified in Azure |
| Version | 0.1 |
| Domain | Integration, with governance, security and management dependencies |
| Owner | API governance platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08, against repository files and the Microsoft pages in AC-S03. No Azure test. No person has approved the sources |

"Exception candidate" means the
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
does not make API Center a default. Your architecture review must accept it
before you adopt it.

## Business need and boundaries

The [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
lists API Center as an architecture review candidate for an inventory of APIs
and MCP servers. This design recommends an inventory for publishers and
consumers. It is not a mandatory product selection, a runtime gateway, an API
implementation or an assurance that the inventory is complete.

The separate [API Management design](azure-api-management-platform.md) covers
the gateway. Neither design requires a shared instance or an integration. Your
current inventory, the supported MCP metadata, your baseline and your target are
unknown.

### Start here

Use a non-production catalogue first.

1. Confirm API Center is wanted over your existing inventory. It worked when the
   architecture review decision is recorded.
2. Name the service, publisher, security, operations and monitoring owners. It
   worked when each has a named role under AC-O01.
3. Check the [plan limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits#azure-api-center-limits)
   and [available regions](https://learn.microsoft.com/en-us/azure/api-center/overview#available-regions).
   It worked when the plan and region are recorded.
4. Create the catalogue with the
   [quickstart](https://learn.microsoft.com/en-us/azure/api-center/set-up-api-center).
   You need at least Contributor on the subscription, and the
   `Microsoft.ApiCenter` resource provider registered. Add the
   [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) tags.
   It worked when the deployment completes.
5. Set up the
   [API Center portal](https://learn.microsoft.com/en-us/azure/api-center/set-up-api-center-portal)
   with Microsoft Entra ID sign-in, not anonymous access. This needs permission
   to create an app registration and assign roles. Assign
   `Azure API Center Data Reader` to a consumer group, scoped to the API center.
   It worked when a group member can sign in and see the catalogue.
6. Classify one low-risk API, check its definition holds no secrets, then
   [register it](https://learn.microsoft.com/en-us/azure/api-center/tutorials/register-apis).
   It worked when it appears on the **Assets** page.
7. Run the success test below and record the results.

**Success test.** All three must be true:

- An authorised consumer finds the registered API in the portal.
- A user without access cannot see it.
- A user who has only the Data Reader role cannot edit it.

### Platform service contract

| Element | Recommended scope and prerequisites | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | API publishers supply inventory metadata. Authorised consumers discover records through the portal or other data plane clients. Governance operators administer the catalogue. Metadata schema, API versions and MCP metadata fit are TBD. | API platform and publisher owners. Agreement missing. |
| Variants | One shared catalogue or isolated catalogues. Synchronised or manually registered records. Publishers supply ownership, lifecycle, classification and interface descriptions. | Governance and publisher owners. No variant agreed. |
| Expectations | Inventory completeness, freshness, availability, support hours, recovery and onboarding targets TBD. | Service owner unassigned. No agreement. |
| Boundaries | The platform team operates inventory access and governance. Publishers own record accuracy and the API lifecycle. Consumers check an API is fit for their use. Gateway and backend teams operate runtime services. | Hand-offs and provider escalation unverified. |

## Requirements and traceability

| Source | Provenance and status |
| --- | --- |
| AC-S01 | [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md). Marks API Center as an exception candidate that needs feature and owner checks. Not an approval. |
| AC-S02 | [GR-001 network isolation](../../standards/all-resources/GR-001-network-isolation.md), [GR-002 encryption and TLS](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003 FinOps tags](../../standards/all-resources/GR-003-mandatory-finops-tags.md). Repository controls that apply where the service supports them. |
| AC-S03 | Microsoft Learn: [overview](https://learn.microsoft.com/en-us/azure/api-center/overview), [FAQ](https://learn.microsoft.com/en-us/azure/api-center/frequently-asked-questions), [MCP servers](https://learn.microsoft.com/en-us/azure/api-center/register-discover-mcp-server) and the pages linked in this document. Quotes are in the facts file. Your configuration's behaviour is **unverified**. |
| AC-S04 | The [API Center standard](../../standards/api-center.md) covers the service. The [pattern catalogue](../../pattern-catalogue.md) lists `integration-apicenter-standard` as planned, with no pattern document or Terraform. |

| ID | Recommended need and source | Design, acceptance and evidence |
| --- | --- | --- |
| AC-R01 | Discover governed API inventory (AC-S01) | AC-D01 and AC-D05. The success test is the minimum. Metadata, eligible consumers, coverage and freshness targets TBD. Test results missing. |
| AC-R02 | Protect metadata and access (AC-S02) | AC-D02 and AC-D06. The success test is the minimum. Classification, authorisation and network criteria TBD. Test results missing. |
| AC-R03 | Maintain and recover inventory (AC-S01) | AC-D03. Update, retention, restoration and lifecycle criteria TBD. Exercise missing. |
| AC-R04 | Manage capacity, cost and accountability (AC-S01, AC-S02) | AC-D04. Budget, volume and allocation TBD. Reconciliation missing. |
| AC-R05 | Trace changes and controls (AC-S02, AC-S04) | Operations and gates below. Implementation and evidence missing. |

These are design needs derived in this repository, not approved enterprise
requirements. Authoritative revisions, acceptance criteria and the source of
truth across repository documents are unverified.
Working-tree revisions of the repository sources are not recorded.

## Platform architecture and decisions

When a publisher links API Management to API Center, the catalogue receives
API metadata. The lower path shows how an application uses the API after
the owner grants access.

![API publishers configure API Management. API Center receives catalogue updates, while client applications call the gateway and backend.](../../diagrams/api-management-discovery-runtime.drawio.svg)

Finding an API gives the developer a catalogue record. The application still
needs a valid credential and a network path to the gateway. [Editable draw.io source](../../diagrams/api-management-discovery-runtime.drawio).

### Plan and region

Recommended: use the **Standard** plan for production, and Free only to evaluate
or for small-scale use. The service owner decides. Microsoft offers no support
for the Free plan
([overview](https://learn.microsoft.com/en-us/azure/api-center/overview)), and
only Standard has a service-level agreement (SLA), for data plane operations
([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-center)).
The Azure CLI creates an API center in the Free plan by default.

| [Limit](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits#azure-api-center-limits) | Free | Standard |
| --- | --- | --- |
| APIs | 200 | 10,000 |
| Versions per API | 5 | 100 |
| Linked API sources | 1 | 5 |
| APIs synchronised from a linked API source | 200 | 10,000 |
| Data plane requests per minute | 3,000 | 6,000 |

Check the linked page for the other limits. Choose a region from the
[supported list](https://learn.microsoft.com/en-us/azure/api-center/overview#available-regions).
Your organisation supplies the region.

### Decisions

| Decision | Requirements | Recommended choice and trade-off |
| --- | --- | --- |
| AC-D01 | AC-R01 | Require a named publisher and lifecycle metadata before catalogue entry. For synchronised sources, see [AC-D06](#publication-review-for-ac-d06). Coverage and ownership improve, but publishers do more work. Test that the metadata schema fits your APIs and MCP servers. |
| AC-D02 | AC-R02 | Require Microsoft Entra ID sign-in and least-privilege roles. Allow anonymous access only by recorded exception. Tighter access reduces exposure but can make APIs harder to find. |
| AC-D03 | AC-R03 | Keep registrations and definitions in version control as the source of truth, and test a rebuild from it. Agree update cadence, stale-record remediation and deprecation with publishers. This adds pipeline work. |
| AC-D04 | AC-R04, AC-R05 | Measure coverage, staleness and cost, name who pays for a shared catalogue, and review changes. Metrics and cost model TBD. |
| AC-D05 | AC-R01, AC-R03 | Synchronise where a supported source already holds the records. Register the rest manually or from a pipeline. Synchronisation reduces stale records but needs an identity with access to the source. |
| AC-D06 | AC-R02 | Require a publication review for every API and MCP server. It slows onboarding. A listing can otherwise look like an endorsement. |

#### Access settings for AC-D02

| Who | Role | Notes |
| --- | --- | --- |
| Consumers | `Azure API Center Data Reader` | Read-only data plane access. Assign it to a group, scoped to the API center. |
| Operators who only inspect | `Azure API Center Service Reader` | Read-only access to the service. |
| Administrators and registration pipelines | `Azure API Center Service Contributor` | Manages the service. Keep this group small. A narrower role for registration is unverified. |

Role definitions are in the
[built-in roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/integration).
Also check these exposure paths in the
[portal settings](https://learn.microsoft.com/en-us/azure/api-center/set-up-api-center-portal):

- With anonymous access, anyone can view the APIs without signing in.
- The portal home page is publicly reachable by default, even with sign-in
  configured. Users must sign in to see APIs.
- By default, all APIs are visible to users with access. Visibility filters use
  built-in API properties and apply to all users. Do not rely on them to hide an
  API from only some users.
- The portal has a test console for APIs and
  [MCP tools](https://learn.microsoft.com/en-us/azure/api-center/register-discover-mcp-server).
  Review who can run it, and configure
  [access policies](https://learn.microsoft.com/en-us/azure/api-center/authorize-api-access).
- API Center exposes an MCP registry endpoint for tools to discover MCP servers.
  Review its access before you publish servers. Its authentication behaviour is
  unverified.

Do not put secrets, key material or private endpoint details in metadata,
definitions or examples. Scan them before publication. Store API keys and client
secrets for the test console in Azure Key Vault.

#### Registration method for AC-D05

| Method | Choose it when | What to know |
| --- | --- | --- |
| Manual, command line or pipeline | No supported source holds the record | The publisher keeps it current. |
| [API Management synchronisation](https://learn.microsoft.com/en-us/azure/api-center/synchronize-api-management-apis) | The API or MCP server is already in API Management | One-way into API Center. Changes usually arrive within minutes but can take up to 24 hours. |
| [Git repository synchronisation](https://learn.microsoft.com/en-us/azure/api-center/synchronize-assets-git) | MCP servers, agents or skills are kept in Git | A private repository needs a personal access token stored in Key Vault. |

Amazon API Gateway is also a documented source. For API Management, the API
center's managed identity needs the API Management Service Reader role on that
instance. The instance must be in the same Microsoft Entra directory. The
instance supplies each synchronised API's title, description and type. You
cannot delete a synchronised API while the integration exists.

Choose whether to include API definitions when setting up synchronisation.
For a catalogue that should expose metadata only, leave definitions out and
verify that a reader can find the test API without retrieving its definition.
If definitions are required, review the contents before enabling the option
and verify the expected version appears after synchronisation.

For a private Git repository, the managed identity needs the Key Vault Secrets
User role. The token is a static credential. GR-002 allows it only as a
documented and approved fallback. Hold it in an approved secret store, with
least privilege, restricted access, rotation and monitoring.

For shared or isolated catalogues, note a conflict. One Microsoft page says only
[one API center can link to an API Management instance](https://learn.microsoft.com/en-us/azure/api-management/tutorials/link-api-center).
The [reliability page](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-center)
says several can synchronise from the same instance. Test this before you
depend on it.

#### Publication review for AC-D06

Registration alone makes an entry visible by default to users with access
([portal settings](https://learn.microsoft.com/en-us/azure/api-center/set-up-api-center-portal)).
This is a repository recommendation. Complete this review and the AC-D01 check:

- for manual or pipeline registration, before catalogue entry
- for synchronised sources, at the source before the integration brings the
  record in, unless a tested visibility filter holds it back until both pass.

In the review, record:

- where it came from and who owns its endpoint or package
- how it authenticates and what its tools or operations can do
- how its metadata is classified
- who approved it
- how to remove it, and who can do that quickly if it is compromised.

#### Alternative

Keep an existing inventory or manual process if it meets the same checks.
Compare completeness, integration, operating cost and control coverage. A
consequential choice of inventory system needs owner review and an assessment of
whether to write a decision record. No API Center [decision record](../../standards/decisions/README.md) or pattern
exists.

### Enterprise integration and security

| Supplier | Supplies |
| --- | --- |
| Landing zone and governance owners | Placement, policy and cost allocation |
| Identity owner | Access lifecycle |
| Network owner | Routes and DNS |
| Monitoring owner | Alerting and retention |
| API owners | Metadata, and keeping it current |

These are assumptions, not agreements.

Metadata, API definitions and administrator privileges cross publisher,
catalogue and consumer trust boundaries. The risks are:

- exposure of sensitive metadata or secrets, including through anonymous access
- unauthorised edits and stale records
- a malicious or compromised API or MCP server entry that a person or agent then
  connects to
- misuse of the test console or a stored credential.

Apply AC-D01, AC-D02, AC-D03 and AC-D06. Security and governance owners must
produce a threat model, test read and write access and review residual risk.
Acceptance is missing.

Azure records management operations in the
[activity log](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log)
and keeps them for 90 days. Export it if you need longer retention. It does not
typically record reads, and it is not an authentication audit log. Which API
Center resource logs exist is unverified.

All API Center data is encrypted at rest and stored in the region you choose
([FAQ](https://learn.microsoft.com/en-us/azure/api-center/frequently-asked-questions)).
Private endpoint support and TLS settings are unverified.

## Well-Architected assessment

This is a platform view, not a certification. Microsoft's
[API Management service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-api-management)
does not cover API Center, and no API Center service guide was found.

| Pillar | Response and trade-off |
| --- | --- |
| Reliability | AC-R03 and AC-D03. See below. Exercise stale-record handling. Recovery targets TBD. |
| Security | AC-R02, AC-D02 and AC-D06. Test who can see and who can administer. Tighter access can make the catalogue harder to use. |
| Cost Optimization | AC-R04 and AC-D04. See cost drivers below. Amounts and budget are your inputs. |
| Operational Excellence | AC-R05 and AC-D03. Review catalogue freshness, changes and publisher hand-offs. Runbooks missing. |
| Performance Efficiency | AC-R01 and AC-R04. Compare expected inventory size and request rate with the plan limits. Test discovery and ingestion at the expected inventory size. Honour `Retry-After` when throttled. Targets TBD. |

### Reliability facts

From [reliability in API Center](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-center):

- Both plans are zone redundant by default. You configure nothing.
- API Center is a single-region service. It has no automatic cross-region
  replication or failover.
- You cannot restore from Microsoft's own backups.
- Your own content backup uses `apiops apic` commands, which are in **preview**.
- A restore does not create the API center. A new one is Free by default, so
  check the plan.
- [Backups exclude](https://learn.microsoft.com/en-us/azure/api-center/backup-restore)
  secret values, the service resource, its managed identity and role
  assignments, and derived data. They exclude synchronised APIs by default.
- Applications and agents that use the catalogue while running can be affected
  by an outage.

To rebuild after loss: try undelete within 30 days. Otherwise create a new API
center, restore from version control, then restore access and integrations. Test
this, and record how long it took and how old the data was.

### Cost drivers

- The plan. If you link an API Management instance in the Standard, Standard v2,
  Premium or Premium v2 tier, Standard costs no extra. The benefit lasts while at
  least one eligible instance stays linked
  ([overview](https://learn.microsoft.com/en-us/azure/api-center/overview)).
- The number of API centers. Extra ones for isolation or recovery incur their
  normal charges.
- Dependencies such as backup storage, Key Vault, log retention and pipelines.
- Publisher and operator effort.

API Center prices are unverified.

## Operations, deployment and guardrails

1. Onboard each API with publisher, ownership, interface and classification.
2. Review freshness and access routinely. Your organisation sets the cadence.
3. Tell consumers about schema and catalogue changes. Test compatibility and
   prepare a rollback or migration. Rollback capability is unverified.
4. Time-limit each exception. Record its risk, compensating controls, approver and
   review date.
5. At offboarding, remove access and agree record retention or disposal.

Operational and support agreements, including upstream and provider escalation,
are missing.

**No automated control exists for API Center in this repository.** There is no
API Center Checkov check, OPA policy or test, or Azure Policy definition. Check
the guardrails below by hand.

| Trace | What to check |
| --- | --- |
| AC-R01 to AC-R05 | No pattern document, API Center component, deployable root, version, backend owner or test result exists. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding. Engineering must confirm implementation and evidence. |
| AC-R02, [GR-001 network isolation](../../standards/all-resources/GR-001-network-isolation.md) | Private endpoint support is unverified. If public access remains, record the GR-001 exception. Network and policy owners test paths and exceptions. |
| AC-R02, [GR-002 encryption and TLS](../../standards/all-resources/GR-002-encryption-and-tls.md) | Security and policy owners check data protection, identity, TLS and secret storage on each interface. Where managed identity is not supported, document the approved fallback. |
| AC-R04, AC-R05, [GR-003 FinOps tags](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Apply the tags. Governance and policy owners check the effective values. Where a resource cannot be tagged, record how its cost is attributed. |

## Promotion gates and open items

These gates are recommended. Their owners have not agreed them.

| Gate | Reviewers |
| --- | --- |
| Scope and contract | Platform owner |
| Architecture approval | Architecture, security and operations |
| Deployable review of versioned implementation, controls, tests and handover | Engineering, security and operations |

All decisions and dated evidence are missing. Environment authorisation and live
verification are separate. Approval is not deployment.

| Item | Gap and action | Owner and status |
| --- | --- | --- |
| AC-O01 | Agree inventory scope, coverage, owners, interfaces and recovery targets. | Governance and API owners. Open. |
| AC-O02 | Test MCP metadata fit. Verify private networking, TLS, resource logs, registry endpoint access and pricing. | Evidence verifier through the repository owner. Open. |
| AC-O03 | Complete the threat model, implementation, guardrail tests and operational acceptance. | Security, engineering and operations. Open. |
| AC-O04 | Agree consequential decisions, exceptions, diagram and authoritative revisions. | Repository and platform owners. Open. |
