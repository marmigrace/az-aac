---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure platform identity and access

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Managed identity component test recorded. Tenant-wide platform not verified |
| Version | 0.1 |
| Domain | Security and identity, governance, networking and management |
| Owner | Identity platform owner, recommended. Accountability unverified |
| Last reviewed | 2026-12-08, authoring review only |

## Business need and platform outcome

This design says how people and software get access to Azure, and who answers
for that access. Read it if you run the identity platform, operate Azure, own a
service or own a workload that needs access. It is not an application design.
Start with [Start here](#start-here).

The [programme](../../../COVERAGE.md) calls for a reusable platform identity and
access architecture, not a workload solution. We recommend a shared capability
for accountable human and non-human access to Azure management and service
interfaces. Consumers are platform operators, service teams and workload owners.
The intended outcome is scoped, auditable access with a manageable identity
lifecycle (I-S01, I-S02). No organisation-specific outcome or service-level
agreement has been supplied.

Terms used here:

- **Microsoft Entra ID** is Microsoft's cloud identity service. A **tenant** is
  your organisation's instance of it.
- **Workload identity** is an identity for software, such as an application or
  script. A **managed identity** is one whose credentials Azure manages.
- **Federation** (federated trust) lets Microsoft Entra ID accept a token from
  another issuer instead of a stored secret or certificate.
- The **management plane** creates and changes Azure resources. A **data
  plane** works with the data inside a service.
- An **ADR** (architecture decision record) records why one option was chosen.
  A **guardrail** (GR) is a repository rule for every resource.
- A **landing zone** is the prepared Azure environment that workloads are
  placed in.

## Start here

Start with the [managed identity standard](../../standards/managed-identity.md),
[one-workload pattern](../../patterns/security/user-assigned-managed-identity.md),
and [runbook](../../runbooks/managed-identity.md). The module and example root
create a user-assigned identity, optional lock and federated credentials. They
do not create target role assignments. The [11 December Azure test](../../../infra/tests/azure/managed-identity/evidence-2026-12-11.md)
verified resource configuration, delete-lock enforcement and tag drift correction.
It did not establish a working workload token exchange, target authorisation,
tenant-wide MFA, PIM or emergency access. Follow the steps below for those gaps.

### Act on these warnings first

**Warning: Azure mandatory multifactor authentication (MFA) applies to
emergency access and user-based automation (I-S05).** Emergency access (break
glass) accounts are spare administrator accounts for when normal sign-in fails.
They must also sign in with MFA.

- Enforcement has been rolling out since October 2024 for the Azure portal,
  Microsoft Entra admin center and Microsoft Intune admin center. There it
  covers all operations, including read.
- It has been rolling out since 1 October 2025 for Azure CLI, Azure PowerShell,
  the Azure mobile app, infrastructure as code tools, the Azure SDK and REST API
  management endpoints. There it covers create, update and delete operations,
  not read.
- It applies to user accounts. It does not apply to workload identities such as
  managed identities and service principals.
- Microsoft enforces it only in the public Azure cloud.
- Excluding an account from a Conditional Access policy does not exempt it.
  Conditional Access is the Entra feature that sets conditions on sign-in.

Do not assume your tenant's status. A Global Administrator can confirm each
phase with Microsoft's
[confirmation steps](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-mandatory-multifactor-authentication).

Give each emergency access account a passkey (FIDO2) or certificate-based MFA,
and test sign-in (I-D03). Move automation that signs in as a user to workload
identities (I-D02). Otherwise recovery or deployment can fail.

**Warning: some identity changes cannot be undone by recreating a name
(I-S07, I-S09).**

- A recreated managed identity has a new principal ID. Its old role assignments
  do not apply to it.
- Moving a subscription to another Entra tenant permanently deletes all role
  assignments. Managed identities must be recreated.
- Removing access is not immediate. See
  [Revoking access takes time](#revoking-access-takes-time).

### What you decide and who you need

Your organisation supplies every choice below. The defaults are repository
recommendations, not approvals.

| Decision | Options and recommended default | Role |
| --- | --- | --- |
| Entra licence tier | Free, P1, P2 or ID Governance. No default. It limits the controls you can use (see [licences](#licences-that-change-the-design)). | Identity owner and finance |
| Identity for each workload integration | Managed identity or federation where supported (default). Managed secret only where neither fits. | Identity and consumer owners |
| Managed identity type | User-assigned (default). System-assigned when permissions must end with one resource or logs must name the resource. | Identity and consumer owners |
| Privileged access for people | Time-bounded elevation (default). Standing access only with reviewed justification. | Identity and security architects |
| Emergency access | At least two accounts with standing Global Administrator, as an exception to time-bounded elevation (default). | Identity operations and security |
| Log destination and retention | A monitored destination outside the default Entra and Azure retention. Retention values are yours. | Monitoring and security owners |
| Service targets | Availability, fulfilment time, recovery time objective (RTO) and recovery point objective (RPO). No default. | Platform service owner and consumers |

### First steps

| Step | Role | Done when |
| --- | --- | --- |
| 1. Confirm the tenant, licences, landing-zone scopes and an owner for each role above. | Identity platform owner | Each has a named owner in your records. |
| 2. Confirm MFA enforcement status. [Find user accounts](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-mandatory-multifactor-authentication) that run automation, and move them to workload identities. | Identity and consumer owners | Each such account has a migration owner or is moved. Scripts that send a username and password directly (the ROPC flow) are included, because they cannot complete MFA. |
| 3. Export the logs listed in [Logs and alerts](#logs-and-alerts-i-d04). | Monitoring owner | A test role assignment and a test sign-in appear at the destination. |
| 4. Set up emergency access as in [I-D03](#emergency-access-i-d03). | Identity operations and security | Each account signs in with MFA and the sign-in raises an alert. |
| 5. List human and workload identities with owner, purpose and scope. | Identity and resource owners | Each identity has an owner. Unowned ones are flagged. |
| 6. Choose the identity type for each integration, and check that the target supports it. | Identity and consumer owners | The choice and the support check are recorded. |
| 7. Grant the least access needed, then run the checks below. | Resource owners | All checks pass and results are kept. |

### How to tell an integration works

1. The identity gets a token.
2. An allowed operation succeeds.
3. An operation that was not granted is refused.
4. The role assignment appears in the audit trail.
5. After you remove the grant and wait for the delay, the operation is refused.

For emergency access, the check is that the account signs in with MFA and can do
an administrative task.

## Applicability and boundaries

Use this for Azure platform access and the identity interfaces offered to
workloads. Microsoft Entra ID is an external identity dependency. Azure
resource authorisation and each service's data authorisation are separate
boundaries.

This does not design applications, workforce HR processes, tenant creation, a
complete Conditional Access configuration, or identity for every external
service. Workload owners select and validate their own service permissions and
application authorisation.

We assume an existing tenant, authoritative identity lifecycle, authorised
administrators and landing-zone scopes. Identity, governance and security
owners must confirm each assumption, available licences and service support.
Otherwise onboarding and privileged operations cannot be committed. Existing
estate, tenant settings and target configuration are unverified.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Human sign-in and privileged administration. Workload identity and federated trust where supported. Azure management and service-specific authorisation. Interface versions and supported clients to be decided (TBD). | Identity platform and consumer owners. Agreement unverified. |
| Variants and prerequisites | Managed identity or federation where supported, controlled credential fallback if not. Consumer supplies owner, purpose, scope, lifecycle and recovery dependencies. Licensing, tenant, trust and compatibility are prerequisites to verify. | Identity and service owners. No validated support matrix. |
| Service expectations | Availability, support hours, access fulfilment time, RTO and RPO targets TBD. No measurable service level objective (SLO) is agreed. | Platform service owner and consumers. Agreement missing. |
| Ownership and boundaries | Identity team operates the identity and access lifecycle. Resource owners approve and validate service permissions. Security reviews risk. The provider operates its service boundary under its terms. Escalation and emergency authority TBD. | Recommended roles. No operating agreement. |

## Requirements and traceability

Local IDs identify recommended design requirements, not approved organisational
requirements. Repository guardrails are architecture requirements in their
stated scope. They do not prove a control is deployed.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| I-S01 | [Programme](../../../COVERAGE.md), agreed 2026-12-08. | Repository files read 2026-12-08. |
| I-S02 | [Microsoft identity and access guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access). | Checked 2026-12-08 for least privilege, audited access, use-case specificity and the Entra ID outage trade-off. Not independently verified. Not an organisational requirement. |
| I-S03 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository files read 2026-12-08. Apply only where relevant. |
| I-S04 | [ADR catalogue](../../standards/decisions/README.md), identity and privileged access candidate. | Repository file read 2026-12-08. Candidate only, not an accepted ADR. |
| I-S05 | [Mandatory multifactor authentication](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-mandatory-multifactor-authentication). | Checked 2026-12-08 for phases, applications, operations, accounts and cloud scope. Not independently verified. |
| I-S06 | [Managed identities overview](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview). | Checked 2026-12-08 for identity types, lifecycle and federated credential use. Not independently verified. |
| I-S07 | [Managed identity best practices](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations). | Checked 2026-12-08 for type choice, assignment risk, token caching and orphaned assignments. Not independently verified. |
| I-S08 | [Emergency access accounts](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/security-emergency-access). | Checked 2026-12-08. Not independently verified. |
| I-S09 | [Troubleshoot Azure RBAC](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting) (role-based access control). | Checked 2026-12-08 for propagation, recreated identities and tenant transfer. Not independently verified. |
| I-S10 | [Entra data retention](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention), [Entra log categories](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/concept-diagnostic-settings-logs-options) and [Azure activity log](https://learn.microsoft.com/en-us/azure/azure-monitor/platform/activity-log). | Checked 2026-12-08 for retention, log categories and what is not recorded. Not independently verified. |
| I-S11 | [ID Governance licensing](https://learn.microsoft.com/en-us/entra/id-governance/licensing-fundamentals). | Checked 2026-12-08 for elevation and access review licences. Not independently verified. |
| I-S12 | [Federated credential considerations](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-considerations), [matching rules](https://learn.microsoft.com/en-us/graph/api/resources/federatedidentitycredentials-overview) and [flexible credentials (preview)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-flexible-federated-identity-credentials) and [application trust of a managed identity](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-config-app-trust-managed-identity). | Checked 2026-12-08. Not independently verified. |
| I-S13 | [Tokens in Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity/devices/concept-tokens-microsoft-entra-id). | Checked 2026-12-08 for access token lifetime and revocation. Not independently verified. |

| Requirement ID | Recommended requirement and source | Target or acceptance | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| I-R01 | Identify humans and non-human actors and bound grants to use cases (I-S02, I-S04). | Owner-approved inventory and scope matrix. Criteria TBD. | I-D01, I-D02. | Access review and allowed and denied tests by identity and resource owners. Evidence missing. |
| I-R02 | Audit grants and privileged access and respond to misuse (I-S02). | Event coverage, retention and detection targets TBD. | I-D01, I-D04. | Security tests and incident exercise. Evidence missing. |
| I-R03 | Protect credential and transport paths, preferring supported managed identity (I-S03 GR-002). | Approved baseline and fallback criteria TBD. | I-D02, [secrets platform design](secrets-key-management-platform.md), [private Key Vault pattern](../../patterns/security/private-key-vault.md). | Compatibility and transport tests. Evidence missing. |
| I-R04 | Provide recovery of critical access and dependency failure response (I-S01, I-S04). | Availability, RTO, RPO and emergency access exercise criteria TBD. | I-D03. | Identity and operations owners exercise recovery. Evidence missing. |
| I-R05 | Bound onboarding, change, offboarding and support interfaces (I-S01, I-S04). | Contract, version and fulfilment targets TBD. | I-D01, I-D04. | Consumer acceptance and lifecycle rehearsal. Evidence missing. |
| I-R06 | Plan capacity and cost attribution (I-S01, I-S03 GR-003 for taggable Azure resources). | Scale, latency, cost and allocation targets TBD. | I-D04. | Forecast and allocation review by finance and identity owners. Evidence missing. |

| Artefact or record | Revision and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- |
| I-R01–I-R06, I-D01–I-D04 | This design v0.1. Recommended local traceability, not a shared automated model. | I-S01–I-S13, tables below. | Identity architect. Owner confirmation and review pending. |
| GR-002, GR-003 | Repository guardrail files, revision unrecorded. | I-R03, I-R06, lifecycle table below. | Security and policy owners. Actual coverage and revision pending. |
| Identity candidate | ADR catalogue, not an ADR number or approval. | I-D01–I-D03. | Architecture and identity decision owners to confirm. Consequential ADR needed. |
| Pattern, deployment and evidence | Managed identity standard, pattern, module, example, runbook and [11 December test evidence](../../../infra/tests/azure/managed-identity/evidence-2026-12-11.md). | I-R01–I-R06. Component evidence only. | Engineering and identity owners validate tenant controls and workload integrations separately. |

## Platform architecture

### Topology and flows

**Logical view.** Guidance only, 12 December 2026. The view separates authentication from scoped management and data-plane authorisation. Dashed paths are optional.
[Editable source](../../diagrams/platform-identity-access-logical.mmd). Rendered visual review pending.

```mermaid
flowchart LR
  subgraph actors["External and workload actors"]
    human["Human operator"]
    emergency["Emergency administrator"]
    host["Workload host or pipeline"]
  end
  subgraph directory["Microsoft Entra tenant"]
    entra["Microsoft Entra ID"]
    trust["Managed identity or federated trust"]
  end
  subgraph targets["Azure resource boundaries"]
    arm["Management plane"]
    api["Target data plane"]
    fallback["Optional: Key Vault credential fallback"]
  end
  monitor["External: monitored audit destination"]
  human -->|"authenticate"| entra
  emergency -->|"independent MFA path"| entra
  host -->|"request workload token"| trust
  trust -->|"exchange or issue token"| entra
  human -->|"scoped management request"| arm
  host -->|"token and authorised operation"| api
  host -.->|"approved fallback only"| fallback
  entra -->|"identity audit"| monitor
  arm -->|"management audit"| monitor
  api -->|"service audit"| monitor
```

1. A human requests an identity and scoped access. The identity provider
   authenticates, then the target management or service interface separately
   authorises the request. Approval and grant mechanisms are recommended, not
   shown as implemented.
2. A workload obtains an identity or federates through a supported trust. It
   presents an appropriate token to the target, whose owner grants and verifies
   only the required operations. Compatibility remains unverified.
3. Authorised operators change grants or trust settings. Audit signals flow to
   an independently owned monitoring boundary. Coverage and routing must be
   tested, including failure and denied access.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Identity provider | Human and non-human identity, I-R01–I-R05. | Entra tenant, authentication and identity lifecycle. Exact methods and versions TBD. | Identity owner. Configuration unverified. |
| Azure and service authorisation | Scoped management and service access, I-R01–I-R03. | Azure role assignments and service-specific data access. Management access must not be assumed to grant or restrict data access. | Resource and service owners. Tests missing. |
| Workload trust | Reduce persistent credentials, I-R01, I-R03. | Managed identity or federation subject to support, with fallback to managed secrets. Fallback secrets follow the [Key Vault standard](../../standards/key-vault.md). | Identity and consumer owners. Compatibility unverified. |
| Audit and operations | Access events, response and recovery, I-R02, I-R04–I-R06. | Monitoring, retention, support and emergency procedures. | Security and operations owners. Agreement missing. |

The [managed identity standard](../../standards/managed-identity.md) applies to
that resource, not to every tenant-wide identity capability. MI-STD-001 restricts
identity reuse to a single workload and environment, with the documented exception
for resources of the same workload. MI-STD-002 and MI-STD-003 govern scoped grants
and attachment privileges.

### Enterprise integration

| Integration | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Tenant, hierarchy and resource scopes. | Governance defines scopes. Resource owners approve grants. | Existing placement unverified. |
| Identity | Source identities, trust, lifecycle and emergency access. | Identity owner operates. Consumers supply identity ownership. | Licence, trust and recovery design unverified. |
| Networking | Approved paths for administration and identity dependencies. | Network owner validates flows. Identity owner validates reachability. | GR-001 applies to relevant network paths, not to an Entra tenant as a generic resource control. Flow design missing. |
| Governance | Role design, separation of duties and exceptions. | Governance and security owners agree approvals and review cadence. | Scope and approval authority unverified. |
| Monitoring | Access, grant and trust events, retention and incident routing. See [central monitoring](../../patterns/management/central-monitoring.md). | Monitoring owner operates collection. Security responds. Resource owners investigate. | Event coverage and destinations unverified. |

## Managed identities

[Managed identities for Azure resources](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
let supported Azure compute and hosting resources get Microsoft Entra tokens
without managing credentials. The target must support Entra authentication.
Microsoft states (I-S06):

- A system-assigned identity belongs to one resource and is deleted with it.
- A user-assigned identity is a separate resource that several resources can
  share. It must be deleted explicitly.
- An identity has no use until it is authorised on the target.
- User-assigned identities are the recommended type for Microsoft services. The
  page does not define "Microsoft services".

Recommended (I-D02): start with user-assigned, and choose by lifecycle and
isolation (I-S07).

| Choose | When |
| --- | --- |
| User-assigned (default) | Access must exist before deployment or survive resource replacement. Resources are created and deleted often. Share only within one workload and environment, subject to MI-STD-001. |
| System-assigned | One resource needs its own identity. Permissions must end with the resource. Logs must show which resource acted. |

If a workload must act as an Entra application, use a user-assigned managed
identity as that application's federated credential (I-S12). Assign the identity
to the Azure compute that hosts the workload. The identity and the app
registration must be in the same tenant. The credential replaces a client secret
or certificate. An application or a user-assigned managed identity accepts at
most 20 federated identity credentials in total (I-S12).

Sharing an identity shares its permissions. Use a separate identity per workload
and environment as required by MI-STD-001. Matching permissions alone do not
justify crossing those boundaries. Name an owner, grant least privilege and
remove unused identities and role assignments. Role assignments
are not deleted automatically when either identity type is deleted (I-S07).
Service support must be checked for each integration.

**Control of the host is control of the identity (I-S07).** Anyone who can
install or run code on a resource can use every identity assigned to it. Anyone
who can assign a user-assigned identity can attach it to another resource and
use its permissions. Restrict both rights.

**Limit federated trust (I-S12).** Microsoft Entra ID matches issuer, subject
and audience exactly, including case. Recommended: record each of the three
values, and review every trust change. Anyone permitted to create an app
registration and add a secret or certificate to it can also add a federated
credential. Flexible federated identity credentials (preview) allow expression
matching on the subject. This design does not cover them.

## Technical design and decisions

The following are recommended community defaults informed by I-S02 and the
repository candidate, not Microsoft mandates or accepted organisation
decisions. Use independently owned identities, purpose-specific grants and
reviewed trust boundaries. Do not assume a single role covers both management
and data access. Agree how privileges are granted, removed, monitored and
recovered before offering an interface.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| I-D01 | I-R01, I-R02, I-R05 | Individual accountability, least privilege and time-bounded elevation where feasible. Standing access only with reviewed justification. Candidate mechanisms: Azure RBAC for Azure roles, assigned to groups, and Privileged Identity Management (PIM) for elevation. More review and operational latency than broad persistent access. | Recommended (I-S02, I-S04). No acceptance or specific ADR. | Identity and security architects. |
| I-D02 | I-R01, I-R03 | Prefer supported managed identities or federation. Managed secret fallback with restricted access, rotation and monitoring. Federation adds trust maintenance. Fallback adds credential exposure. | Recommended (I-S03, I-S04). Service support unverified. | Identity and consumer owners. |
| I-D03 | I-R04 | Separately controlled, tested emergency access and dependency recovery, with no sole reliance on an ordinary administrator path. Dedicated controls add maintenance and concentrated risk. | Recommended (I-S04, I-S08). No exercise or approval. | Identity operations and security. |
| I-D04 | I-R02, I-R05, I-R06 | Inventory access and route audit signals to an agreed operations service. Periodically review privileges, capacity and cost. Centralisation adds dependency and telemetry cost. | Recommended (I-S02, I-S04). No contract. | Identity and monitoring owners. |

Warning: groups and managed identities do not mix well for urgent changes. A
change to a managed identity's group membership can take several hours to apply.
Where speed matters, grant roles directly to a user-assigned identity (I-S07).

### Emergency access (I-D03)

Emergency accounts guard against federation outage, unavailable MFA methods, a
departed last administrator and failed elevation approval. A Conditional Access
policy can also lock them out. Recommended, following Microsoft's guidance
(I-S08):

- Keep at least two accounts.
- Make them cloud-only on the `.onmicrosoft.com` domain, not federated or
  synchronised from on-premises.
- Give them Global Administrator as an active permanent assignment, not
  eligible. This is the stated exception to I-D01.
- Use a passkey (FIDO2), or certificate-based authentication if you already run
  a public key infrastructure. Use a method that differs from your normal
  administrator accounts. This also meets mandatory MFA.
- Do not tie shared accounts to one person or an employee's device. Microsoft
  also allows individual emergency accounts per administrator. Choose one.
- Store credentials in secure, fireproof, separate locations that authorised
  people can reach. Do not let credentials or devices expire or be removed by
  inactivity clean-up.
- Use a designated secure workstation.
- Exclude the accounts from Conditional Access policies that block or restrict
  sign-in. Report-only policies need no exclusion.
- Alert on every sign-in and audit event from these accounts, and review each
  use.
- Test sign-in and an administrative task at least every 90 days, and after
  staff or subscription changes.

Global Administrator is an Entra role, not an Azure resource role.
For a bounded Azure-resource recovery variant, pre-identify the affected subscription, recovery operation and required Azure role.
The identity and resource owners approve the narrowest supported assignment and its removal route before the incident.
Use a separately protected recovery identity where ordinary elevation is unavailable. Do not grant tenant-wide resource rights by default.
Record the incident authority, target, operator, start time and allowed actions. Preserve audit events and stop after the approved operation.
Revoke temporary grants, rotate exposed credentials and independently compare effective access with the pre-incident baseline.
I-O06 remains open until owners verify the role path, containment action and cleanup in an authorised isolated test.

Emergency accounts depend on Microsoft Entra ID. They do not recover from an
Entra ID outage, and Microsoft states there is no workaround until Microsoft
fixes it (I-S02).

### Licences that change the design

Licence tier is your input. Check current terms and prices before you commit
(I-S05, I-S11).

| Feature | Licence stated by Microsoft | Without it |
| --- | --- | --- |
| PIM time-bounded elevation | Entra ID P2 or ID Governance | Recommended: keep standing grants few and narrow, with justification and manual review. |
| Access reviews | ID Governance. Some capabilities might operate with P2 | Recommended: review the inventory by hand on a set cadence. |
| Conditional Access | Entra ID P1 or P2 | Microsoft says to enable security defaults. |
| Conditional Access for workload identities | A workload identities licence | Restrict the identity's grants and monitor its sign-ins. This is a recommendation, not an equivalent control. |

Warning: if a PIM licence expires, eligible role assignments are removed.
Active time-bound assignments become permanent.

### Logs and alerts (I-D04)

Default retention is short and an upgrade does not bring back expired data
(I-S10). Export before you need it.

| Source | Default retention | Export or enable |
| --- | --- | --- |
| Entra audit and sign-in logs | 7 days on Free, 30 days on P1 and P2 | Diagnostic settings: `AuditLogs`, `SignInLogs`, `NonInteractiveUserSignInLogs`, `ServicePrincipalSignInLogs`, `ManagedIdentitySignInLogs`. A Security Administrator creates the setting. Endpoints might need other roles and licences. |
| Azure activity log | 90 days | Diagnostic setting for each subscription you monitor. It does not record requests rejected at authentication or authorisation before an operation starts, and does not typically record reads. |
| Resource logs (data plane) | Not collected by default | Diagnostic setting on each resource. |

Recommended alerts: every emergency account sign-in, role assignment changes and
federated credential changes. Retention values and alert routing are yours.

### Revoking access takes time

Removing a role, group membership or trust can leave access working for a time
(I-S07, I-S09, I-S13).

- Role assignment changes can take up to 10 minutes. Data access from a
  built-in role with data actions at management group scope can take several
  hours.
- A change to a managed identity's group or role membership can take several
  hours. The underlying token cache is per resource URI for around 24 hours. However,
  you cannot force a refresh before expiry (I-S07). Where timely permission
  changes matter, Microsoft recommends direct permission assignments to the
  identity rather than group membership changes. This does not guarantee
  immediate revocation. Exercise target-side containment.
- An access token already issued can stay valid until it expires. It can be
  revoked early only where the application supports continuous access
  evaluation.

Do not close an incident or offboarding until a test after the delay shows
access is refused. For urgent cases, also contain at the target. The target
owner must name and test that step for each service, because this design does
not verify one.

### Recovering a deleted or recreated identity

A recreated identity has a new principal ID (I-S09). Keep a maintained record of
each identity's role assignments and federated trusts, outside the identity
itself.

1. Recreate the identity and record the new principal ID.
2. Remove the old role assignments, shown as "Identity not found".
3. Create new role assignments with new names. Reusing the old assignment name
   fails.
4. Recreate federated trusts, and update any trust that names the old principal
   ID.
5. Reattach the recreated user-assigned identity to each approved host, update
   any configuration that selects its old identifiers, and verify the new
   principal's exact target permissions. Run the [integration checks](#how-to-tell-an-integration-works)
   with the actual workload identity, including a denied operation. Do not
   treat a successful Terraform apply as proof of token exchange.

Mandatory MFA for emergency accounts and automation is covered in
[Start here](#act-on-these-warnings-first) (I-S05, I-D02, I-D03).

Consequential identity choices need an ADR through the repository owner.
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
remains Recommended for network design, not an identity decision. Exceptions
need scope, reason, compensating controls, risk owner, approval evidence and
review or expiry date. None are recorded or approved.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Standing broad privileges | I-R01, I-D01 | May be necessary for a documented operational constraint. Increases exposure and review burden. Not the recommended default. |
| Managed identity or federation | I-R03, I-D02 | Prefer where both ends support the trust. Confirm lifecycle, permissions and failure recovery per integration. |
| Managed credential fallback | I-R03, I-D02 | Use only where supported identity approaches do not fit. Ownership, rotation and secret-store dependency are required, not yet agreed. |

## Security and threat model

Assets are identities, grants, trust configurations, credentials and audit
records. The principal trust transitions are identity provider to Azure,
operator to management plane and workload to service data plane. A formal
threat model has not been supplied. The security owner must complete and accept
one. The mitigations below are recommendations, not evidence of protection.

| Threat or risk ID | Requirements and controls | Recommended mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| I-T01: compromised privileged identity changes resources | I-R01, I-R02. No identity-specific guardrail. | Scoped, time-bounded access and audit. Identity and security owners. | Elevation and alert tests missing. | Privileged session or approval compromise remains. Risk owner and acceptance unverified. |
| I-T02: stolen workload credential, misused host identity or abused federation trust | I-R01, I-R03, GR-002. | Prefer supported credentialless trust, restrict scope, host access and identity assignment, review trusts and rotate fallback. Identity and consumer owners. | Trust and revocation tests missing. | Token or trust compromise remains, and revocation is delayed. Security acceptance unverified. |
| I-T03: audit loss or emergency access misuse | I-R02, I-R04. No specific guardrail. | Separate monitoring and emergency controls, periodic exercises. Security and operations owners. | Detection and recovery exercise missing. | Provider or monitoring outage and privileged misuse remain. Acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| I-R01–I-R05 | [User-assigned managed identity](../../patterns/security/user-assigned-managed-identity.md), buildable with one recorded component test. | Workload identity, lock and optional federated credentials. | Target grants, real token exchange, human access and tenant controls are separate. |
| I-R03 | [Private Key Vault pattern](../../patterns/security/private-key-vault.md), module, partial controls and [component test evidence](../../../infra/tests/azure/key-vault/evidence-2026-12-11.md). | Secret store for approved credential fallback. See the [secrets platform design](secrets-key-management-platform.md). | Consumer permissions, private reachability and secret lifecycle require separate tests. |

## Well-Architected Framework and evidence

This is a platform-level assessment only, not certification. I-S02 was checked
on 2026-12-08 for the stated identity guidance only. It was not independently
verified. Other product-specific behaviours, limits and availability need
primary-source verification.

| Pillar | Requirements, decisions and evidence | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | I-R04, I-D03. Exercise evidence missing. | Entra ID is a single point of failure with no workaround during its outage. Emergency path recovery targets TBD. | I-S02, I-S08. |
| Security | I-R01–I-R03, I-D01–I-D02. | Privilege restrictions versus operational delay. No tenant control evidence. | I-S02. |
| Cost Optimization | I-R06, I-D04. No cost baseline. | Paid licences, log storage and support add cost. Amounts unverified. | I-S01, I-S04, I-S11. Service pricing unverified. |
| Operational Excellence | I-R02, I-R05, I-D04. Managed identity runbook available. Tenant-wide procedures not verified. | Central audit supports response but increases dependencies. | I-S02 for audited access. |
| Performance Efficiency | I-R05–I-R06, I-D02. No load evidence. | Token acquisition and trust dependencies may affect consumers. Limits unverified. | I-S01. Product limits require verification. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Verify owner, use case, access scope and supported trust. Establish escalation. | Request minimal operations and test allowed and denied access. | Contract, approval and runbook missing. |
| Operations | Review grants and trust, monitor events, incidents, capacity and cost. Exercise recovery. | Report ownership and dependency changes. Respond to service-level alerts. | Cadence, retention and targets TBD. |
| Change and transition | Assess affected grants, trust, clients, versions and controls. Communicate, stage, test and define rollback triggers. | Test compatibility, migrate and confirm access. | Plan and approval missing. Revoked credentials may not be recoverable, so define replacement and recovery before change. |
| Exceptions and deprecation | Record scope, risk, compensating control, owner, approval and expiry. Agree notice and retirement period. | Accept risk through an authorised owner and migrate before retirement. | None approved. Schedule TBD. |
| Offboarding | Revoke grants and trusts, preserve authorised audit records and verify removal [after the delay](#revoking-access-takes-time). | Identify dependencies and hand over ownership. | Retention and deletion approvals missing. |

## Deployment and guardrails

The [managed identity module](../../../infra/terraform/modules/security/managed-identity/README.md)
and [example root](../../../infra/terraform/examples/managed-identity/README.md)
cover the resource, lock and federated credentials. The adopting organisation
supplies role assignments, workload attachment, trust and tenant-wide controls.
Keep plans and state protected.

| Requirement | Pattern and component | Root or entrypoint | Inputs and evidence |
| --- | --- | --- | --- |
| I-R01–I-R06, applicable MI-STD controls | [One-workload identity](../../patterns/security/user-assigned-managed-identity.md) | [Managed identity example](../../../infra/terraform/examples/managed-identity/README.md) | [11 December test](../../../infra/tests/azure/managed-identity/evidence-2026-12-11.md) exercised configuration, lock and tag drift. No workload exchange, grant or tenant policy test claimed. |

The [coverage register](../../standards/all-resources/coverage.yaml) records partial
control coverage. It is not proof of live Azure Policy assignment.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| I-R03, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): transport and secure identity fallback | No identity-platform check identified. Service checks exist for PostgreSQL, Event Hubs and ACR. | No identity-platform policy or test identified. Service policies and tests exist for PostgreSQL, Event Hubs and ACR. | No identity-platform definition. Service definitions exist for PostgreSQL, Event Hubs and ACR. No assignment evidence. | The PostgreSQL control checks that secure transport is required and the minimum TLS version is 1.2 or higher. It checks transport only, not identity trusts or grants. The Event Hubs control checks that local authentication is disabled and no shared access rules exist, plus minimum TLS 1.2. It does not check role assignments. The [ACR admin check](../../../infra/policy-as-code/ACR.md) is ACR-only and does not check identity trusts, grants, TLS or secrets. Identity, security and policy owners must verify manually and commission controls. |
| I-R06, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): taggable resources | Managed identity tag check exists. | Matching rule and tests exist. | Managed identity tag definition exists. Assignment not verified. | Partial. Azure test detected and corrected owner-tag drift (MI-STD-019). It did not prove Azure Policy enforcement or approved tag values. |
| Applicable network dependencies, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No identity-path check identified. | No identity-path policy or test identified. | No relevant definition or assignment evidence. | Service network checks, such as the ACR public-access check, are not identity network-path coverage. Network and policy owners verify relevant flows separately. |

No commands were run for this architecture review. The linked component test
records its tested revision and result. Tenant and workload enforcement are
not evidenced. Coordinate controls through the
repository owner. Do not infer them from a guardrail or similarly named file.

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Conditional on keys, secrets, certificates and protected state. Security owners verify custody, rotation and recovery for each dependency. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to identities, grants and access records. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Conditional on client or appliance images. Compute owners verify image provenance, support, patching and vulnerability findings. This profile does not create a guest image. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to identities, grants and access records. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Promotion gates and acceptance

These are example gates only, subject to owner agreement. No approval is
recorded.

| Gate | Required evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, source provenance, contract, traceability and open risks reviewed. | Identity architect and repository owner. Outstanding. |
| Architecture approval | Decisions, threat model, exceptions and responsibilities accepted separately. | Architecture, security, identity and operations. All outstanding. |
| Deployable | Pattern, root, versions, controls, tests and operational arrangements reviewed. | Engineering, security and operations. All outstanding. |
| Environment verification | Separately authorised scope, live access tests, assignments and operations handover. | Environment owner and security. Not requested or performed. |

Architecture approval, deployability and environment verification are distinct.
No environment deployment is a prerequisite for architecture approval or
general deployability.

## Validation checklist

- [ ] Confirm source of truth, requirement targets, decisions and owner.
- [ ] Agree contract, trust boundaries, dependencies and interfaces.
- [ ] Complete threat model, test controls and accept residual risks.
- [ ] Verify five-pillar trade-offs and primary product sources.
- [ ] Verify patterns, roots, control lifecycle and versioned test evidence.
- [ ] Exercise onboarding, change, recovery and offboarding.
- [ ] Agree gates and record separate reviewer decisions.

## Open items

| ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| I-O01 | I-R01–I-R06, I-D01–I-D04 | No accepted requirements, service contract, targets or decision authority. | Repository and identity owners. | Agree requirements, owners and ADR. Date TBD. | Open |
| I-O02 | I-R01–I-R04, I-T01–I-T03 | Product support, emergency access, threat model and residual risk not verified. | Security and identity owners. | Request evidence-verifier to check current primary sources. Exercise controls and record acceptance. Date TBD. | Open |
| I-O03 | I-R02, I-R05–I-R06 | Managed identity runbook exists. Tenant-wide capacity, monitoring and lifecycle agreements missing. | Operations and consumer owners. | Agree and rehearse. Evidence and date TBD. | Open |
| I-O04 | I-R01–I-R06, GR-001–GR-003 | Managed identity component and partial tests exist. Target grants, tenant controls and live policy assignment need evidence. | Engineering and policy owners via repository owner. | Define scope, test revision and coverage. Separately authorise any Azure validation. | Open |
| I-O05 | I-R01–I-R06 | The logical figure exists. Rendered review, service guide and shared traceability evidence remain incomplete. | Architecture owner. | Review the existing logical figure and agree model and source of truth. Date TBD. | Open |
| I-O06 | I-R04, I-D03, I-T02 | Bounded resource recovery is proposed above. Target-specific roles, containment, cleanup and exercise evidence remain unverified. | Identity operations, security and resource owners. | Decide, then test. Date TBD. | Open |

## Related artefacts and sources

- [Security patterns](../../patterns/security/README.md). No identity service
  guide or selection guide is present.
- [ADR catalogue](../../standards/decisions/README.md),
  [guardrails](../../standards/all-resources/GR-002-encryption-and-tls.md) and
  [secrets platform design](secrets-key-management-platform.md).
- [Key Vault standard](../../standards/key-vault.md) and
  [Key Vault runbook](../../runbooks/key-vault.md), for the credential fallback.
- Managed identity component evidence is linked above. No end-to-end tenant or workload integration proof.
- [Microsoft identity and access guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access):
  checked 2026-12-08 as described in I-S02. Not independently verified.
- [I-S05] — [Mandatory multifactor authentication](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-mandatory-multifactor-authentication):
  checked 2026-12-08 as described in I-S05.
- [I-S06] — [Managed identities overview](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview):
  checked 2026-12-08 as described in I-S06.
- I-S07 to I-S13 are linked in the source table above.
