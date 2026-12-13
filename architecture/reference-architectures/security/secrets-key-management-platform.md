---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Secrets and key management platform

This design describes how to run Azure Key Vault as a shared platform
capability for secrets (such as passwords and connection strings) and
cryptographic keys. Read it if you own the vault platform or a workload that
needs it. Production approval is pending. [Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance with component test evidence |
| Version | 0.1 |
| Domain | Security, identity, networking, management and governance |
| Owner | Secrets and key platform owner, recommended. Accountability unverified |
| Last reviewed | 2026-12-08, authoring review only |

## Start here

The module has passed component tests. Complete the
[promotion checks](#promotion-gates-and-acceptance) before production use.
For a recovery rehearsal, use an isolated vault with a unique name, dummy
data and purge protection enabled.

The [11 December 2026 deployment](../../../infra/tests/azure/key-vault/evidence-2026-12-11.md)
verified the vault settings, an approved private endpoint connection, delete
lock enforcement and correction of firewall bypass drift. The
[diagnostics run](../../../infra/tests/azure/key-vault/evidence-2026-12-11-diagnostics.md)
found 14 `AZKVAuditLogs` rows for the test vault. It used the subscription
owner's access. Private client DNS, consumer permissions, alert delivery,
rotation and recovery still need separate tests.

Follow these steps in order. The owners are recommended roles, not appointments.

1. Make the choices in
   [Decide before you create the vault](#decide-before-you-create-the-vault).
   Owner: vault service owner. Done when each value and its approver are
   recorded.
2. Read the [private Key Vault pattern](../../patterns/security/private-key-vault.md)
   and the [Key Vault standard](../../standards/key-vault.md). Owner: engineering.
   Done when you can meet every line marked No exception, and each other line
   you cannot meet has an exception your organisation has approved, within that
   line's Unless condition. If you cannot meet a No exception line, stop.
3. Prepare what the module does not create: resource group, tenant ID, private
   endpoint subnet, private DNS zone and its links, and a Log Analytics
   workspace. Give operators and deployment agents a private path. Agree the
   remote state backend, locking, state ownership and deployment permissions,
   which are not yet defined. Owners: network, monitoring and engineering. Done
   when each item exists or is approved.
4. In the
   [single-service root](../../../infra/terraform/examples/key-vault/README.md),
   run `terraform init -backend=false`, `terraform validate` and
   `terraform test`. Owner: engineering. Done when all pass. These tests do not
   contact Azure.
5. Configure the approved remote backend and run `terraform init` again before
   any plan or apply. Set `log_analytics_workspace_id` and `lock = {}`, then plan
   and apply in an authorised scope. Never commit state, plans or real IDs. Follow the
   [deployment steps](../../patterns/security/private-key-vault.md#build-it). Owner: engineering, with the
   environment owner. Done when the reviewed plan was applied and the vault,
   private endpoint, DNS zone group, diagnostic setting and lock exist.
6. Assign data roles at vault scope
   ([roles by task](#access-roles-k-d01)). The module assigns none, so nobody can
   read or write data until you do. Owners: identity and application owners.
   Done when each identity has only the role its task needs.
7. Test access. Owners: consumer, network and security. Done when:
   - the consumer reads a test secret over the approved private path
   - an unauthorised identity is refused
   - the vault name resolves to the private address from each client network
   - the access appears in the audit logs
8. Set up alerts, Defender, rotation and recovery from the
   [runbook](../../runbooks/key-vault.md). Owners: platform operator and item
   owners. Done when a test alert reaches a named responder, and rotation and
   recovery have been rehearsed.

> **Warning: deadline of 27 February 2027.** Check every tool that manages vaults
> for the [API version retirement](#control-plane-api-version-retirement).

## Business need and platform outcome

The [programme](../../../COVERAGE.md) calls for reusable secrets and key
management. We recommend an Azure Key Vault-based platform capability with
explicit isolation, access and lifecycle boundaries for platform and
workload consumers (K-S01, K-S02). Workload teams remain responsible for
their application integration, data classification and recovery needs.

The expected outcome is governed access to secrets and keys, without
credentials embedded in source or unprotected configuration (K-S03). No
organisation-specific targets or approval have been supplied.

## Applicability and boundaries

Use this design when consumers need a managed secret or key interface and have
defined ownership and operational dependencies. Where a workload identity can
connect without a secret and it is suitable and supported, prefer that. A vault
does not replace identity authorisation or a full application security design.

Certificate lifecycle may be an integration dependency, but certificate
authority and issuance design are out of scope. The following are variants that
need separate capability and product verification. They are not promised
interfaces:

- hardware security modules (HSMs)
- external key systems
- customer-managed key (CMK) integrations, where a service encrypts its data
  with a key you control
- service-specific encryption

This design assumes an existing tenant, authorised Azure scope, network and
monitoring services, accountable data owners and protected deployment state.
Security, identity and service owners must confirm these prerequisites, region,
SKU (pricing tier), quotas, licensing and compatibility. Missing inputs block
selection and onboarding. The existing estate, baseline and target
configuration are unknown.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised platform and workload identities use vault management interfaces and secret and key data interfaces. Versions, supported operations and clients TBD. No workload application design. | Vault and consumer owners. Agreement unverified. |
| Variants and prerequisites | Recommended default of one vault per application, region and environment, and per tenant in a multitenant application (K-S02). Private network access where supported and appropriate. Consumer supplies classification, identity, operations, rotation, recovery and availability needs. HSM and CMK support unverified. | Vault, network, identity and data owners. Support matrix missing. |
| Service expectations | Availability, support hours, rotation response, recovery time and recovery point targets TBD. No service level objective (SLO) agreed. | Platform service owner and consumers. Agreement missing. |
| Ownership and boundaries | The vault platform manages configuration and the operational service. Secret and key owners authorise use and lifecycle. Consumers test integrations. Identity, network and monitoring teams provide dependencies. The provider boundary is subject to service terms. | Recommended roles. Operating agreement missing. |

## Requirements and traceability

Local IDs are recommended design requirements, not accepted organisation
requirements. Existing guardrails apply only within their documented scope.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| K-S01 | [Programme](../../../COVERAGE.md), agreed 2026-12-08. | Repository files read 2026-12-08. The security Key Vault module exists, with partial policy controls (read 2026-12-09) and [component test evidence](#start-here). |
| K-S02 | [Microsoft secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault). | Checked 2026-12-08 for one vault per application, region and environment, least privilege, Azure RBAC over access policies, the private endpoint recommendation, soft delete, purge protection, per-tenant vaults, TLS versions, audit logging, alerts, Defender and backup. Not an organisation requirement. |
| K-S03 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository files read 2026-12-08. Intent is not evidence of enforcement. |
| K-S04 | [ADR catalogue](../../standards/decisions/README.md), secrets and keys candidate. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), Recommended 2026-12-07. | Repository files read 2026-12-08. Neither is an accepted Key Vault decision. |
| K-S05 | [Key Vault access control default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default) and [API version migration](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version). | Checked 2026-12-08 for retirement of earlier control plane API versions, minimum tool versions, the new default access model and how to find callers. |
| K-S06 | Microsoft [soft delete](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview), [network security](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security) and [secrets](https://learn.microsoft.com/en-us/azure/key-vault/secrets/about-secrets) pages. | Checked 2026-12-08 for retention and purge protection behaviour, retention set only at creation, what recovery does not restore, name reuse, trusted-service bypass, Network Security Perimeter and retrieval of expired secrets. |
| K-S07 | Microsoft [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault) and [service limits](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits) pages. | Checked 2026-12-08 for failover, backup and recovery behaviour and transaction limits. |
| K-S08 | [Microsoft application secrets guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets). | Checked 2026-12-08 for the cost of extra vaults. |
| K-S09 | [Key Vault recovery](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery). | Checked 2026-12-08 for the irreversibility of purge protection. |

| Requirement ID | Recommended requirement and source | Target or acceptance | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| K-R01 | Isolate vaults and restrict access by use case and trust boundary (K-S02). | Agreed boundary and access matrix TBD. | K-D01. Identity platform dependency. | Allowed and denied data and management operations. Evidence missing. |
| K-R02 | Govern ownership, inventory, rotation, recovery and disposal (K-S03 GR-002, K-S04). | Lifecycle, retention and recovery targets TBD. | K-D02. | Inventory, restore and rotation exercise. Evidence missing. |
| K-R03 | Control network and encrypted service paths (K-S03 GR-001/002). | Approved flows and exceptions TBD. Pin clients to TLS (Transport Layer Security) 1.2 or 1.3 (K-S02). No module setting or check enforces it. | K-D03. ADR-0001 Recommended. | Client DNS, allowed and denied paths and transport tests. Evidence missing. |
| K-R04 | Provide availability and recovery appropriate to consumer impact (K-S01, K-S04). | Availability, recovery time objective (RTO), recovery point objective (RPO) and dependency targets TBD. | K-D02, K-D04. | Failure and recovery exercise. Evidence missing. |
| K-R05 | Provide auditable operations and consumer lifecycle interfaces (K-S01, K-S04). | Event, retention, support and interface versions TBD. | K-D01, K-D04. | Alert, onboarding and offboarding tests. Evidence missing. |
| K-R06 | Plan throughput, limits and cost. Apply metadata to taggable resources (K-S01, K-S03 GR-003). | Demand, latency, cost and allocation targets TBD. | K-D04. | Load and cost attribution review. Evidence missing. |

| Artefact or record | Revision and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- |
| K-R01–K-R06, K-D01–K-D04 | This design v0.1. Recommended local traceability. Component requirements are in the [Key Vault standard](../../standards/key-vault.md). | K-S01–K-S09 and tables below. | Vault architect. Owner confirmation pending. |
| GR-001–GR-003 | Repository guardrail files, revision unrecorded. | K-R02, K-R03, K-R06. Lifecycle table below. | Security and policy owners. Coverage and revision pending. |
| ADR-0001 and secrets candidate | ADR-0001 Recommended, 2026-12-07. The candidate in the catalogue is not an ADR. | K-D02, K-D03. | Decision owners and acceptance evidence unverified. |
| Pattern, deployment and evidence | [Private Key Vault pattern](../../patterns/security/private-key-vault.md), module and single-service root exist. See the [test evidence and limits](#start-here). | K-R01–K-R06. | Engineering and service owners to provide records. |

## Platform architecture

### Topology and flows

**Logical view.** Guidance only, 12 December 2026. The vault is outside the subnet. Clients resolve its name, obtain a token and reach the data plane over Private Link. The management plane, audit and optional recovery are separate paths.
[Editable source](../../diagrams/secrets-key-management-platform-logical.mmd). Rendered visual review pending.

```mermaid
flowchart LR
  operator["External: vault operator"]
  consumer["External: workload"]
  entra["Microsoft Entra ID"]
  dns["External: private DNS"]
  subgraph net["Virtual network"]
    pe["Private endpoint"]
  end
  subgraph service["Azure service boundary"]
    vault["Azure Key Vault"]
  end
  monitor["External: approved monitoring destination"]
  restore["Optional: separately protected recovery vault"]
  operator -->|"configure via management plane"| vault
  consumer -->|"request token"| entra
  consumer -->|"resolve vault name"| dns
  consumer -->|"authorised data request"| pe
  pe -->|"Private Link"| vault
  vault -->|"audit records"| monitor
  vault -.->|"approved object backup and restore"| restore
```

A private endpoint is a private IP address in your virtual network that
connects to the vault. The data plane is the interface for reading and using
secrets and keys. The management (control) plane creates and configures the
vault.

1. An authorised operator uses the management interface to create and configure
   a vault and its network and access boundaries. This configuration does not
   prove that a consumer has data-plane access.
2. An authorised consumer authenticates through the identity dependency and
   uses the vault's data interface over an approved path. Check network
   reachability and access authorisation separately. Do not put secret values or
   key material in diagrams or evidence.
3. Lifecycle owners rotate or recover an item using agreed procedures.
   Monitoring and security owners receive relevant events. Test consumer
   compatibility, alert coverage and recovery behaviour.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Vault boundary | Isolate secrets and keys, K-R01–K-R06. | Key Vault management and data interfaces. Vault partition, region, SKU and version TBD. | Vault owner. Client access still needs testing. |
| Identity and authorisation | Authenticate consumers and constrain data/management operations, K-R01, K-R05. | [Identity platform design](platform-identity-access.md). Scoped grants, trust and lifecycle. | Identity and resource owners. Interface unverified. |
| Network and DNS | Controlled client access, K-R03. | Private endpoint, DNS and service network settings where supported. Public exceptions are assessed separately. | Network and vault owners. Configuration and reachability unverified. |
| Lifecycle and observability | Rotation, recovery, inventory and monitoring, K-R02, K-R04–K-R06. | Consumer dependencies, telemetry destination and recovery procedures. | Secret, key and monitoring owners. [Runbook](../../runbooks/key-vault.md) untested. |

### Enterprise integration

| Integration | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Azure scope, placement, region and ownership. | Governance and vault owners agree boundaries and allocation. | Actual scope and placement unverified. |
| Identity | Management and data-plane identities, grants and emergency access. | Identity owner provides trust. Resource owner approves access. Consumer tests it. | Permissions and product support unverified. |
| Networking | Client paths, DNS, endpoint and public-access posture. With public access off, operators and deployment agents also need a private path to add or rotate secrets and keys. | Network owner provides reachability. Vault owner checks service settings. Consumer tests resolution. | DNS, path and exception design missing. |
| Governance | Policy scope, tags, control exceptions and classification. | Governance defines standards and exception authority. Service owner supplies classification. | Assignments, value catalogue and approval authority unverified. |
| Monitoring | Access and configuration events, retention and incident routing. Audit logging is off until you configure it. | Monitoring operates collection. Security responds. Key owners investigate. | Event coverage and retention unverified. |

## Technical design and decisions

These are recommended community defaults informed by K-S02 and repository
guidance. They are not Microsoft mandates or accepted enterprise decisions.
The [Key Vault standard](../../standards/key-vault.md) is the full list of lines
a vault must meet. A private network path alone is not authorisation. Protect
management and data interfaces separately. Require explicit lifecycle and
dependency plans before onboarding keys or secrets.

### Decide before you create the vault

Soft delete keeps a deleted vault or item recoverable for a set number of days.
Purge protection stops anyone permanently deleting it before those days end.

| Choice | Recommendation and limits | Recommended owner |
| --- | --- | --- |
| Boundary | One vault per application, region and environment, and per tenant in a multitenant application (K-S02), rather than a shared vault. | Vault and security architects. |
| Soft delete and retention days | Keep soft delete enabled (K-S02). Retention is 7 to 90 days, default 90. **Set only when the vault is created** (K-S06). The standard uses 90 unless your organisation chooses less. | Vault service owner, with security and data owners. |
| Purge protection | On. It is off by default in Azure (K-S06) and on by default in the module. **Once enabled, nobody, including Microsoft, can disable or override it** (K-S09). Off only for a throwaway test vault, decided before creation. | Vault service owner, with security owner. |
| Name | Globally unique, 3 to 24 characters. A deleted vault can hold its name (see below). | Platform operator. |
| Region | Region affects [regional failure behaviour](#regional-failure-and-backup). Your organisation supplies it. | Governance and vault owners. |

Retention values for each vault remain to be agreed.

> **Warning: recovering a deleted vault does not restore everything (K-S06).**
> Azure RBAC role assignments and Event Grid subscriptions are not restored and
> must be recreated. The vault name cannot be reused until the retention period
> ends, or until someone purges the vault where purge protection is off (K-S09).

### Access roles (K-D01)

Use Azure role-based access control (RBAC) rather than the legacy access
policies (K-S02). Grant the narrowest
[built-in data role](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)
that works, at vault scope.

| Task | Example role |
| --- | --- |
| Application reads secrets | `Key Vault Secrets User` |
| Item owner manages secrets | `Key Vault Secrets Officer` |
| Application uses keys | `Key Vault Crypto User` |
| Service encrypts with a customer-managed key | `Key Vault Crypto Service Encryption User` |
| Item owner manages keys or certificates | `Key Vault Crypto Officer` or `Key Vault Certificates Officer` |

`Key Vault Contributor` manages the vault and gives no data access.

### Network choices (K-D03)

- Use a private endpoint and turn public network access off (K-S02, GR-001). The
  standard allows firewall rules or a network security perimeter only with an
  approved GR-001 exception.
- The trusted-service bypass lets listed Microsoft services through the vault
  firewall, even with public access off (K-S06). Keep it off. Turn it on only
  with an approved exception that names the listed service that needs it
  (a repository choice).
- A network security perimeter is a logical network boundary around platform
  services (K-S06). In the default Transition access mode, traffic that matches
  no perimeter rule is not denied by the perimeter. It falls back to the vault's
  own settings. Perimeter allow rules still admit traffic, even with public
  access off
  ([transition guidance](https://learn.microsoft.com/en-us/azure/private-link/network-security-perimeter-transition)).
  The K-S06 network security page says `publicNetworkAccess` controls public
  access in this mode, so the two pages conflict for allow rules.
- In Enforced mode, or with `publicNetworkAccess` set to `SecuredByPerimeter` on
  an associated vault, only perimeter rules govern public traffic. The
  trusted-service bypass does not apply unless a rule admits the service.
  Private endpoint traffic is unaffected (K-S06 and the transition guidance).
- Assess a network security perimeter for your vaults. No perimeter is designed
  here.

### Logging, protection and backup

> **Warning: a vault can have no audit trail.** Audit logging is off until
> configured. The vault module creates no diagnostic setting. The
> [single-service root](../../../infra/terraform/examples/key-vault/README.md)
> adds one, through the diagnostic-setting module, only when you set
> `log_analytics_workspace_id`. Leave the vault module's own
> `diagnostic_settings` empty, so one vault does not get two settings.

- Send audit logs (`AuditEvent`) to a monitored workspace. Alert on access
  failures and deletions (K-S02), and on backup and restore operations.
- Put a `CanNotDelete` lock on the vault. The standard allows no exception, and
  the module sets none by default.
- Turn on
  [Microsoft Defender for Key Vault](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-key-vault-introduction),
  which is paid. The standard's only exception is a non-production environment
  where the security owner accepts the risk.
- Record a backup decision for each vault. Microsoft's pages conflict: the
  secure Key Vault guidance says to enable backup (K-S02), while the
  [backup page](https://learn.microsoft.com/en-us/azure/key-vault/general/backup)
  limits secret backup to a critical business need. An independently restored
  key remains usable even if the original is disabled or deleted. A backup
  copy cannot be revoked. Restrict backup and restore permissions separately
  from routine cryptographic operations and alert on their use.

### Control plane API version retirement

> **Warning: Key Vault control plane API versions before `2026-02-01` retire on
> 27 February 2027 (K-S05).** After that date, vaults still exist but can be
> managed only with `2026-02-01` or later. Microsoft gives no extension. The data
> plane is not affected.

Engineering owners must check all deployment tools and other control plane
clients before then:

1. Search code, templates and scripts for Key Vault API versions. Use audit logs
   to find recent callers, as the
   [migration page](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version)
   describes. No matching log entry does not prove you are unaffected.
2. Upgrade to Azure CLI 2.90.0 or later and Az PowerShell 16.3.0 or later. These
   support the required API version.
3. For Terraform, check provider and Azure Verified Module versions for each
   root. With the AzureRM provider, the provider version determines the API
   version (K-S05). This repository's module creates the vault with `2026-02-01`
   through the AzAPI provider, so that call is not affected. Check other tools
   separately.

New vaults created with API version `2026-02-01` or later use Azure RBAC unless
set otherwise. Existing vaults keep their model. A template that still needs
access policies for a new vault must set `enableRbacAuthorization` to `false`
(K-S05). This design does not recommend access policies.

### Decision table

| Decision ID | Requirements | Choice, rationale and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| K-D01 | K-R01, K-R05 | Default to one vault per application, region and environment, and per tenant in a multitenant application. Grant only required operations through Azure RBAC. Multiple vaults add management overhead but limit shared exposure. | Recommended. K-S02. No accepted ADR or access review. | Vault and security architects. |
| K-D02 | K-R02, K-R04 | Assign each item an owner and a rotation, recovery and disposal plan. Record a backup decision for each vault. Decide whether a consumer needs its own multiregion design. Adopt CMK only for a documented need and supported integration. Added control brings availability and operational dependencies. | Recommended. K-S02, K-S03, K-S04, K-S07. No acceptance or exercise. | Key and data owners and vault operations. |
| K-D03 | K-R03 | Prefer supported private endpoints and disable public access where configurable, per GR-001 and Recommended ADR-0001. Keep the trusted-service bypass off unless an approved exception applies. Assess justified exceptions. Private DNS, connectivity and service integrations add complexity (repository judgement). | Recommended. K-S02–K-S04, K-S06. No path or support test. | Network and vault owners. |
| K-D04 | K-R04–K-R06 | Define service tiers, telemetry, capacity and cost review with consumers before onboarding. Central operations improve consistency but create shared dependencies and cost. | Recommended. K-S01, K-S04. No targets or contract. | Vault service and operations owners. |

Consequential isolation, lifecycle and key-control choices need an architecture
decision record (ADR) through the repository owner. Exceptions require scope,
rationale, compensating controls, risk owner, approval evidence and an expiry or
review date. None are recorded or approved.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| One shared vault | K-R01, K-D01 | Fewer resources to operate, but concentrates access and the effect of a compromise or failure. Not the recommended default without boundary review. |
| Segregated vaults | K-R01, K-D01 | Recommended default per application, region and environment, with more lifecycle and configuration work. Extra vaults add no vault cost (K-S08), but private endpoints, logging and operations do. Boundaries remain to be agreed. |
| Private endpoint / justified public path | K-R03, K-D03 | A private path adds DNS and network dependencies (repository judgement). A supported integration may require a public path, which needs documented controls and an exception. Verify exact service behaviour. |
| Provider-managed encryption / CMK | K-R02, K-D02 | Use CMK only for a documented need and supported service. Key access, rotation and recovery become dependencies. Service-specific behaviours unverified. |

## Security and threat model

Assets include secret values, keys, vault configuration, identity grants and
audit records. Trust transitions include operator to management plane,
consumer to vault data plane and telemetry to the monitoring boundary.
The security owner must complete a formal threat model. No review or risk
acceptance has been supplied. Mitigations below are recommendations.

| Threat / risk ID | Requirements and controls | Recommended mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| K-T01: unauthorised secret read or key use | K-R01, K-R05. GR-005 applies to least privilege. Its RBAC flag does not prove effective access. | Isolate vaults, scope operations and monitor access. Restrict backup and restore rights and alert on their use, because a backup copy cannot be revoked. Vault and identity owners. | Allowed, denied and alert tests missing. | A compromised authorised identity remains. Security acceptance unverified. |
| K-T02: loss, deletion or rotation failure interrupts consumers | K-R02, K-R04. GR-002. | Inventory dependencies, agree recovery and rehearse rotation with consumers. Key owner. | Recovery, rollback and consumer tests missing. | Irrecoverable material or incompatible consumers may cause an outage. Risk owner and acceptance unverified. |
| K-T03: unintended public exposure or broken DNS | K-R03. GR-001. | Review network settings, approved private paths and DNS. Network and vault owners. | Connectivity and denial tests missing. | The private path can fail, and network controls do not replace authorisation. Acceptance unverified. |
| K-T04: audit failure or leaked evidence | K-R05. GR-002. | Turn on audit logging. Restrict telemetry and evidence access. Never record secret values. Security and monitoring owners. | Event coverage and handling review missing. | Privileged misuse and missing events remain. Acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| K-R01–K-R06 | [Private Key Vault pattern](../../patterns/security/private-key-vault.md): buildable. | One vault per application, region and environment. | [Module](../../../infra/terraform/modules/security/key-vault/README.md) exists, with [partial policy controls](../../../infra/policy-as-code/KeyVault.md) and [component test evidence](#start-here). Role assignments, alerts, rotation and recovery are outside it. Audit logging is off unless the root is given `log_analytics_workspace_id`, so set it for production. |
| K-R03 | [VNet pattern](../../patterns/networking/virtual-network.md): buildable. Module and root exist. | Potential network building block only. It is not a private endpoint or DNS solution. | Network owner must verify subnet, DNS and paths. No end-to-end network evidence. |

## Well-Architected Framework and evidence

This is a platform-level assessment only, not certification. Sources K-S02 and
K-S05 to K-S09 were checked on 2026-12-08 for the statements they support. SKU
and region availability, pricing, service level agreement values and other
product-specific behaviour still need primary-source verification.

| Pillar | Requirements, decisions and evidence | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | K-R02, K-R04, K-D02. No recovery test. | Vault, identity and network dependencies affect recovery. Objectives TBD. Microsoft-managed regional failover is delayed and best effort (see below). | K-S02, K-S07. |
| Security | K-R01–K-R03, K-D01–K-D03. K-S02. | Isolation and private paths increase operational complexity. The test covered lock enforcement and firewall bypass drift. | K-S02. |
| Cost Optimization | K-R06, K-D04. No cost baseline. | Private connectivity, monitoring and operations add cost. Extra vaults add no vault cost. Pricing unverified. | K-S08. Service pricing unverified. |
| Operational Excellence | K-R02, K-R05, K-D02, K-D04. [Runbook](../../runbooks/key-vault.md) untested. | Central lifecycle oversight adds coordination and audit costs. | K-S02 for least privilege and isolation. |
| Performance Efficiency | K-R06, K-D04. No performance test. | Test consumer request patterns against per-vault and per-subscription transaction limits (K-S07). | K-S07. |

### Regional failure and backup

- Only Microsoft triggers its managed failover, to a paired region in the same
  geography. It is likely to come after a significant delay and is best effort
  (K-S07).
- The vault might be unavailable for several hours, or longer, until failover
  (K-S07).
- Brazil South, Brazil Southeast, West US 3 and unpaired regions have no
  Microsoft-managed cross-region replication or failover (K-S07).
- Replication is asynchronous, so recent changes can be lost. After failover
  the vault is read-only with limited actions (K-S07).
- Consumers whose targets this cannot meet need separate regional vaults, kept
  consistent with backup and restore, and their own application failover
  (K-S07). This design does not include one.
- Backups restore only to a vault in the same subscription and Azure geography
  (K-S07). They are encrypted blobs, not portable plaintext recovery exports.
- The [backup page](https://learn.microsoft.com/azure/key-vault/general/backup)
  states that each key, secret or certificate must be backed up individually.
  There is no single vault-wide backup operation. More than 500 past versions
  of an object are not supported for backup. Rotation during a backup may
  produce inconsistent snapshots and throttling can fail the operation.
- For a critical recovery design, inventory the object versions and consuming
  services, coordinate rotation, record failed objects, protect the backup
  location from the routine vault operators, and rehearse a restore and a
  consumer transaction. A different subscription or geography needs a separate
  supported recovery design. Do not promise a vault-wide consistent restore.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree vault boundary, access, network, ownership and recovery prerequisites. | Supply classification, identity, operations, dependencies, expected demand and tests. | Contract and approval missing. A private path for loading the first secret or key must exist. |
| Operations | Monitor access and configuration, capacity, cost and incidents. Coordinate recovery. | Item owner rotates, reviews access and validates dependent consumers. Network and identity owners support dependencies. | [Runbook](../../runbooks/key-vault.md) untested. Thresholds and alerts TBD. |
| Change and transition | Assess version, client, key, network and permission impact. Stage, communicate, test and set rollback triggers. | Test old and new access and coordinated cutover. | Plan and approvals missing. Purged material cannot be restored, so agree replacement and recovery before change. An expiry date does not stop retrieval (see below). |
| Exceptions and deprecation | Review scoped exceptions, compensating controls and expiry. Agree notice and retirement period. | Obtain authorised risk acceptance and migrate dependencies. | No approved exception or schedule. |
| Offboarding | Remove access, validate dependency removal and carry out authorised retention and disposal. Before deleting a vault, record its role assignments and event subscriptions. Its name stays reserved for the retention period, or until purge where purge protection is off (K-S06, K-S09). | Confirm no remaining use and approve handover or disposal. | Retention, recovery and disposal evidence missing. |

> **Warning: an expiry date does not revoke access.** Expired secrets can still
> be retrieved (K-S06). Alert before expiry and rotate. To retire or contain an
> exposed secret, revoke the old credential at the target system and disable the
> secret version. See the runbook's
> [expiry and rotation](../../runbooks/key-vault.md#expiry-and-rotation) and
> [secret compromise](../../runbooks/key-vault.md#secret-compromise) steps. For
> keys, do not disable first. Follow
> [key compromise](../../runbooks/key-vault.md#key-compromise).

## Deployment and guardrails

A [Key Vault module](../../../infra/terraform/modules/security/key-vault/README.md)
and [single-service root](../../../infra/terraform/examples/key-vault/README.md)
have mock-provider tests and [Azure test evidence](#start-here).
[Policy controls](../../../infra/policy-as-code/KeyVault.md) cover selected
settings. The tests do not establish live policy assignment.

The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
runs a documented networking subset. It does not compose Key Vault.
Vault engineering must agree operator inputs, versions,
protected state and backend ownership, and recovery. Do not put secret values in
source, plans, logs or evidence. Terraform state and plans can contain
sensitive data and need protected handling. Keep modules flat and independent.
Compose across domains only in the reference landing-zone root.

| Requirement | Pattern and component | Root / entrypoint | Inputs and evidence |
| --- | --- | --- | --- |
| K-R01–K-R06 | [Private Key Vault pattern](../../patterns/security/private-key-vault.md) and module. | [Single-service root](../../../infra/terraform/examples/key-vault/README.md). The landing zone runs its networking subset and does not compose this vault. | Verify the target scope, identity, DNS and state. See [component evidence](#start-here). Engineering owner. |

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| K-R03, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): network isolation | `CKV_AAC_KV_001`: public network access disabled. | Matching rule and unit tests. | Definition exists, defaults to Audit, not assigned. | Partial. It does not prove vault private endpoint, DNS, flows or access. Network and policy owners need path tests. |
| K-R02–K-R03, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encryption and secure credential use | No Key Vault GR-002 check. | No Key Vault GR-002 rule or test. | No Key Vault GR-002 definition. | Nothing checks vault encryption, TLS or key lifecycle. Security, vault and policy owners must assess service settings and consumer paths. |
| K-R06, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): taggable resources | `CKV_AAC_KV_003`: four tags on the vault and private endpoint. | Matching rule and unit tests. | Definition exists, defaults to Audit, not assigned. | Partial. Approved values and allocation are not checked. Governance and policy owners. |

The [coverage register](../../standards/all-resources/coverage.yaml) records
partial Key Vault controls for GR-001, GR-003, GR-005 and GR-006, and none for GR-002.
[Requirement controls](../../../infra/policy-as-code/KeyVault.md#requirement-controls)
also check the firewall bypass, role-based access control and purge protection on
a plan. No commands were run for this document review. The linked Azure test
and diagnostics evidence record component results. They do not prove live
Azure Policy assignment or consumer-path enforcement. Coordinate controls through the repository owner. A matching ID alone
is not coverage.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| K-R01/05, K-T01 | [GR-005](../../standards/all-resources/GR-005-least-privilege.md), KV-STD-004 | CKV_AAC_KV_005 and matching OPA/Azure Policy check RBAC enabled. Verify grants, inheritance and elevation separately. |
| K-R02/04, K-T02 | [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) and [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), KV-STD-005 | CKV_AAC_KV_006 checks purge protection. Count duplicate flag evidence once. Rotation, expiry, independent recovery and consumer tests remain unproved. |
| K-R05/06, K-T04 | [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Approve locations and retention, verify audit delivery, authorised changes and drift. No live assignment is proved. |
| K-R01–K-R06 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) and [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review consumer authentication and supported configuration. Reuse [Key Vault coverage](../../../infra/policy-as-code/KeyVault.md) for exact resource matches and gaps. |

## Promotion gates and acceptance

These are example gates only, subject to owner agreement. No approval is recorded.

| Gate | Required evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, sources, contract, traceability and open risks reviewed. | Vault architect and repository owner. Outstanding. |
| Architecture approval | Decisions, threat model, exceptions and responsibilities accepted separately. | Architecture, security, identity, network and operations. All outstanding. |
| Deployable | Pattern, root, versions, controls, tests and operating arrangements reviewed. | Engineering, security and operations. All outstanding. |
| Environment verification | Separately authorised scope, path and access tests, live assignments and operational handover. | Environment owner and security. Not requested or performed. |

Architecture approval, deployability and environment verification are
distinct. No environment deployment is a prerequisite for architecture
approval or general deployability.

## Validation checklist

- [ ] Confirm source-of-truth, requirement targets, decisions and owner.
- [ ] Agree contract, vault boundaries, integrations and interfaces.
- [ ] Complete threat model, test controls and accept residual risks.
- [ ] Verify five-pillar trade-offs and primary product sources.
- [ ] Verify patterns, roots, control lifecycle and versioned test evidence.
- [ ] Exercise onboarding, rotation, recovery, change and offboarding.
- [ ] Agree gates and record separate reviewer decisions.

## Open items

| ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| K-O01 | K-R01–K-R06, K-D01–K-D04 | No accepted requirements, vault boundaries, contract, targets or decision authority. | Repository and vault owners. | Agree requirements, owners and ADR. Date TBD. | Open |
| K-O02 | K-R01–K-R04, K-T01–K-T04 | Product support for integrations, threat model and residual risk unverified. Network and recovery behaviour untested. | Security, vault and network owners. | Request evidence-verifier to check current primary sources. Exercise controls and record acceptance. Date TBD. | Open |
| K-O03 | K-R02, K-R04–K-R06 | No item lifecycle, recovery, telemetry, capacity or cost agreements. | Vault, key and consumer owners. | Agree and rehearse runbooks, objectives and allocation. Date TBD. | Open |
| K-O04 | K-R01–K-R06, GR-001–GR-003 | [Component tests](#start-here) covered settings, drift, the delete lock and audit ingestion. | Engineering and policy owners | Verify effective policy assignments, client access, alert delivery and recovery in the target environment. | Open |
| K-O05 | K-R01–K-R06 | Logical source and deployment drawing exist. Rendered inspection, service guide, selection guide and shared traceability model remain open. | Architecture owner. | Inspect existing views and agree the traceability model and source of truth. Date TBD. | Open |
| K-O06 | K-R05, K-D04 | Control plane API versions before `2026-02-01` retire on 27 February 2027. Other tooling has not been checked. | Engineering owners. | Follow [the retirement checks](#control-plane-api-version-retirement) before 27 February 2027. | Open |

## Related artefacts and sources

- [Private Key Vault pattern](../../patterns/security/private-key-vault.md),
  [runbook](../../runbooks/key-vault.md) and
  [Key Vault standard](../../standards/key-vault.md), including
  [Microsoft recommendations and our answer](../../standards/key-vault.md#also-advised-by-microsoft).
  No Key Vault service guide or selection guide is present.
- [ADR catalogue](../../standards/decisions/README.md), [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
  (Recommended),
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md),
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), and
  [identity platform design](platform-identity-access.md).
- Component deployment evidence is linked in Start here. No integrated workload composition or consumer-path evidence is established.
- [Microsoft secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault):
  checked 2026-12-08 as described in K-S02.
- [Key Vault access control default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default):
  checked 2026-12-08 as described in K-S05. Other pages are linked in K-S05 to
  K-S08.
- [K-S09] — [Key Vault recovery](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery):
  checked 2026-12-08 as described in K-S09.
