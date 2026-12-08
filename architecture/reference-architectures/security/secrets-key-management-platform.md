---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Secrets and key management platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployed |
| Version | 0.1 |
| Domain | Security; identity, networking, management and governance |
| Owner | Secrets and key platform owner, recommended; accountability unverified |
| Last reviewed | 2026-12-08; authoring review only |

## Business need and platform outcome

The [programme](../../../TODO.md) calls for reusable secrets and key
management. Recommend an Azure Key Vault-based platform capability with
explicit isolation, access and lifecycle boundaries for platform and
workload consumers (K-S01, K-S02). Workload teams retain responsibility for
their application integration, data classification and recovery needs.
The expected outcome is governed access to secrets and keys without embedding
credentials in source or unprotected configuration (K-S03); no
organisation-specific targets or approval have been supplied.

## Applicability and boundaries

Use when consumers need a managed secret or key interface and have defined
ownership and operational dependencies. Prefer supported non-secret
workload identity where suitable; a vault is not a substitute for identity
authorisation or a full application security design. Certificate lifecycle
may be an integration dependency, but certificate authority and issuance
design are out of scope. HSM, external key systems, customer-managed key
(CMK) integrations and service-specific encryption are variants requiring
separate capability and product verification, not promised interfaces.

Assume an existing tenant, authorised Azure scope, network and monitoring
services, accountable data owners and protected deployment state. Security,
identity and service owners must confirm these prerequisites, region, SKU,
quotas, licensing and compatibility. Missing inputs block selection and
onboarding. Existing estate, baseline and target configuration are unknown.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised platform and workload identities use vault management and secret/key data interfaces; versions, supported operations and clients TBD. No workload application design. | Vault and consumer owners; agreement unverified. |
| Variants and prerequisites | Recommended default of one vault per application, region and environment (K-S02); private network access where supported and appropriate. Consumer supplies classification, identity, operations, rotation, recovery and availability needs. HSM and CMK support unverified. | Vault, network, identity and data owners; support matrix missing. |
| Service expectations | Availability, support hours, rotation response, recovery time and recovery point targets TBD; no SLO agreed. | Platform service owner and consumers; agreement missing. |
| Ownership and boundaries | Vault platform manages configuration and operational service; secret/key owners authorise use and lifecycle; consumers test integrations; identity, network and monitoring teams provide dependencies. Provider boundary subject to service terms. | Recommended roles; operating agreement missing. |

## Requirements and traceability

Local IDs are recommended design requirements, not accepted organisation
requirements. Existing guardrails apply only within their documented scope.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| K-S01 | [Programme](../../../TODO.md), agreed 2026-12-08; [domain register](../../capabilities/azure-domain-register.yaml) v1. | Repository files read 2026-12-08; the security Key Vault module exists, with no policy controls and no Azure test. |
| K-S02 | [Microsoft secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault). | Checked 2026-12-08 for one vault per application, region and environment, least privilege, Azure RBAC over access policies, the private endpoint recommendation, soft delete and purge protection. Not an organisation requirement. |
| K-S03 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository files read 2026-12-08; intent is not evidence of enforcement. |
| K-S04 | [ADR catalogue](../../adrs/README.md), secrets and keys candidate; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), Recommended 2026-12-07. | Repository files read 2026-12-08; neither is an accepted Key Vault decision. |
| K-S05 | [Key Vault access control default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default) and [API version migration](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version). | Checked 2026-12-08 for retirement of earlier control plane API versions and minimum tool versions. |
| K-S06 | Microsoft [soft delete](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview), [network security](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security) and [secrets](https://learn.microsoft.com/en-us/azure/key-vault/secrets/about-secrets) pages. | Checked 2026-12-08 for retention and purge protection behaviour, what recovery does not restore, name reuse, trusted-service bypass, Network Security Perimeter and retrieval of expired secrets. |
| K-S07 | Microsoft [reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault) and [service limits](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits) pages. | Checked 2026-12-08 for recovery behaviour and transaction limits. |
| K-S08 | [Microsoft application secrets guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets). | Checked 2026-12-08 for the cost of extra vaults. |
| K-S09 | [Key Vault recovery](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery). | Checked 2026-12-08 for the irreversibility of purge protection. |

| Requirement ID | Recommended requirement and source | Target or acceptance | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| K-R01 | Isolate vaults and restrict access by use case and trust boundary (K-S02). | Agreed boundary and access matrix TBD. | K-D01; identity platform dependency. | Allowed/denied data and management operations; evidence missing. |
| K-R02 | Govern ownership, inventory, rotation, recovery and disposal (K-S03 GR-002, K-S04). | Lifecycle, retention and recovery targets TBD. | K-D02. | Inventory and restore/rotation exercise; evidence missing. |
| K-R03 | Control network and encrypted service paths (K-S03 GR-001/002). | Approved flows, TLS baseline and exceptions TBD. | K-D03; ADR-0001 Recommended. | Client DNS, allowed/denied paths and transport tests; evidence missing. |
| K-R04 | Provide availability and recovery appropriate to consumer impact (K-S01, K-S04). | Availability, RTO/RPO and dependency targets TBD. | K-D02, K-D04. | Failure and recovery exercise; evidence missing. |
| K-R05 | Provide auditable operations and consumer lifecycle interfaces (K-S01, K-S04). | Event, retention, support and interface versions TBD. | K-D01, K-D04. | Alert and onboarding/offboarding tests; evidence missing. |
| K-R06 | Plan throughput, limits and cost; apply metadata to taggable resources (K-S01, K-S03 GR-003). | Demand, latency, cost and allocation targets TBD. | K-D04. | Load and cost attribution review; evidence missing. |

| Artefact or record | Revision and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- |
| K-R01–K-R06, K-D01–K-D04 | This design v0.1; recommended local traceability. Component requirements are in the [Key Vault register](../../requirements/key-vault.yaml). | K-S01–K-S09 and tables below. | Vault architect; owner confirmation pending. |
| GR-001–GR-003 | Repository guardrail files, revision unrecorded. | K-R02, K-R03, K-R06; lifecycle table below. | Security and policy owners; coverage and revision pending. |
| ADR-0001 and secrets candidate | ADR-0001 Recommended, 2026-12-07; candidate in catalogue is not an ADR. | K-D02, K-D03. | Decision owners and acceptance evidence unverified. |
| Pattern, deployment and evidence | [Private Key Vault pattern](../../patterns/security/private-key-vault.md), module and single-service root exist. No tested revision or Azure evidence. | K-R01–K-R06. | Engineering and service owners to provide records. |

## Platform architecture

### Topology and flows

**Diagram placeholder:** create a logical and trust-boundary view
of consumer identities, Entra dependency, Azure management plane, separately
isolated vaults, private endpoint and DNS dependencies, monitoring and
recovery ownership. Show direction of management, secret/key operations,
telemetry and recovery flows; label recommended versus external services.
Editable source and rendered diagram do not yet exist.

1. An authorised operator uses the management interface to provision and
   configure a vault and its network and access boundaries; configuration
   does not itself prove a consumer has data-plane access.
2. An authorised consumer authenticates through the identity dependency and
   uses the vault's data interface over an approved path. Network reachability
   and access authorisation are separate checks. Secret values and key
   material must not be put into diagrams or evidence.
3. Lifecycle owners rotate or recover an item using agreed procedures;
   monitoring and security owners receive relevant events. Consumer
   compatibility, alert coverage and recovery behaviour need testing.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Vault boundary | Isolate secrets and keys, K-R01–K-R06. | Key Vault management and data interfaces; vault partition, region, SKU and version TBD. | Vault owner; no deployment evidence. |
| Identity and authorisation | Authenticate consumers and constrain data/management operations, K-R01, K-R05. | [Identity platform design](platform-identity-access.md); scoped grants, trust and lifecycle. | Identity and resource owners; interface unverified. |
| Network and DNS | Controlled client access, K-R03. | Private endpoint, DNS and service network settings where supported; public exceptions assessed separately. | Network/vault owners; configuration and reachability unverified. |
| Lifecycle and observability | Rotation, recovery, inventory and monitoring, K-R02, K-R04–K-R06. | Consumer dependencies, telemetry destination and recovery procedures. | Secret/key and monitoring owners; [runbook](../../runbooks/key-vault.md) untested. |

### Enterprise integration

| Integration | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Azure scope, placement, region and ownership. | Governance and vault owners agree boundaries and allocation. | Actual scope and placement unverified. |
| Identity | Management and data-plane identities, grants and emergency access. | Identity owner provides trust; resource owner approves access; consumer tests it. | Permissions and product support unverified. |
| Networking | Client paths, DNS, endpoint and public-access posture. | Network owner provides reachability; vault owner checks service settings; consumer tests resolution. | DNS, path and exception design missing. |
| Governance | Policy scope, tags, control exceptions and classification. | Governance defines standards and exception authority; service owner supplies classification. | Assignments, value catalogue and approval authority unverified. |
| Monitoring | Access and configuration events, retention and incident routing. | Monitoring operates collection; security responds; key owners investigate. | Event coverage and retention unverified. |

## Technical design and decisions

These are recommended community defaults informed by K-S02 and repository
guidance, not Microsoft mandates or accepted enterprise decisions. Microsoft
recommends one vault per application, region and environment (K-S02); adopt
this as the recommended default rather than a shared vault. Protect management and
data interfaces separately. Require explicit lifecycle and dependency plans
before onboarding keys or secrets; private networking alone is not
authorisation.

Also recommended from K-S02: use Azure role-based access control (RBAC) rather
than access policies, keep soft delete enabled with a retention period of 7 to
90 days, and enable purge protection. Retention defaults to 90 days and can be
set only when the vault is created. Purge protection is off by default and,
once enabled, cannot be disabled or overridden by anyone, including Microsoft
(K-S09). Retention values for each vault remain to be agreed.

**Warning: recovering a deleted vault does not restore everything (K-S06).**
Azure RBAC role assignments and Event Grid subscriptions are not restored and
must be recreated. The vault name cannot be reused until the retention period
expires.

Key Vault control plane API versions before `2026-02-01` retire on
27 February 2027; the data plane is not affected (K-S05). Engineering owners
must check the API versions used by deployment tools and other control plane
clients before then. Microsoft lists Azure CLI 2.90.0 or later and Az
PowerShell 16.3.0 or later. With the Terraform AzureRM provider, the provider
version determines the API version (K-S05), so check the provider and Azure
Verified Module versions each root uses, and check other tools separately.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| K-D01 | K-R01, K-R05 | Default to one vault per application, region and environment, and grant only required operations through Azure RBAC. Multiple vaults add management overhead but limit shared exposure. | Recommended; K-S02; no accepted ADR or access review. | Vault and security architects. |
| K-D02 | K-R02, K-R04 | Assign each item an owner and rotation, recovery and disposal plan; adopt CMK only for a documented need and supported integration. Added control brings availability and operational dependencies. | Recommended; K-S03, K-S04; no acceptance or exercise. | Key/data owners and vault operations. |
| K-D03 | K-R03 | Prefer supported private endpoints and disable public access where configurable, per GR-001 and Recommended ADR-0001; assess justified exceptions. Private DNS, connectivity and service integrations add complexity (repository judgement). Trusted-service bypass still applies with public access disabled (K-S06), so decide it explicitly. Also assess Network Security Perimeter: its Secured by perimeter mode overrides that bypass (K-S06). | Recommended; K-S02–K-S04, K-S06; no path or support test. | Network and vault owners. |
| K-D04 | K-R04–K-R06 | Define service tiers, telemetry, capacity and cost review with consumers before onboarding. Central operations improve consistency but create shared dependencies and cost. | Recommended; K-S01, K-S04; no targets or contract. | Vault service and operations owners. |

Consequential isolation, lifecycle and key-control choices need an ADR
through the repository owner. Exceptions require scope, rationale,
compensating controls, risk owner, approval evidence and expiry or review
date. None are recorded or approved.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| One shared vault | K-R01, K-D01 | Fewer resources to operate; concentrates access and blast radius. Not the recommended default without boundary review. |
| Segregated vaults | K-R01, K-D01 | Recommended default per application, region and environment; more lifecycle and configuration work. Extra vaults add no vault cost (K-S08), but private endpoints, logging and operations do. Boundaries remain to be agreed. |
| Private endpoint / justified public path | K-R03, K-D03 | Private path adds DNS and network dependencies (repository judgement); public path may be required by a supported integration but needs documented controls and exception. Verify exact service behaviour. |
| Provider-managed encryption / CMK | K-R02, K-D02 | CMK only for a documented need and supported service; key access, rotation and recovery become dependencies. Service-specific behaviours unverified. |

## Security and threat model

Assets include secret values, keys, vault configuration, identity grants and
audit records. Trust transitions include operator to management plane,
consumer to vault data plane and telemetry to the monitoring boundary.
Security owner must complete a formal threat model; no review or risk
acceptance has been supplied. Mitigations below are recommendations.

| Threat / risk ID | Requirements and controls | Recommended mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| K-T01: unauthorised secret read or key use | K-R01, K-R05; no vault access-specific guardrail. | Isolate vaults, scope operations, monitor access; vault and identity owners. | Allowed/denied and alert tests missing. | Compromised authorised identity remains; security acceptance unverified. |
| K-T02: loss, deletion or rotation failure interrupts consumers | K-R02, K-R04; GR-002. | Inventory dependencies, agree recovery and rehearse rotation with consumers; key owner. | Recovery, rollback and consumer tests missing. | Irrecoverable material or incompatible consumers may cause outage; risk owner and acceptance unverified. |
| K-T03: unintended public exposure or broken DNS | K-R03; GR-001. | Review network settings, approved private paths and DNS; network and vault owners. | Connectivity and denial tests missing. | Private path can fail and network controls do not replace authorisation; acceptance unverified. |
| K-T04: audit failure or leaked evidence | K-R05; GR-002. | Restrict telemetry and evidence access; never record secret values; security and monitoring owners. | Event coverage and handling review missing. | Privileged misuse and missing events remain; acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| K-R01–K-R06 | [Private Key Vault pattern](../../patterns/security/private-key-vault.md): guidance. | One vault per application, region and environment. | [Module](../../../infra/terraform/modules/security/key-vault/README.md) exists, with no policy controls and no Azure test; role assignments, alerts, rotation and recovery are outside it. |
| K-R03 | [VNet pattern](../../patterns/networking/virtual-network.md): buildable; module and root exist. | Potential network building block only; not a private endpoint or DNS solution. | Network owner must verify subnet, DNS and paths; no end-to-end network evidence. |

## Well-Architected Framework and evidence

Platform-level assessment only, not certification. Sources K-S02 and K-S05 to
K-S09 were checked on 2026-12-08 for the statements they support. SKU and
region availability, pricing, service level agreement values and other
product-specific behaviour still need primary-source verification.

| Pillar | Requirements, decisions and evidence | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | K-R02, K-R04, K-D02; no recovery test. | Vault, identity and network dependencies affect recovery; objectives TBD. Regional failover is Microsoft-triggered and is not available in every region. After failover the vault is read-only with limited actions, and recent changes can be lost because replication is asynchronous. Backups restore only to a vault in the same subscription and Azure geography (K-S07). | K-S02, K-S07. |
| Security | K-R01–K-R03, K-D01–K-D03; K-S02. | Isolation and private paths increase operational complexity; no live control evidence. | K-S02. |
| Cost Optimization | K-R06, K-D04; no cost baseline. | Private connectivity, monitoring and operations add cost; extra vaults add no vault cost. Pricing unverified. | K-S08; service pricing unverified. |
| Operational Excellence | K-R02, K-R05, K-D02, K-D04; [runbook](../../runbooks/key-vault.md) untested. | Central lifecycle oversight adds coordination and audit costs. | K-S02 for least privilege and isolation. |
| Performance Efficiency | K-R06, K-D04; no performance test. | Consumer request patterns need capacity testing against per-vault and per-subscription transaction limits (K-S07). | K-S07. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree vault boundary, access, network, ownership and recovery prerequisites. | Supply classification, identity, operations, dependencies, expected demand and tests. | Contract and approval missing. |
| Operations | Monitor access and configuration, capacity, cost and incidents; coordinate recovery. | Item owner rotates, reviews access and validates dependent consumers; network and identity owners support dependencies. | [Runbook](../../runbooks/key-vault.md) untested; thresholds and alerts TBD. |
| Change and transition | Assess version, client, key, network and permission impact; stage, communicate, test and set rollback triggers. | Test old/new access and coordinated cutover. | Plan and approvals missing; purged material cannot be restored, so agree replacement and recovery before change. Expired secrets can still be retrieved (K-S06). |
| Exceptions and deprecation | Review scoped exceptions, compensating controls and expiry; agree notice and retirement period. | Obtain authorised risk acceptance and migrate dependencies. | No approved exception or schedule. |
| Offboarding | Remove access, validate dependency removal and carry out authorised retention/disposal. Before deleting a vault, record its role assignments and event subscriptions, and note that its name stays reserved for the retention period (K-S06). | Confirm no remaining use and approve handover or disposal. | Retention, recovery and disposal evidence missing. |

## Deployment and guardrails

A [Key Vault module](../../../infra/terraform/modules/security/key-vault/README.md)
and [single-service root](../../../infra/terraform/examples/key-vault/README.md)
exist. They have mock-provider tests only: no policy controls and no Azure test.
No Terragrunt entrypoint exists.
The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding only. Future engineering must agree operator inputs, versions,
protected state/backend ownership and recovery. Do not put secret values in
source, plans, logs or evidence; Terraform state and plans can contain
sensitive data and need protected handling. Keep modules flat and independent
and compose across domains only in the reference landing-zone root.

| Requirement | Pattern and component | Root / entrypoint | Inputs and evidence |
| --- | --- | --- | --- |
| K-R01–K-R06 | [Private Key Vault pattern](../../patterns/security/private-key-vault.md) and module. | [Single-service root](../../../infra/terraform/examples/key-vault/README.md); landing zone is not runnable. | Scope, vault boundaries, identity, DNS, state and Azure tests unverified; engineering owner. |

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| K-R03, [GR-001](../../guardrails/GR-001-network-isolation.md): network isolation | No Key Vault check identified. | No Key Vault policy or test identified. | No Key Vault definition or assignment evidence identified. | [ACR public-access control](../../../infra/policy-as-code/ACR.md) is ACR-only; it does not prove vault private endpoint, DNS, flows or access. Network and policy owners need service-specific checks and path tests. |
| K-R02–K-R03, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption and secure credential use | No Key Vault check identified. | No Key Vault policy or test identified. | No Key Vault definition or assignment evidence identified. | ACR admin check is not vault encryption, TLS, identity or key-lifecycle coverage. Security, vault and policy owners must assess service settings and consumer paths. |
| K-R06, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): taggable resources | No Key Vault check identified. | No Key Vault policy or test identified. | No Key Vault definition or assignment evidence identified. | [ACR](../../../infra/policy-as-code/ACR.md) and [VNet](../../../infra/policy-as-code/VNet.md) tag checks are partial and resource-specific; verify vault tag support, values and allocation separately. Governance and policy owners. |

The [coverage register](../../guardrails/coverage.yaml) records no Key Vault
control for any guardrail. No commands were run for this document, no test
revision or result is recorded, nor is live
assignment or enforcement evidenced. Coordinate controls through the
repository owner; a matching ID alone is not coverage.

## Promotion gates and acceptance

Example gates only, subject to owner agreement; no approval is recorded.

| Gate | Required evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, sources, contract, traceability and open risks reviewed. | Vault architect and repository owner; outstanding. |
| Architecture approval | Decisions, threat model, exceptions and responsibilities accepted separately. | Architecture, security, identity, network and operations; all outstanding. |
| Deployable | Pattern, root, versions, controls, tests and operating arrangements reviewed. | Engineering, security and operations; all outstanding. |
| Environment verification | Separately authorised scope, path and access tests, live assignments and operational handover. | Environment owner and security; not requested or performed. |

Architecture approval, deployability and environment verification are
distinct; no environment deployment is a prerequisite for architecture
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
| K-O01 | K-R01–K-R06, K-D01–K-D04 | No accepted requirements, vault boundaries, contract, targets or decision authority. | Repository and vault owners. | Agree requirements, owners and ADR; date TBD. | Open |
| K-O02 | K-R01–K-R04, K-T01–K-T04 | Product support for integrations, threat model and residual risk unverified; network and recovery behaviour untested. | Security, vault and network owners. | Request evidence-verifier to check current primary sources; exercise controls and record acceptance; date TBD. | Open |
| K-O03 | K-R02, K-R04–K-R06 | No item lifecycle, recovery, telemetry, capacity or cost agreements. | Vault, key and consumer owners. | Agree and rehearse runbooks, objectives and allocation; date TBD. | Open |
| K-O04 | K-R01–K-R06, GR-001–GR-003 | Module untested in Azure; no service-specific controls, test revision or assignment evidence. | Engineering and policy owners via repository owner. | Define and test coverage; separately authorise any Azure validation. | Open |
| K-O05 | K-R01–K-R06 | Figure, service guide, selection guide and shared traceability model missing. | Architecture owner. | Request diagram and agree model and source-of-truth; date TBD. | Open |

## Related artefacts and sources

- [Private Key Vault pattern](../../patterns/security/private-key-vault.md),
  [runbook](../../runbooks/key-vault.md) and
  [Microsoft recommendations and our answer](../../recommendations/key-vault.md);
  Key Vault service guide and selection guide not present.
- [ADR catalogue](../../adrs/README.md), [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
  (Recommended), [domain register](../../capabilities/azure-domain-register.yaml),
  [GR-001](../../guardrails/GR-001-network-isolation.md),
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md),
  [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), and
  [identity platform design](platform-identity-access.md).
- No workload composition or deployment evidence identified.
- [Microsoft secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault):
  checked 2026-12-08 as described in K-S02.
- [Key Vault access control default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default):
  checked 2026-12-08 as described in K-S05. Other pages are linked in K-S05 to
  K-S08.
- [K-S09] — [Key Vault recovery](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery):
  checked 2026-12-08 as described in K-S09.
