---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Microsoft Entra External ID platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; security domain
with governance and management dependencies; owner and independent review
unverified. It covers identity for people outside the organisation. Workforce
identity and Azure access are in
[platform identity and access](platform-identity-access.md). It does not design
an application or its authorisation.

External ID has two
[tenant configurations](https://learn.microsoft.com/en-us/entra/external-id/external-identities-overview)
(EID-SRC-001):

- **External tenant:** customer identity and access management (CIAM) for apps
  published to consumers or business customers. The directory is separate from
  employees. Single sign-on to Microsoft 365 and other Microsoft SaaS apps is
  not supported.
- **Workforce tenant:** B2B collaboration, where partners are guest users in the
  same directory as employees.

Recommended split of responsibility: the identity platform owner runs the
tenant, user flows, shared policy and monitoring; each application owner owns
registration inputs, authorisation, sessions and tokens. Tenant location,
audience, privacy obligations, availability targets and approvals are inputs
for the adopting organisation.

## Azure AD B2C

Microsoft states that Azure AD B2C has not been
[available for new customers to buy since 1 May 2025](https://learn.microsoft.com/en-us/azure/active-directory-b2c/faq#azure-ad-b2c-end-of-sale)
(EID-SRC-002). Existing customers can continue to use it, Microsoft says it
will support it until at least May 2030. The P2 tier has been retired in Azure
AD B2C tenants. External ID is the
[next-generation CIAM service](https://learn.microsoft.com/en-us/entra/external-id/customers/overview-customers-ciam),
where new features are built (EID-SRC-003). The same page gave
31 August 2026 as the retirement date for External ID User Insights dashboards;
do not plan on them.

What this means:

- **New designs:** use External ID. Do not plan on Azure AD B2C.
- **Existing B2C estates:** plan a
  [migration](https://learn.microsoft.com/en-us/entra/external-id/customers/plan-your-migration-from-b2c-to-external-id)
  (EID-SRC-004). It changes every application, not only the tenant. Custom
  policy logic must be rebuilt with custom authentication extensions, with no
  guaranteed one-to-one match. Age gating is not currently supported.
- Microsoft recommends the standard migration for most tenants. High Scale
  Compatibility mode, for tenants of about 5 million or more directory objects,
  currently omits capabilities including social identity providers and
  passkeys.

## Topology, flows and decisions

**Diagram placeholder:** customer or partner, application, authentication
interface, tenant, identity providers, extension APIs, billing subscription and
monitoring. No figure exists. Trust boundaries sit between the internet and
sign-in endpoints, the tenant and external identity providers, user flows and
extension APIs, and the application and its tokens.

| ID | Recommended choice and trade-off; adopter decides |
| --- | --- |
| EID-D1 | External tenant for customer apps; workforce B2B collaboration for partners who need organisational resources. A separate tenant isolates customers but adds a directory to operate. |
| EID-D2 | Start with Microsoft-hosted sign-in. [Embedded native or Bring Your Own UX](https://learn.microsoft.com/en-us/entra/external-id/customers/concept-choose-authentication-approach) gives more control, but your team then maintains screens or a website. Bring Your Own UX and Native Authentication API V2 are in preview (EID-SRC-005). |
| EID-D3 | Choose the tenant country or region before creation; it [cannot be changed later](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-create-external-tenant-portal). The Go-Local data residency add-on is offered for Australia and Japan at extra cost (EID-SRC-006, EID-SRC-007). |
| EID-D4 | Require multifactor authentication, prefer passkeys where the chosen approach supports them, and add a web application firewall on a custom domain and sign-up fraud protection according to risk. More friction and integrations are the trade-off. |
| EID-D5 | Send sign-in and audit logs to Azure Monitor, and assign alert owners. Azure Monitor for external tenants and sign-up logs are in **preview** (EID-SRC-009). Until that is acceptable, review logs in the tenant and agree who does it and how often; retention and export there are unverified. |

Microsoft's
[security guidance for external tenants](https://learn.microsoft.com/en-us/entra/external-id/customers/concept-security-customers)
(EID-SRC-008) lists multifactor authentication and passkeys as first priority,
then Conditional Access, web application firewall, fraud protection and
monitoring. **ID Protection is not supported in external tenants.** Check each
method against the
[feature support matrix](https://learn.microsoft.com/en-us/entra/external-id/customers/concept-supported-features-customers)
(EID-SRC-009), because support differs by authentication approach and version.

## Limits and cost

[Published external tenant limits](https://learn.microsoft.com/en-us/entra/external-id/customers/reference-service-limits)
(EID-SRC-010) include:

- 200 requests per second per tenant and 20 per second per IP address.
- A default of 300,000 objects (users and applications), raised through support.
- 50 custom authentication extension requests per second across the tenant,
  with a 2,000 ms timeout and one retry.

One sign-in consumes several requests, so model peak load against these limits.
Users behind a shared proxy or address translation may meet the per-address
limit; this is a design inference to test.

[Billing](https://learn.microsoft.com/en-us/entra/external-id/external-identities-pricing)
is by monthly active users, with add-ons such as SMS, machine-to-machine
authentication and Go-Local (EID-SRC-007). An external tenant must be linked to
an Azure subscription owned by a workforce tenant. Check current prices and
free allowances before estimating.

## Threats, WAF and operations

EID-T1: credential stuffing, bot sign-up or account takeover (EID-D4); security
owner tests blocked and allowed journeys. EID-T2: an extension API outage or
slow response disrupts sign-in (assumed from the timeout; test failure
behaviour). EID-T3: SMS abuse increases cost (EID-D4). Formal threat model,
test results and residual-risk acceptance are absent.

Reliability: test provider and extension failure. Security: separate
administrator access from customer accounts and use least-privilege roles. Cost
Optimization: forecast active users and add-ons. Operational Excellence: keep
configuration changes reviewed and recoverable; runbooks are missing.
Performance Efficiency: load test within the request limits.

Onboard each app with registration, redirect address, journey and denial tests.
Review identity providers, secrets and certificates, and guest access. On
retirement, remove registrations and apply authorised data retention.

## Infrastructure as code

No Azure Verified Module resource module for External ID was found in the
[Terraform resource module index](https://github.com/Azure/Azure-Verified-Modules/blob/main/docs/static/module-indexes/TerraformResourceModules.csv),
checked 2026-12-08. This repository has no Terraform, pattern or guardrail for
it. Terraform provider support for tenant creation and user flows is
unverified; Microsoft Graph is the documented automation interface for most
External ID features (EID-SRC-001).

## Sources and open items

EID-SRC-001 to EID-SRC-010 are the Microsoft Learn links above, opened and
checked 2026-12-08. Regional availability, service level agreement, backup and
recovery of tenant configuration, and B2B collaboration configuration detail
were not checked and remain **unverified**.

EID-OPEN-001: privacy and identity owners confirm data location and retention.
EID-OPEN-002: application and security owners confirm journeys, methods and
load against current limits. EID-OPEN-003: engineering establishes deployment,
monitoring and recovery. All open.
