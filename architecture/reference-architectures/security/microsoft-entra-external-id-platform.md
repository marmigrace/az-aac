---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Microsoft Entra External ID platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Guidance, 0.1 |
| Domain | Security, with dependencies on networking, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

## Business need and platform outcome

This document helps you set up Microsoft Entra External ID, a shared sign-in
service for people outside your organisation, such as customers. It is for the
team that runs identity for application teams. It is guidance, not a deployed or
approved design.

- **Decide first:** the [tenant type](#applicability-and-boundaries), the
  country or region, the [sign-in approach and methods](#sign-in-experience),
  and whether you need a [custom domain](#custom-domain-and-web-application-firewall).
  A tenant is a separate Microsoft Entra directory.
- **Then do:** read [the warnings](#read-before-designing), then follow the
  [first tenant path](#first-tenant-path) in non-production.

The business case, baseline, user population, funding and approval evidence have
not been supplied.

## Applicability and boundaries

Use it for customer and business customer identity. Workforce identity and Azure
access are in [platform identity and access](platform-identity-access.md). This
design does not cover an application or its authorisation.

**Partner designs (B2B guests) are out of scope for now.** B2B (business to
business) collaboration invites partners into your own directory as guests. For
partners, start with Microsoft's
[B2B collaboration overview](https://learn.microsoft.com/entra/external-id/what-is-b2b) and ask your identity
architect.

External ID has two
[tenant configurations](https://learn.microsoft.com/entra/external-id/external-identities-overview)
(EID-SRC-001):

- **External tenant:** only for apps published to consumers or business
  customers. Single sign-on to Microsoft 365 and other Microsoft SaaS apps is
  not supported.
- **Workforce tenant:** B2B collaboration, where business guests are user
  objects in the same directory as employees. This variant is **not ready for
  use** from this document until EID-OPEN-006 closes. Only its minimum controls
  are listed (EID-RISK-008). It has no topology, cost or monitoring design.

### Terms

| Term | Meaning |
| --- | --- |
| User flow | The tenant setting that defines how people sign up and sign in, and what they are asked for. |
| Custom authentication extension | A call from a sign-in flow to your own REST API. |
| MFA and Conditional Access | Multifactor authentication asks for a second proof. Conditional Access is the policy that requires it. |
| OTP, TOTP, SMS | One-time passcode, time-based one-time passcode from an authenticator app, and text message. |
| Passkey | A phishing-resistant FIDO2 sign-in using a face, fingerprint, PIN or security key. |
| Public client and PKCE | A public client, such as a mobile or browser app, cannot keep a secret. Proof Key for Code Exchange (PKCE) protects its sign-in code. |
| Cross-tenant access | Settings that control collaboration with other Microsoft Entra organisations. |
| ID Protection | The Microsoft Entra service that detects risky sign-ins. |
| High Scale Compatibility mode | A migration mode for very large Azure AD B2C tenants. |
| WAF | Web application firewall. |
| RPO, RTO, SLO, SLA | Recovery point objective, recovery time objective, service level objective and service level agreement. |

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Application teams integrate sign-up and sign-in. Protocols and approaches offered are TBD. | Platform and application roles recommended. |
| Variants and prerequisites | Inputs: audience, tenant country or region, privacy obligations, billing subscription, authentication methods and peak load. | Adopting organisation. Agreement unverified. |
| Expectations | Availability, support hours, capacity, RPO, RTO, retention and cost targets are inputs. | Service and business owners to agree. No SLO evidence. |
| Responsibilities | Identity platform owner: tenant, user flows, shared policy and monitoring. Application owner: registration inputs, authorisation, sessions and tokens. | Responsibility agreement unverified. |

## Read before designing

- **Country or region is permanent.** The tenant country or region
  [cannot be changed after creation](https://learn.microsoft.com/entra/external-id/customers/how-to-create-external-tenant-portal)
  (EID-SRC-006).
- **Hard deletion is permanent.** A hard-deleted object
  [cannot be recovered](https://learn.microsoft.com/entra/architecture/recoverability-overview)
  and must be re-created and reconfigured (EID-SRC-011). Deleted users stay
  restorable for [30 days](https://learn.microsoft.com/entra/fundamentals/users-restore)
  (EID-SRC-012).
- **No Entra Backup and Recovery.** It
  [does not support External ID or Azure AD B2C tenants](https://learn.microsoft.com/entra/backup/backup-difference-report-recovery-model)
  (EID-SRC-013). A way to back up or export tenant configuration is unverified.
- **A lapsed subscription can lock users out.** If the linked subscription
  expires or is cancelled,
  [users can no longer authenticate by SMS](https://learn.microsoft.com/entra/external-id/customers/concept-multifactor-authentication-customers).
  Your MFA policy may then block them from signing in. Offer a second factor
  other than SMS where possible. The effect of a disabled or spending-capped
  subscription is unverified. So is the effect on sign-in methods other than
  SMS. Protect the subscription from cancellation and exclude it from routine
  decommissioning.
- **Billing subscription is constrained.** The tenant cannot move to a
  [subscription in a different workforce tenant](https://learn.microsoft.com/entra/external-id/external-identities-pricing)
  (EID-SRC-007).
- **Customer accounts may not be recoverable.** After bulk change or hard
  deletion, rebuilding configuration does not bring back users or credentials.
  No independent backup is verified. See EID-D10.
- **Azure AD B2C is not an option for new customers.** See
  [Azure AD B2C](#azure-ad-b2c).

## Azure AD B2C

Azure AD B2C is
[no longer sold to new customers from 1 May 2025](https://learn.microsoft.com/azure/active-directory-b2c/faq)
(EID-SRC-002). Existing customers can continue to use it, and Microsoft will
support it until at least May 2030. Azure AD External Identities P2 is retired
in B2C tenants. External ID User Insights dashboards and their beta Graph
endpoints were
[due to retire on 31 August 2026](https://learn.microsoft.com/entra/external-id/customers/overview-customers-ciam)
(EID-SRC-003). Do not plan on them.

- **New designs:** use External ID.
- **Existing B2C estates:** plan a
  [migration](https://learn.microsoft.com/entra/external-id/customers/plan-your-migration-from-b2c-to-external-id)
  (EID-SRC-004). It needs changes to every application. Custom policy logic
  must be rebuilt with custom authentication extensions, and one-to-one parity
  is not guaranteed. Age gating is not currently supported.
- High Scale Compatibility mode targets
  [B2C tenants with over 5 million directory objects](https://learn.microsoft.com/entra/external-id/customers/plan-your-migration-from-b2c-to-external-id).
  Microsoft must
  [allowlist the tenant first, and only Microsoft support can reverse the mode](https://learn.microsoft.com/entra/external-id/customers/enable-external-id-high-scale-compatibility-mode).
  Its listed gaps include social identity providers, passkeys, age gating, the
  admin portal experience and Conditional Access. Check them against this
  design, which relies on Conditional Access, before you enable it.

## First tenant path

Do this in a non-production tenant first (EID-D9). Repeat it for production only
after the tests pass. This path has not been run for this repository.

1. **Decide** the country or region (EID-D3), the billing subscription, the
   sign-in approach (EID-D2), sign-in methods (EID-D4) and the custom domain
   (EID-D8).
2. [Create the external tenant](https://learn.microsoft.com/entra/external-id/customers/how-to-create-external-tenant-portal).
   You need an Azure subscription and at least the Tenant Creator role on it or
   on a resource group in it. If this is your first external tenant, you can
   instead create a 30-day trial, which needs no subscription but has
   [lower limits](https://learn.microsoft.com/entra/external-id/customers/reference-service-limits).
   It worked when you can switch to the new tenant and see its tenant ID.
3. [Check the subscription link](https://learn.microsoft.com/entra/external-id/external-identities-pricing).
   It worked when the Billing section of the tenant home page shows the
   subscription ID.
4. Protect administrator accounts and set up
   [emergency access accounts](https://learn.microsoft.com/entra/external-id/customers/how-to-manage-admin-accounts).
   Adding an admin account and assigning its roles needs at least the Privileged
   Role Administrator role.
5. [Register the application](https://learn.microsoft.com/entra/external-id/customers/how-to-register-ciam-app),
   with at least the Application Developer role. Add a redirect URI to the app
   registration, which step 9 needs. Then, as an administrator,
   select **API permissions** > **Grant admin consent for** your tenant.
   Customer users cannot consent to permissions themselves. The page does not
   state the role needed to consent, so do not assume Application Developer is
   enough. It worked when the app has an Application (client) ID and a redirect
   URI, and the permission status shows **Granted for** your tenant.
6. [Create a sign-up and sign-in user flow](https://learn.microsoft.com/entra/external-id/customers/how-to-user-flow-sign-up-sign-in-customers),
   then
   [add the application to it](https://learn.microsoft.com/entra/external-id/customers/how-to-user-flow-add-application).
   An application can have only one user flow. The role for these two steps is
   not stated on those pages.
7. [Require MFA](https://learn.microsoft.com/entra/external-id/customers/how-to-multifactor-authentication-customers)
   with a Conditional Access policy, with at least the Security Administrator
   role. Then, under **Entra ID** > **Authentication methods**, enable the
   second factors chosen in step 1. Email OTP and SMS need at least Security
   Administrator. TOTP needs at least Authentication Policy Administrator.
   Passkeys have their
   [own setup](https://learn.microsoft.com/entra/external-id/customers/how-to-sign-in-with-passkey),
   which also needs at least Authentication Policy Administrator.
8. Where chosen, [set up the custom domain](https://learn.microsoft.com/entra/external-id/customers/how-to-custom-url-domain).
   Adding the custom domain name to the tenant needs at least the Domain Name
   Administrator role. Do not block the default domain yet.
9. [Run the user flow](https://learn.microsoft.com/entra/external-id/customers/how-to-test-user-flows).
   This needs a redirect URI and does not support SAML apps. It worked when a
   test user can sign up and sign in, and sign-in without a second factor is
   denied.
10. Set up monitoring (EID-D5), then work through the
    [validation checklist](#validation-checklist).

## Requirements and traceability

EID-REQ-001 to EID-REQ-006 are **design requirements**, derived from the
capability listed in the
[resource coverage register](../../resource-coverage.yaml) and repository
guidance. They are subject to owner agreement.

| ID | Requirement | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| EID-REQ-001 | Separate customer and partner identity by need. | EID-D1, EID-D2, EID-D9, EID-RISK-008. | Journey tests not run. Identity and application owners. |
| EID-REQ-002 | Meet data location and privacy obligations. | EID-D3, EID-RISK-004. | Location and retention agreement unverified. Privacy owner. |
| EID-REQ-003 | Protect sign-up, sign-in and administration. | EID-D4, EID-D8, EID-D11, EID-T1, EID-T3, EID-RISK-005, EID-RISK-007. | Allowed and blocked journey tests not run. Security. |
| EID-REQ-004 | Keep sign-in available and recoverable to agreed objectives. | EID-D6, EID-D10, EID-T2, EID-RISK-006, EID-RISK-009. | Failure and recovery tests absent. Service owner. |
| EID-REQ-005 | Plan capacity and cost. | EID-D7. | Load model and budget unverified. Platform and finance. |
| EID-REQ-006 | Define monitoring, lifecycle and control evidence. | EID-D5, operating model. | Runbooks, alerts and controls absent. Operations and engineering. |

## Platform architecture

### Topology and flows

**External ID external tenant, logical view.** Maturity: guidance, not
deployed. Version 0.1, 2026-12-08, owner unverified.
[Source](../../diagrams/entra-external-id-logical.mmd). No render has been
visually inspected.

```mermaid
flowchart LR
  customer["External: customer or business customer"]
  app["External: application client"]
  api["External: protected API; validates access and account permissions"]
  admins["External: identity administrators"]
  proxy["Optional: custom domain reverse proxy"]
  subgraph tenant["Trust boundary: external tenant"]
    signin["Not in code: sign-up and sign-in flows"]
    directory["Not in code: customer directory"]
  end
  extension["Optional: publicly accessible extension API"]
  idp["Optional: external identity provider"]
  subgraph workforce["Trust boundary: workforce tenant subscription"]
    billing["External: linked billing subscription"]
    monitor["Optional, preview: Azure Monitor and Log Analytics"]
  end
  customer -->|"use"| app
  app -->|"request sign-in"| signin
  signin -->|"issue tokens via sign-in flow"| app
  app -->|"access token and request"| api
  customer -->|"authenticate, default domain"| signin
  customer -.->|"authenticate, custom domain"| proxy
  proxy -.->|"forward"| signin
  admins -->|"manage"| signin
  signin -->|"read and write accounts"| directory
  signin -.->|"call during flow"| extension
  signin -.->|"federate sign-in"| idp
  tenant -->|"billed through"| billing
  tenant -.->|"send logs"| monitor
  classDef notincode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class signin,directory notincode
  class customer,app,api,admins,proxy,extension,idp,billing,monitor external
```

Text view: a customer uses an application, which sends them to sign up or sign
in at the external tenant. They reach it on the default domain or through a
custom domain proxy. The application presents an access token to its API, which
checks the caller and account permissions. A flow may call a public extension
API or use an external identity provider. The tenant is billed through a workforce tenant subscription,
which can also receive logs. Workforce B2B collaboration is not shown.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| External tenant | Customer directory and flows. EID-REQ-001/002. | Must be linked to a [subscription owned by a workforce tenant](https://learn.microsoft.com/entra/external-id/external-identities-pricing). | Identity platform. Configuration evidence missing. |
| Application | Registration, tokens and authorisation. EID-REQ-001/003. | [Certificates are preferred over client secrets](https://learn.microsoft.com/entra/external-id/customers/concept-security-customers) (EID-SRC-008). | Application owner. Unverified. |
| Custom domain proxy | Branded sign-in address. EID-REQ-003. | A [reverse proxy such as Azure Front Door](https://learn.microsoft.com/entra/external-id/customers/enable-external-id-high-scale-compatibility-mode) (EID-SRC-014). | Network and identity. Unverified. |
| Extension API | Custom logic in flows. EID-REQ-004. | The REST API [must be publicly accessible](https://learn.microsoft.com/entra/identity-platform/custom-extension-overview) (EID-SRC-015). | API owner. Unverified. |
| External identity provider (optional) | Sign-in with a [social account or federation](https://learn.microsoft.com/entra/external-id/customers/concept-authentication-methods-customers). EID-REQ-001. | If it fails or its secret expires, expect its users to be unable to sign in (inference). | Identity platform (recommended). Alert on secret expiry. Unverified. |
| Monitoring | Sign-in and audit signals. EID-REQ-006. | Configured through the workforce tenant subscription. | Operations. Unverified. |

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies the billing subscription and resource placement. | Subscription choice unverified. |
| Identity | Identity team provides administrator accounts and roles, kept apart from customer accounts. | Roles, reviews and emergency access unverified. |
| Networking | Network team provides domain, certificate and proxy where used. | Private connectivity to sign-in endpoints unverified. |
| Governance | Privacy and governance set retention, location and exception rules. | Obligations are inputs. None supplied. |
| Monitoring | Monitoring team provides the workspace and alert routing. | Retention, access and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements,
except where a linked page states product behaviour.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| EID-D1 | EID-REQ-001 | External tenant for customer apps. Workforce B2B collaboration for partners who need organisational resources. A separate tenant isolates customers but adds a directory to operate. | Recommended. Identity architect. |
| EID-D2 | EID-REQ-001 | Start with Microsoft-hosted sign-in. Embedded or custom experiences give more control and more to maintain, and support fewer [methods](#sign-in-experience). | Recommended. Application and identity owners. |
| EID-D3 | EID-REQ-002 | Agree the tenant country or region before creation. | Recommended. Privacy and identity owners. |
| EID-D4 | EID-REQ-003 | Require MFA for all users and administrators through Conditional Access. Offer passkeys only where the sign-in approach and first factor support them. Any user journey without MFA needs a recorded risk acceptance naming the data and actions exposed. Add sign-up fraud and bot protection. More friction and cost. Check [methods](#sign-in-experience) and [protection](#sign-in-protection). | Recommended. Security. |
| EID-D5 | EID-REQ-006 | Keep logs durably. Export to Azure Monitor where preview use is acceptable. Otherwise assess a scheduled pull through Microsoft Graph into the organisation's log store (support for external tenant logs unverified). Or record an explicit risk acceptance of short tenant retention with no later investigation history. Plan on seven days (EID-OPEN-009). The destination region must meet EID-REQ-002. | Recommended. Operations and security. |
| EID-D6 | EID-REQ-004 | Keep extensions few, fast and monitored. Where a proxy is used, monitor its health and certificate expiry and keep a tested rollback for its changes. Keep tenant configuration as reviewed code or records, and test rebuilding it. | Recommended. Platform, network and API owners. |
| EID-D7 | EID-REQ-005 | Model peak requests, SMS volume and monthly active users against limits before onboarding. | Recommended. Platform and finance. |
| EID-D8 | EID-REQ-003 | Decide on a custom domain and proxy before applications integrate. It is required for passkey registration, Bring Your Own UX and browser apps on Native Authentication API V2. It gives branding and a control point, and adds a component in the sign-in path with its own cost. The effect of a later change on issuer and redirect settings is unverified. | Recommended. Identity and network. |
| EID-D9 | EID-REQ-001, 005 | Use a separate non-production external tenant, and promote reviewed configuration to production through code or records (tooling unverified). Applications share one production tenant unless data location, isolation, limits, administration or blast radius justify their own. More tenants add operation and billing work. | Recommended. Identity architect. |
| EID-D10 | EID-REQ-004 | Decide whether to keep an independent export of accounts and needed attributes, protected as personal data. No supported export or credential backup is verified. Plan how users re-register and how applications re-link them. Use an application-held identifier, because re-created accounts may get new directory identifiers (inference). The residual risk needs the adopter's acceptance. | Recommended. Service, privacy and application owners. |
| EID-D11 | EID-REQ-003 | No secrets in public clients. Use PKCE and exact redirect addresses. Prefer certificates. Keep any client or identity provider secret and private keys in Key Vault, with rotation and expiry alerts (GR-002). | Recommended. Application and security owners. |
| EID-D12 | EID-REQ-003, 006 | Give each automation (log pull, configuration promotion, account export) its own application identity with the minimum Microsoft Graph permissions. Use certificate credentials. [Managed identities and workload identities are not available](https://learn.microsoft.com/entra/architecture/deployment-external-operations) in External ID. Never share an identity between production and non-production. Monitor consent and credential changes. | Recommended. Identity and security. |

### Sign-in experience

Pick an
[approach](https://learn.microsoft.com/entra/external-id/customers/concept-choose-authentication-approach)
for each application. All three use user flows and policies in the tenant.

| Approach | Where sign-in screens run | Status | Pick when |
| --- | --- | --- | --- |
| Microsoft-hosted | Microsoft pages, by browser redirect | Not labelled preview | You want Microsoft to host and maintain the pages. Start here. |
| Embedded native | Screens inside your app | API V1 generally available, V2 preview | Sign-in must be part of the app and your team can handle credentials and state. |
| Bring Your Own UX (BYO UX) | A separate website you host | Preview | Several apps need one custom sign-in site with its own releases. |

Bring Your Own UX and Native Authentication API V2 are
[in preview](https://learn.microsoft.com/entra/external-id/customers/concept-choose-authentication-approach)
(EID-SRC-005). Browser apps on API V2 need a
[verified custom domain](https://learn.microsoft.com/entra/external-id/customers/concept-custom-url-domain)
and a cross-origin (CORS) proxy or edge policy. BYO UX also needs the custom
domain. Check each method against the chosen approach in the
[feature support list](https://learn.microsoft.com/entra/external-id/customers/concept-supported-features-customers)
(EID-SRC-009). Social and federated identity providers are supported only with
Microsoft-hosted sign-in.

First factors include email with password, username with password, email OTP and
[external identity providers](https://learn.microsoft.com/entra/external-id/customers/concept-authentication-methods-customers).
Username sign-in is
[in preview](https://learn.microsoft.com/entra/external-id/customers/concept-supported-features-customers).
With Microsoft-hosted sign-in, the first factor limits the
[second factor](https://learn.microsoft.com/entra/external-id/customers/concept-multifactor-authentication-customers):

| First factor | Email OTP | SMS (charged per event) | TOTP | Passkey |
| --- | --- | --- | --- | --- |
| Email or username with password | Yes, see note | Yes | Yes | Yes |
| External identity provider | Yes | Yes | Yes | No |
| Email OTP | No | Yes | Yes | No |

- Note: using email OTP as the second factor needs the local account method set
  to email with password. Confirm this for username accounts.
- With the Native Authentication API or BYO UX, the only second factors are
  email and SMS. Email OTP cannot be both factors.
- Only email or username with password accounts can register a passkey.
  Registration needs a custom URL domain, and the user must complete MFA first.
- The page says TOTP becomes generally available at the end of November 2026,
  with rollout finishing in early December 2026. Confirm it in your tenant.
- SMS cannot be a first factor.

### Machine-to-machine access

External ID client-credentials access uses the M2M Premium add-on. It is not
included merely by configuring customer sign-in. A backend can authenticate
with a certificate or client secret (EID-SRC-003). Confirm the add-on entitlement,
per-client credential lifecycle and cost before offering this variant. Grant
only the app roles needed by that backend and test that app-only tokens cannot
access user-only operations.

### Location

Data is held in
[two or more Azure regions per geo-location](https://learn.microsoft.com/entra/fundamentals/data-residency)
(EID-SRC-016). The Go-Local add-on is
[available only in Australia and Japan](https://learn.microsoft.com/entra/external-id/external-identities-pricing).

Do not assume all data stays in the chosen geography. Microsoft says external
tenant
[data locations may differ from those on its Entra residency page](https://learn.microsoft.com/entra/fundamentals/data-residency).
The same page lists MFA data, including user principal names and SMS challenges,
as stored in North America, the tenant's geo-location, or both. The privacy owner
must verify this, including whether Go-Local changes it, before tenant creation.

### Custom domain and web application firewall

A custom domain puts a reverse proxy in the sign-in path.

**This optional variant is blocked for production adoption.** The identity and network owners must first verify supported header sanitisation and support-assisted recovery.
Keep the hosted default-domain variant until those checks and the flow tests below pass.
Do not block the default domain or depend on IP-based Conditional Access before then.

- **Client IP trust is unresolved.** The [External ID custom-domain guidance](https://learn.microsoft.com/entra/external-id/customers/concept-custom-url-domain) documents use of the originator's `x-forwarded-for` value for Conditional Access. Front Door [appends the client socket IP to an existing XFF value](https://learn.microsoft.com/azure/frontdoor/front-door-http-headers-protocol). Its [ordinary header actions cannot modify XFF](https://learn.microsoft.com/azure/frontdoor/front-door-rules-engine-actions?pivots=front-door-standard-premium). Do not prescribe a normal rule to remove or overwrite it. Keep this variant blocked until a supported client-IP trust design is documented and tested. Do not depend on IP-based Conditional Access before then (EID-OPEN-010).
- The proxy is not the application authorisation boundary. Until the default
  domain is blocked, test the direct sign-in path as well as the proxy path.
  After blocking, test each supported flow and certificate renewal, and record
  a support-assisted recovery route before relying on this configuration.
- Web application firewall (WAF) managed rules are
  [not officially supported with custom domains](https://learn.microsoft.com/entra/external-id/customers/how-to-custom-url-domain)
  because they can cause false positives (EID-SRC-017). Use custom rules, and
  only if they meet the need.
- The default `ciamlogin.com` domain
  [stays reachable until blocked through a support ticket](https://learn.microsoft.com/entra/external-id/customers/how-to-custom-url-domain).
  Until then, controls on the proxy can be bypassed.
- The security guidance for external tenants
  [names Cloudflare, Akamai or Azure WAF](https://learn.microsoft.com/entra/external-id/customers/concept-security-customers)
  for tenant security against DDoS attacks. How this fits with the managed
  rules limitation above is open (EID-OPEN-005).
- Move applications to the custom domain and test them before asking for default-domain blocking. Check the documented feature impacts and application authority settings. The [support guidance](https://learn.microsoft.com/entra/fundamentals/how-to-get-support) directs external-tenant technical requests through a workforce tenant. That contact route does not establish default-domain unblocking or its restoration time. Obtain written confirmation of the recovery process and test the agreed escalation and proxy recovery before blocking. No support reversal or recovery target has been demonstrated.

### Sign-in protection

Check each control against the chosen approach. Support below is what the linked
page states. Configuration and effect are untested.

| Candidate control | Evidence | Owner and test |
| --- | --- | --- |
| Smart lockout | [Limits repeated sign-in attempts](https://learn.microsoft.com/entra/external-id/customers/concept-security-customers). | Security. Password guessing test. |
| Conditional Access and MFA | [Policies can require MFA](https://learn.microsoft.com/entra/external-id/customers/concept-security-customers). | Security. Sign-in without a second factor is denied. |
| Passkeys | [Microsoft-hosted authentication only](https://learn.microsoft.com/entra/external-id/customers/concept-supported-features-customers). Password accounts only, with a custom domain and MFA before registration. | Identity. Registration and sign-in test. |
| Sign-up fraud and bot protection | [Arkose Labs and HUMAN Security integrations](https://learn.microsoft.com/entra/external-id/customers/concept-security-customers), [described for Microsoft-hosted sign-up flows](https://learn.microsoft.com/entra/architecture/deployment-external-operations). Support for other approaches is unverified. | Security. Automated sign-up is blocked. |
| WAF custom and rate rules, default domain blocked | Managed rules limitation above. Rate rule fit unverified. | Network and security. Rate and bypass tests. |
| Allowed MFA methods, limiting SMS | Method choice is an adopter input. See the [factor table](#sign-in-experience). | Security and finance. SMS volume alert test. |

### Availability

Microsoft states a
[99.99% availability SLA for Microsoft Entra](https://learn.microsoft.com/entra/architecture/recoverability-tenant)
(EID-SRC-018), and its
[SLA performance article](https://learn.microsoft.com/entra/identity/monitoring-health/reference-sla-performance)
applies to workforce and external tenants (EID-SRC-019). Whether the
contractual terms cover external tenant sign-in is unverified, as are
cross-region failover, RPO and RTO.

Slowness or failure of an extension API
[can affect sign-up and sign-in](https://learn.microsoft.com/entra/architecture/deployment-external-operations)
(EID-SRC-020). General Microsoft identity platform guidance says a failed
extension call for an OpenID Connect app
[returns an error and no token](https://learn.microsoft.com/entra/identity-platform/custom-extension-troubleshoot)
(EID-SRC-021). Test this in the external tenant.

### Limits and cost

[External tenant limits](https://learn.microsoft.com/entra/external-id/customers/reference-service-limits)
(EID-SRC-010) include:

- 20 requests per second per IP address per tenant.
- 200 requests per second per external tenant, or 20 for a trial tenant.
- A custom authentication extension timeout of at most 2,000 ms and at most one
  retry.
- A default of 300,000 objects (users and applications). Support can raise it.
- 50 custom authentication extension requests per second, shared by all
  extensions in the tenant.

SMS has its own
[throttling limits](https://learn.microsoft.com/entra/external-id/customers/reference-service-limits),
which can block legitimate sign-ins at peak. Include them in the load model.

| SMS limit by | 15 minutes | 60 minutes | 24 hours | 7 days |
| --- | --- | --- | --- | --- |
| IP address | 100 | 300 | 500 | No limit |
| Phone number | 15 | 20 | 30 | 50 |
| Tenant | 500 | 1,500 | 5,000 | No limit |

Some country codes are also
[off by default for SMS](https://learn.microsoft.com/entra/external-id/customers/concept-multifactor-authentication-customers).
Before onboarding users, list their countries and opt in to the regions you need
through the Microsoft Graph `onPhoneMethodLoadStart` event policy.

Users behind a shared address, application back ends calling the tenant and the
proxy path may concentrate requests on few addresses and meet the per-address
limit. This is a design inference. Include all three in load tests.

[Billing](https://learn.microsoft.com/entra/external-id/external-identities-pricing)
is based on monthly active users, and SMS authentication is charged per event.
Current prices, free allowances and other add-on charges are unverified. Also
estimate these, whose prices are unverified:

- proxy and WAF
- Log Analytics ingestion and retention, and any other log store
- extension API hosting
- fraud protection services
- non-production tenants
- add-ons such as Go-Local

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| External tenant | EID-REQ-001, EID-D1 | Customer apps. Separate directory, no Microsoft SaaS single sign-on. |
| Workforce B2B collaboration | EID-REQ-001, EID-D1 | Partners needing organisational resources. Guests share the employee directory. Not ready until EID-OPEN-006 closes. |
| Default or custom domain | EID-REQ-003 | Custom domain gives branding and a proxy control point, with the WAF and default-domain constraints above. |
| Stay on Azure AD B2C | EID-REQ-001 | Existing customers only. Plan the migration against the support horizon. |

## Security and threat model

Assets include customer accounts and personal data, credentials, tenant
configuration, application secrets and logs. Trust boundaries are:

- internet to sign-in
- internet to the reverse proxy, and proxy to the tenant. The proxy can see
  credentials, codes and tokens.
- tenant to identity providers and extension APIs
- application to its tokens
- administrator and automation to management

A formal threat model and risk acceptance are missing.

### Authorise requests at the application API

Successful customer sign-in does not grant access to every customer record or
API operation. The resource API, not the browser or mobile client, validates
its access token using a supported library. Validate signature, issuer,
expiry and audience. Then enforce the allowed tenant, subject, authorised
client and delegated scope or application role for the operation. Reject ID
tokens as API authorisation. Use the immutable tenant and object identifiers
as the directory identity key, not email addresses or usernames, and bind that
identity to the application's own customer-account permissions. Never derive
authorisation from a client-supplied account identifier alone. See
[access tokens](https://learn.microsoft.com/entra/identity-platform/access-tokens)
and [claims validation](https://learn.microsoft.com/entra/identity-platform/claims-validation).

Test missing, expired and wrong-audience tokens, wrong tenant and client,
insufficient scopes, app-only tokens on user-only routes, and two customers
attempting to read each other's data. Deny every unauthorised request at the
API even when the reverse proxy allows it.

Directory data is
[signed and encrypted in transit between datacentres in a scale unit](https://learn.microsoft.com/entra/fundamentals/data-protection-considerations)
(EID-SRC-022), and customer-facing web services use TLS. The minimum TLS version
on sign-in endpoints and customer-managed key support are unverified.

Microsoft recommends
[multifactor authentication on all administrator accounts](https://learn.microsoft.com/entra/external-id/customers/how-to-manage-admin-accounts)
and two cloud-only emergency access accounts (EID-SRC-023).
[ID Protection is not supported in external tenants](https://learn.microsoft.com/entra/external-id/customers/concept-security-customers),
so plan other detection for risky sign-ins.

| Risk | Requirements | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| EID-T1: credential stuffing, bot sign-up or account takeover | EID-REQ-003 | EID-D4, EID-D8, the [sign-in protection](#sign-in-protection) controls and monitoring. Security. | Blocked and allowed journey tests absent. No ID Protection risk signal. |
| EID-T2: extension API outage or slowness disrupts sign-in | EID-REQ-004 | EID-D6, load and failure tests. API owner. | Evidence absent. Dependency remains. |
| EID-T3: SMS abuse increases cost | EID-REQ-003/005 | Prefer other methods where possible. Budget alerts. Security and finance. | No abuse test or alert evidence. |
| EID-RISK-004: personal data exposed through logs | EID-REQ-002 | Exported logs [can contain personal data](https://learn.microsoft.com/entra/external-id/customers/how-to-azure-monitor). Restrict workspace access and set retention. Keep the workspace and any export destination in a region that meets data location and privacy obligations. Privacy. | Access review absent. |
| EID-RISK-005: administrator compromise or lockout | EID-REQ-003 | Multifactor authentication, least privilege and emergency accounts. Alert on any emergency account sign-in. Identity. | Emergency access test absent. |
| EID-RISK-006: accidental or malicious deletion or change | EID-REQ-004 | Restrict delete and bulk change rights, restore soft-deleted users promptly, record configuration and apply EID-D10. Platform. | Recovery test absent. Hard-deleted objects and bulk attribute changes may be unrecoverable. |
| EID-RISK-007: extension API abused because it is public | EID-REQ-003 | [Validate the Microsoft-issued bearer token](https://learn.microsoft.com/entra/identity-platform/custom-extension-overview): issuer, audience and the calling application ID (`azp` or `appid`) that the page lists. A shared key or any token from the tenant is not enough. Rate limit, monitor and send only the user attributes needed. API owner. | Denial tests absent. |
| EID-RISK-008: over-privileged or stale B2B guest in the employee directory | EID-REQ-001/003 | Minimum before use: restrict who invites, set cross-tenant access, restrict guest directory permissions, apply Conditional Access to guests, review access and remove leavers. Identity. Settings unverified (EID-OPEN-006). | Denial and access review tests absent. |
| EID-RISK-009: proxy outage, bad change or expired certificate stops sign-in | EID-REQ-004 | EID-D6, EID-D8. Network. | Failure and rollback tests absent. No direct route once the default domain is blocked. |
| EID-RISK-010: proxy compromised, or logs or discloses sign-in secrets | EID-REQ-002/003 | Restrict proxy administration. Keep request bodies, authorisation headers and token or code query values out of logs. Assess the operator's data handling and location, especially a third party. Network and privacy. | Log review and operator assessment absent. |
| EID-RISK-011: automation identity abused to read or change the customer directory | EID-REQ-003/006 | EID-D12. Identity and security. | Permission and credential review absent. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| EID-REQ-001 to 006 | [External ID operating pattern](../../patterns/security/externalid-standard.md), guidance only. | EID-REQ-001–006 inherit EID-STD-001–017. Use the [operations runbook](../../runbooks/entra-external-id-operations.md). No standalone Terraform component is supplied. |

## Well-Architected Framework

A platform assessment against the
[Well-Architected pillars](https://learn.microsoft.com/azure/well-architected/pillars),
not certification. Only the page's opening statement is recorded in the facts
file.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | EID-REQ-004, EID-D6/D10 | Extensions and the proxy add failure points. Recovery evidence absent. |
| Security | EID-REQ-003, EID-D4/D8/D11 | Stronger authentication adds friction. Threat tests missing. |
| Cost Optimization | EID-REQ-005, EID-D7 | Active users, SMS, proxy, logs and extension hosting drive cost. Forecast missing. |
| Operational Excellence | EID-REQ-006, EID-D5 | Preview monitoring or short tenant retention. [Operating checks](../../runbooks/entra-external-id-operations.md) exist, but delivery and recovery remain untested. |
| Performance Efficiency | EID-REQ-005, EID-D7 | Request limits need load testing. No load evidence. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Review journey, methods, extensions, user countries and load. Register the application. | Supply redirect addresses, data needs and owners. Run journey and denial tests. | Intake and acceptance unverified. |
| Operations | Monitor sign-ins, limits, cost and administrator activity. Rotate certificates. | Own application incidents, authorisation and extension APIs. | Runbooks and escalation missing. |
| Change and transition | Review flow, provider and domain changes. Test in the non-production tenant before release (EID-D9). | Test application changes. Agree cutover. | Change and migration plans absent. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and expiry. Track retirement and preview notices. | Risk owner accepts explicitly. | No exceptions or approvals evidenced. |
| Offboarding | Remove registrations and access after dependency review. | Data owner confirms export, retention and deletion obligations. | Procedure unverified. |
| Tenant retirement | Only with authorised change, because deletion can lose data permanently. In order: move or remove applications, meet export and retention duties, delete the tenant, then remove the billing link, proxy and DNS records. | Data, privacy and application owners approve. | Order and tenant deletion prerequisites unverified. |

Monitoring behaviour to plan around:

- Microsoft pages conflict on how long the tenant keeps logs. External tenant
  activity logs are
  [stored for seven days](https://learn.microsoft.com/entra/external-id/customers/concept-supported-features-customers)
  on one page. The deployment guide says
  [30 days for sign-in and audit logs](https://learn.microsoft.com/entra/architecture/deployment-external-operations).
  Plan on seven days until you verify it in your tenant (EID-OPEN-009).
- Sign-up logs and Azure Monitor for external tenants are
  [in preview](https://learn.microsoft.com/entra/external-id/customers/concept-supported-features-customers).
- Monitoring is
  [configured through the workforce tenant subscription](https://learn.microsoft.com/entra/external-id/customers/how-to-azure-monitor)
  (EID-SRC-024). Log Analytics keeps logs for 30 days by default, and that page
  says retention can be increased to two years.

Thresholds are adopter inputs. Detection sources are unverified unless named.

| Signal | Threshold basis | Owner |
| --- | --- | --- |
| Requests per address and per tenant | Margin below the published limits. | Identity platform. |
| Extension requests, latency and failures | Margin below 50 per second and 2,000 ms, from API telemetry. | API owner. |
| Rejected extension API callers | Departure from baseline. | API owner and security. |
| Directory object count | Margin below the object limit. | Identity platform. |
| Sign-in and sign-up failure rate | Departure from baseline in tenant logs. Split by identity provider. | Security. |
| SMS volume | Throttling limits, budget and abuse baseline. | Security and finance. |
| Certificate and secret expiry, including identity provider secrets | Lead time for renewal. | Identity platform, application and network owners. |
| Proxy health and errors | Availability target. | Network. |
| Blocked or rate-limited proxy and WAF requests | Departure from baseline. | Network and security. |
| Emergency access account sign-in | Any sign-in. | Security. |
| Administrator and deletion activity | Any unapproved change, from audit logs. | Security. |

## Deployment and guardrails

The [Entra External ID standard](../../standards/entra-external-id.md) covers customer identity.
An [operating pattern](../../patterns/security/externalid-standard.md) and [runbook](../../runbooks/entra-external-id-operations.md) exist.
No External ID Terraform deployment or service-specific automated enforcement is established.
Adopters can assess the following options.

- The external tenant is an
  [ARM resource type that AzAPI can deploy](https://learn.microsoft.com/azure/templates/microsoft.azureactivedirectory/ciamdirectories)
  (EID-SRC-025). The only API version listed there is a preview. Its location
  values do not include Japan, so Japan and Go-Local support through this
  resource is unverified.
- Because the country or region cannot be changed and deletion can lose data,
  block any plan that replaces or destroys the tenant resource. Set Terraform
  [`prevent_destroy`](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle)
  and add a pipeline check on the plan. `prevent_destroy` does not stop
  destruction if the resource configuration is removed. Neither control stops
  deletion outside Terraform.
- [Microsoft Graph automates External ID features](https://learn.microsoft.com/entra/external-id/external-identities-overview),
  with a listed exception.
- Azure Verified Module coverage, and `azuread` or `msgraph` provider support
  for user flows and app registrations, are unverified.

| Requirement and guardrail | Checkov, OPA and Azure Policy | Coverage and owner |
| --- | --- | --- |
| EID-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No External ID control found. | Sign-in is public by purpose. Record exceptions for supporting resources. |
| EID-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | No External ID control found. | Tenant settings need separate mapping and manual review. |
| EID-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | No External ID control found. | Tag support and allocation unverified. |

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| EID-REQ-001/003, sign-in and application access | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) and [GR-005](../../standards/all-resources/GR-005-least-privilege.md), EID-STD-003–009/014 | Validate tokens, customer-level permissions, MFA, privileged roles and denied journeys. |
| EID-REQ-003/006, credentials and telemetry | [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) and [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), EID-STD-010/013 | Protected federation credentials, expiry, log delivery and approved retention. |
| EID-REQ-002/004/006, placement and change | [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) and [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), EID-STD-012/015/016 | Country decision, configuration recovery, domain bypass and support-assisted unblocking. |
| EID-REQ-006, baseline review | [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Review journey configuration, runtime support and drift. No automated tenant enforcement is claimed. |

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Identity architect and service owner: unverified. |
| Architecture approval | Threat model, privacy, trade-offs, exceptions and responsibilities accepted. | Architecture, security, privacy and operations: no acceptance evidence. |
| Deployable | Pattern, versions, control tests and runbooks verified. | Engineering and security: no acceptance evidence. |
| Environment verification | Actual tenant configuration, journeys, domain and monitoring verified. | Environment owner and operators: unverified. |

## Validation checklist

- [ ] Agree requirements, measurable criteria, contract and owners.
- [ ] Confirm country or region, data location and billing subscription before
  creation.
- [ ] Test journeys, denied access, extension failure and peak load, including
  SMS limits and user countries.
- [ ] Test emergency access, user restore and a configuration rebuild.
- [ ] Test proxy failure and rollback, a forged `x-forwarded-for` header, and the
  custom domain before blocking the default domain.
- [ ] Decide on preview features and log retention.
- [ ] Record gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| EID-OPEN-001 | EID-REQ-002 | Confirm data location and retention. | Privacy and identity owners | Open |
| EID-OPEN-002 | EID-REQ-001/005 | Confirm journeys, methods and load against current limits. | Application and security owners | Open |
| EID-OPEN-003 | EID-REQ-006 | Establish deployment, monitoring and recovery. Check module and provider coverage. | Engineering | Open, unverified |
| EID-OPEN-004 | EID-REQ-004 | Verify SLA terms, failover, RPO, RTO and configuration backup. | Evidence verifier and service owner | Open, unverified |
| EID-OPEN-005 | EID-REQ-003 | Verify private connectivity, TLS minimum, customer-managed keys and the conflicting WAF guidance. | Evidence verifier and security | Open, unverified |
| EID-OPEN-006 | EID-REQ-001 | Verify B2B collaboration settings, including cross-tenant access defaults and guest restrictions. | Evidence verifier and identity | Open, unverified |
| EID-OPEN-007 | EID-REQ-004 | Verify the effect on sign-in of a disabled or capped billing subscription, and of a cancelled one for methods other than SMS. | Evidence verifier and platform | Open, unverified |
| EID-OPEN-008 | EID-REQ-006 | Verify log retrieval through Microsoft Graph, account export and default domain unblocking. | Evidence verifier and operations | Open, unverified |
| EID-OPEN-009 | EID-REQ-006 | Resolve the seven-day and 30-day log retention conflict in the tenant. | Operations | Open, unverified |
| EID-OPEN-010 | EID-REQ-003 | Front Door ordinary header rules cannot modify XFF. Establish a supported client-IP trust design and test forged, duplicate and chained values on each supported flow. | Network and security | Open, implementation unverified |

## Related artefacts and sources

EID-SRC-001 to EID-SRC-025 and the other Microsoft Learn links above have quoted
evidence in
[the facts file](../../../sources/claims/microsoft-entra-external-id-platform.yaml).
The pages were not opened during the first draft. Earlier review changes were
checked against page copies saved by the fact review. Later changes were checked
against the live pages on 2026-12-08. This is not a full source check. See also
[platform identity and access](platform-identity-access.md),
[security patterns](../../patterns/security/README.md) and the
[diagram standard](../../diagrams/README.md).
