---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Container Apps technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not verified end-to-end |
| Version | 0.1 |
| Domain | Containers, with networking, identity, security and governance dependencies |
| Owner | Platform owner unverified |
| Last reviewed | 2026-12-08. Review findings applied against Microsoft Learn. No independent review |

## Start here

This is a recommended design for a shared platform that runs containers on Azure
Container Apps. Use it if your teams want containers without operating
Kubernetes. The proposed service has no deployment or approval evidence.

Four terms matter:

- An **environment** is a secure boundary around a group of apps and jobs.
- An **app** runs containers, and a **replica** is one running instance of it.
- A **job** is a non-interactive task.
- A **workload profile** sets the compute an app runs on. Consumption is billed
  by use. Dedicated is billed by instance.

The environment is the key decision, because several of its settings can never be
changed. Settle these in order, before you create one:

1. Confirm consumers, region and quota. Ask the platform owner.
2. Fix the [settings that cannot change](#topology-and-flows). Ask the platform
   and network owners.
3. Record a GR-001 exception for the internal baseline, or choose the private
   endpoint variant. Ask the guardrail owner.
4. Design the subnet, private name resolution and outbound rules. Ask the network
   and DNS owners.
5. Decide identity, ingress authentication, secrets and logs. Ask the identity,
   security and operations owners.
6. Agree service targets, cost budget and recovery. Ask the platform, operations
   and governance owners.

The [Container Apps pattern](../../patterns/containers/containerapps-standard.md) covers the private endpoint variant.
Its Terraform example uses an external environment with public network access disabled.
The network owner still needs to verify subnet capacity, private name resolution and outbound destinations.
Meet the [Container Apps resource standard](../../standards/container-apps.md) or
record an approved exception. Your organisation approves it. The standards for
all resources also apply.

A first environment works when these tests pass. Azure tests have not run.

| Test | Passing result |
| --- | --- |
| Name resolution | Every client network resolves app names to the internal address. |
| Exposure | A private client succeeds. An internet client cannot connect. |
| Transport | A plain HTTP request is not served by the app. A redirect to HTTPS is acceptable only if the security owner agrees. |
| Egress | Allowed destinations work, others fail where filtering is required, and the environment stays healthy. |
| Identity | Image pull and secret read work without passwords. Other identities are denied. |
| Release | The running image matches the recorded digest, and the previous release can be restored. |
| Logs | App and platform logs arrive at the destination. |
| Scaling | An app without ingress starts again after idle, and load stays within quota. |
| Zones | The environment is zone redundant. Production apps have at least two minimum replicas, as the resource standard requires, or the workload owner records that lower availability or scale to zero is acceptable. Three for apps with ingress is advice (CONTAINERAPPS-MS-002). |

## Business need and platform outcome

The programme request asks for a reusable Azure Container Apps platform
architecture (SRC-001). The recommended outcome is a managed serverless container
service with a clear consumer and operating contract. This is not a workload,
application or data design. Business sponsor, current baseline, future
deployment and success measures are unverified.

## Applicability and boundaries

Consider this platform for consumers who want managed serverless containers.
Evaluate [AKS](azure-kubernetes-service-platform.md) when a Kubernetes-facing
platform contract or specific controls are needed. Neither is approved. Ingress
(how requests reach an app) and scaling are platform capabilities to assess. They
are not a workload's chosen traffic or scale design. Builds, application logic,
data stores and consumer-specific service levels are outside this design.

This design assumes enterprise owners can supply landing-zone placement,
identity, network, DNS, registry, telemetry and support. Validate each
assumption before onboarding. Region, service variant, traffic, classification,
quota and compliance requirements are unknown. This is a recommended direction,
not an observed or implemented target.

### Platform service contract

SLO means service level objective, RTO recovery time objective and RPO recovery
point objective.

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised teams submit container app configuration through agreed management interfaces. Clients use separately approved ingress paths. Interface versions, eligibility and tenancy TBD. | Platform, identity and consumer owners. Agreement missing. |
| Variants and prerequisites | Assess environment, ingress and scaling choices for intended consumers. Verify available variants and constraints, identity, registry, connectivity, quota and region. No variant is yet supported by contract. | Platform and dependency owners. Configuration and compatibility unverified. |
| Service expectations | Availability, support hours, response times, SLO, RTO, RPO, capacity and retention are TBD. There is no commitment. | Accountable owner and agreement unverified. |
| Ownership | Recommended: the platform team operates the shared service, access and integrations. Consumers own images, app configuration and workload recovery. Enterprise teams own shared dependencies. | Handoffs and provider responsibilities unverified. |

## Requirements and traceability

Requirements are design responses to the task and existing repository
guardrails (the GR rules). They are not separately approved organisational
targets. The request is not a versioned requirements record. In later tables, a
three-digit number is the ACA-REQ requirement with that number.

| Source ID | Source and status |
| --- | --- |
| SRC-001 | Programme task, 2026-12-08: two platform designs, contracts, traceability, threats, operations and evidence gaps. No approval of this design stated. |
| SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): repository requirements, subject to actual resource and path applicability. |
| SRC-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md), both Recommended, dated 2026-12-07. |
| SRC-004 | [Container Apps overview](https://learn.microsoft.com/en-us/azure/container-apps/overview): opened and checked 2026-12-08. It describes managed serverless containers and ingress and scaling features. |

| Requirement | Source and acceptance | Response and pattern | Validation / owner |
| --- | --- | --- | --- |
| ACA-REQ-001 (service interface) | Offer a reusable service and consumer interface, SRC-001. Eligibility and versions TBD. | ACA-DEC-001, the contract and the [Container Apps pattern](../../patterns/containers/containerapps-standard.md) (guidance only). | Consumer access and configuration tests missing. Platform owner. |
| ACA-REQ-002 (network paths) | Control ingress, egress and network paths, SRC-002. Flows and exceptions TBD. | ACA-DEC-002 and GR-001. The example uses a supplied virtual network, a private endpoint and a DNS zone group. | Positive and negative path and DNS tests missing. Network owner. |
| ACA-REQ-003 (data and identity) | Protect data and identities, SRC-002. TLS (encryption in transit), key and access criteria TBD. | ACA-DEC-003, GR-002 and the [Key Vault pattern](../../patterns/security/private-key-vault.md) (buildable). The [managed identity pattern](../../patterns/security/user-assigned-managed-identity.md) can supply the image pull identity. Check registry grants separately. | Verify encryption, transport, roles and denied access. Security and identity owners. |
| ACA-REQ-004 (cost tags) | Apply cost metadata to taggable resources, SRC-002. Approved values TBD. | ACA-DEC-004 and GR-003. | Inspect tags and reconcile costs. Governance owner. |
| ACA-REQ-005 (operate and recover) | Operate and recover the shared service, SRC-001. SLO, RTO, RPO and retention TBD. | ACA-DEC-005 and the operating model. | Recovery exercise and operational acceptance missing. Operations owner. |
| ACA-REQ-006 (scale and cost) | Manage scaling, performance and cost, SRC-001 and SRC-004. Demand, limits and budget TBD. | ACA-DEC-006 and the WAF (Well-Architected Framework) assessment. | Representative load and cost tests missing. Platform owner. |
| ACA-REQ-007 (image control) | Control image consumption, SRC-001 and SRC-003. Release criteria TBD. | ACA-DEC-007 and the external [private ACR pattern](../../patterns/containers/private-acr.md) (Azure Container Registry), buildable. | Verify identity, path, provenance and digest support. Release and platform owners. |

| Record | Version, provenance and source of truth | Trace and verification |
| --- | --- | --- |
| ACA-REQ-001–007 and ACA-DEC-001–007 | This design 0.1. Canonical requirements and approval record unverified. | Trace is above. Owner and acceptance missing. |
| ADR-0001/0002 | Repository ADRs (architecture decision records), 2026-12-07, Recommended, not accepted. | ACA-DEC-002/007. Applicability needs review. |
| Pattern and controls | [Pattern index](../../patterns/README.md) and [control inventory](../../../infra/policy-as-code/README.md). Working-tree revision unverified. | See [deployment and guardrails](#deployment-and-guardrails) for the private endpoint example and remaining control gaps. |
| Tests and evidence | [Mock plan tests](../../../infra/terraform/modules/containers/container-apps/tests/baseline.tftest.hcl) cover selected settings. | Engineering and security still need Azure evidence for access, scaling, image pulls and rollback. |

## Platform architecture

### Topology and flows

The [Container Apps logical view](../../patterns/containers/containerapps-standard.md#logical-diagram) shows the private endpoint variant of ACA-DEC-002.
The internal baseline uses a different network path. Verify subnet, DNS and routing decisions for the selected variant.

Recommended flows, not evidence of deployment:

1. An authorised operator manages platform environments. A consumer submits
   container configuration through the agreed management boundary.
2. The platform accesses an external image registry using separately provided
   identity, DNS and connectivity. Release approval remains external.
3. Clients enter through an approved ingress boundary. Outbound and
   inter-consumer paths cross separately designed network boundaries.
4. Platform telemetry goes to external monitoring and incident services.
   Governance evaluates resources at agreed scopes.

Environment sharing, isolation, ingress exposure, egress (outbound traffic), DNS,
regional layout and identity paths are not decided. Do not assume a private
endpoint (a private address in your network for a service) is available for each
path. Do not assume an ingress choice secures all traffic.

**Decide these before creating an environment.** Changing any of them means a new
environment and moving the apps (design recommendation: review every plan for
replacement).

| Fixed at creation | What to know | Source |
| --- | --- | --- |
| Network type | By default an environment is publicly accessible from the internet. You can supply your own virtual network (VNet) instead. | [ACA-SRC-005](https://learn.microsoft.com/en-us/azure/container-apps/networking) |
| Accessibility level: internal or external | An internal environment has no public endpoint. It needs your own VNet. | [ACA-SRC-008](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview) |
| Zone redundancy (spread across availability zones) | Needs a VNet in a region with availability zones. Set at least two minimum replicas to spread an app across zones. | [ACA-SRC-009](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps) |
| Subnet size | The subnet is dedicated to one environment. The workload profiles minimum is `/27`, which is not a sizing recommendation. | [ACA-SRC-010](https://learn.microsoft.com/en-us/azure/container-apps/custom-virtual-networks) |

**Recommended (ACA-DEC-002):**

- Use a workload profiles environment, which is the default type.
- Use your own VNet and choose an internal environment, unless public ingress is
  justified and approved.
- Turn on zone redundancy, with at least two minimum replicas for production apps.
  The [resource standard](../../standards/container-apps.md) requires those two,
  unless the workload owner records that lower availability or scale to zero is
  acceptable. An app without ingress still needs one minimum replica or a custom
  scale rule. Three replicas for apps with ingress is advice
  (CONTAINERAPPS-MS-002), not a requirement.
- Have the network owner size the dedicated subnet before creation.

GR-001 makes private endpoints the default access path. The internal baseline
does not use one. Record a GR-001 exception with reason, compensating controls,
approver and review date, or use the private endpoint variant.

The legacy Consumption-only environment type does not support user-defined routes
(UDRs, your own outbound routing) or egress through a NAT gateway
([ACA-SRC-005](https://learn.microsoft.com/en-us/azure/container-apps/networking)).
Another Microsoft page says its custom UDR support is limited
([ACA-SRC-011](https://learn.microsoft.com/en-us/azure/container-apps/firewall-integration)).
Do not rely on it.

**Subnet sizing**
([ACA-SRC-010](https://learn.microsoft.com/en-us/azure/container-apps/custom-virtual-networks)).
For workload profiles, the subnet must be delegated to
`Microsoft.App/environments`. Each Dedicated node uses one address. Plan one
address per 10 Consumption replicas. A revision change in single-revision mode
briefly doubles the address space needed. A revision is a snapshot of an app
version. A `/27` leaves 18 addresses, for at most 9 Dedicated nodes or 90
Consumption replicas in that mode.

**Private name resolution.** For an internal environment with the default domain,
create a private DNS zone named after that domain. Point its records at the
environment's static IP address
([ACA-SRC-012](https://learn.microsoft.com/en-us/azure/container-apps/private-endpoints-with-dns)).
Link it to client networks and test from each one. Custom domains and on-premises
forwarding need their own design. For clients in the VNet to reach an app, set
its ingress to external. On an internal environment this does not publish it to
the internet. With internal ingress, requests through the environment's load
balancer return HTTP 404. The exception is an app that is a target in an
environment-level HTTP route configuration, which can still receive traffic from
outside the environment. To isolate such an app, keep it out of every HTTP route
or put it in a separate environment
([ACA-SRC-008](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview)).

**Outbound rules.** Microsoft lists the network security group rules the platform
needs ([ACA-SRC-011](https://learn.microsoft.com/en-us/azure/container-apps/firewall-integration)).
Start from that list, and do not deny Azure DNS at `168.63.129.16`. Firewall
destination rules for your design are unverified. Check environment health after
every rule change.

The network owner must check private DNS, subnet sizing and outbound destinations for the chosen variant before creating an environment.

### Components, standards and interfaces

| Building block | Role and requirement | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| Container Apps platform and environment | Managed serverless container capability, ACA-REQ-001, 005–006 | Management and consumer configuration interfaces. Environment variants and versions unverified. | Platform owner. SRC-004 supports only overview claims. |
| Ingress and scaling | Recommended platform options, ACA-REQ-002, 006 | Client entry and scaling configuration. Actual modes, limits and compatibility to verify. | Platform and network owners. The example uses HTTP scaling. Verify workload limits separately. |
| Identity and connectivity | Trust, DNS and routes, ACA-REQ-002–003 | Enterprise identity, authorisation and network services. GR-002 prefers managed identity where supported. The [VNet standard](../../standards/virtual-network.md) applies to your VNet. | Identity and network owners. Capability and assignments unverified. |
| Registry and release | Image supply, ACA-REQ-007 | External registry and release process. Verify digest references and access. See the [registry standard](../../standards/container-registry.md). | Release and registry owners. [ACR platform](azure-container-registry-platform.md) is design. |
| Secret store | Secrets, ACA-REQ-003 | Azure Key Vault. See the [Key Vault standard](../../standards/key-vault.md). | Security and consumer owners. Integration untested. |
| Telemetry and governance | Monitoring and allocation, ACA-REQ-004–006 | External signals, alert routes, tags and policy scopes. See the [central monitoring pattern](../../patterns/management/central-monitoring.md) (guidance only). | Operations and governance owners. Integration unverified. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and shared services. Platform checks quota and region. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. |
| Identity | Identity owner supplies identities and access lifecycle. Consumer requests least privilege. | Supported identity paths and assignments unverified. |
| Networking | Network owner defines allowed ingress, egress, DNS, segmentation and shared paths. Consumers validate. | Selected variant, limits, region, tested paths and ADR-0001 applicability unverified. |
| Governance | Governance owner agrees tags, scopes, exceptions and policies. Platform supplies inventory. Test new policies against an environment, because a blocked environment can be deleted. | Policy assignment and effects unverified. |
| Monitoring | Operations supplies signals, retention, alert routing and escalation. Consumers own workload observability. | Runbooks and integration unverified. |

## Technical design and decisions

All local decisions are **recommendations**, not accepted ADRs. Decision-makers
are unconfirmed roles. Product statements without a cited source, beyond SRC-004,
need current primary-source verification.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| ACA-DEC-001 | 001 interface, 005 operate | Define a managed container service contract and evaluate environment boundaries by trust and operating needs. Shared environments may reduce duplication but require isolation assessment. | Recommended. SRC-004. Platform owner. |
| ACA-DEC-002 | 002 network | Internal, zone redundant workload profiles environment in your own VNet, with a GR-001 exception or the private endpoint variant. Open: public ingress cases, egress, DNS, segmentation and ADR-0001 applicability. | Recommended baseline, open items. Network and platform owners. |
| ACA-DEC-003 | 003 data and identity | Separate operator, consumer and runtime access and protect data and paths under GR-002. See the security recommendations below. Verify supported identity, encryption, key and TLS choices. | Recommended. Security and identity owners. |
| ACA-DEC-004 | 004 tags | Apply GR-003 tags to supported resources and establish attribution for others. | Recommended. Governance owner. |
| ACA-DEC-005 | 005 operate | Agree monitoring, recovery and change boundaries with consumers and enterprise operators. Validate dependencies. Decide whether a second region is needed. | Open. Operations owner. |
| ACA-DEC-006 | 006 scale and cost | Offer only verified scaling options and limits after representative testing. Assess cost and capacity alongside responsiveness. | Recommended. Platform owner. |
| ACA-DEC-007 | 007 images | Assess ADR-0002's recorded digest and provenance flow with an external registry. Verify compatibility and delivery path. | Recommended ADR, not a runtime capability claim. Release owner. |

**Image pulls and rollback (ACA-DEC-007).** Container Apps checks the registry
each time it starts a container. A revision that refers to a movable tag can
therefore start a different image after a restart or scale-out. Record the
digest from the build, deploy the approved digest and keep the previous digest
pullable until the rollback window closes. Test a fresh start of both releases.

For a managed identity pull from ACR, check that the registry accepts Azure
Resource Manager (ARM) audience tokens and that the configured pull identity
can read the repository. If the registry requires a narrower token audience,
resolve that constraint before selecting this design. Test private DNS and
reachability from the environment separately from authorisation.
[Microsoft Learn: managed identity image pulls](https://learn.microsoft.com/azure/container-apps/managed-identity-image-pull).

**Scale-to-zero can strand an app.** The default minimum is 0 replicas. An app
with ingress disabled, no `minReplicas` and no custom scale rule scales to zero
and cannot start again
([ACA-SRC-006](https://learn.microsoft.com/en-us/azure/container-apps/scale-app)).
Recommended for ACA-DEC-006: for every app without ingress, set `minReplicas` to
1 or more, or define a custom scale rule that can start it from zero. Setting
`minReplicas` to 0 alone does not meet this rule.

### Alternatives and variants

| Option | IDs and fit | Trade-off / status |
| --- | --- | --- |
| Shared environment | 001–003, 005. Assess for consumers with compatible trust and operating needs. | Fewer shared services may simplify operations but increase shared-failure and isolation concerns. Service behaviour unverified. |
| Separate environments | 001–003, 005. Assess where boundaries or lifecycle needs differ, such as production and test. | More resources and coordination. Isolation and cost must be validated, not assumed. |
| Private endpoint | 002. Clients need Private Link access. | Needs public network access disabled and a workload profiles environment. Adds a management charge. |
| AKS | 001, 006. Consider where a Kubernetes-facing interface or control need drives selection. | Different service contract and operating burden. Compare the [AKS design](azure-kubernetes-service-platform.md). No selection approved. |

## Security and threat model

Assets include environment configuration, identities, image references,
consumer traffic, secrets and telemetry. Trust boundaries and flows are
described above. No platform threat model or risk acceptance was identified. The
security owner must conduct one.

Recommended for ACA-DEC-003:

- Require authentication and authorisation on every ingress. Private ingress is
  not authentication. Built-in authentication needs HTTPS and does not protect
  additional TCP ports
  ([ACA-SRC-013](https://learn.microsoft.com/en-us/azure/container-apps/authentication)).
  By default, any user in your Microsoft Entra tenant can request a token for an
  app, so restrict who is allowed.
- Use managed identity where supported. Otherwise keep secrets in Key Vault and
  reference them
  ([ACA-SRC-014](https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets)).
- Review roles. Several built-in roles can read secret values, and permission to
  start a job is permission to use its secrets and identities
  ([ACA-SRC-014](https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets)).
- Turn on peer-to-peer encryption, which encrypts traffic inside the environment.
  It is off by default. It may add latency and reduce throughput, so test it
  ([ACA-SRC-015](https://learn.microsoft.com/en-us/azure/container-apps/ingress-environment-configuration)).
  It does not authorise calls between apps.
- Require a log destination for every environment. Log storage can be disabled,
  so check it
  ([ACA-SRC-016](https://learn.microsoft.com/en-us/azure/container-apps/log-options)).
  Which audit records to keep is not designed.

The following are candidate threats only.

| Threat | Requirements / controls | Recommended mitigation and owner | Tests / residual risk |
| --- | --- | --- | --- |
| ACA-TH-001: unauthorised management or tenant access | 001, 003. GR-002 | Separate privileges and review environment sharing. Identity and security owners. | Negative access and isolation tests missing. Residual risk acceptance unverified. |
| ACA-TH-002: unintended ingress or egress | 002. GR-001 | Approve exposure and allowed paths, verify DNS and segmentation. Network and platform owners. | Reachability and denial tests missing. Exposure and exception acceptance unverified. |
| ACA-TH-003: compromised image or pull identity | 003, 007. GR-002. ADR-0002 Recommended | Verify provenance and digest and protect pull path and identity. Release and security owners. | Integration tests missing. A digest does not establish trust. |
| ACA-TH-004: secret disclosure or service disruption | 003, 005. GR-002 | Key Vault references, narrow roles, encrypted transport, stored logs and a tested rebuild. Security and operations owners. | Configuration and recovery tests missing. Risk owner and acceptance unverified. |

## Pattern selection

| Requirements | Pattern / readiness | Fit and gap |
| --- | --- | --- |
| 001–007 | [Container Apps pattern](../../patterns/containers/containerapps-standard.md), listed in the [containers index](../../patterns/containers/README.md). Guidance. | One stateless HTTP app on a Consumption workload profile. Supply the registry, pull identity and approved network paths. Azure tests have not run. |
| 002–004 | [Virtual Network](../../patterns/networking/virtual-network.md), component exercised in the [virtual network component test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Needed for the recommended baseline. It does not establish routing, DNS or isolation. Network owner must confirm integration. |
| 007, 002–003 | [Private ACR](../../patterns/containers/private-acr.md), component exercised in the [ACR component test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md). | Optional external registry, not Container Apps implementation. Endpoint, DNS, identity and release inputs are external. Review fixed import bypass and CMK (customer-managed key) limitations. |

## Well-Architected Framework and evidence

Platform-level assessment only, not certification. SRC-004 supports the
overview, not the recommendations below. Microsoft's Well-Architected service
guide for Container Apps has not been assessed here.

| Pillar | Requirements / decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 005. ACA-DEC-005 | Shared dependencies, recovery, zone redundancy and a second region against duplication, cost and effort. Targets and exercises missing. See the limits below. |
| Security | 002–003, 007. ACA-DEC-002/003/007 | Isolation and ingress restrictions against consumer access. Threat review and tests missing. |
| Cost Optimization | 004, 006. ACA-DEC-004/006 | See the spend drivers below. Pricing, budget and attribution unverified. |
| Operational Excellence | 001, 005. ACA-DEC-001/005 | A managed service reduces some operational concerns but does not remove consumer and integration duties. Confirm ownership and rehearse the [runbook](../../runbooks/container-apps.md). |
| Performance Efficiency | 006. ACA-DEC-006 | Scaling responsiveness against capacity and cost. Limits, profiles and test evidence missing. |

**Reliability limits**
([ACA-SRC-009](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps)):

- Container Apps is a single-region service. If the region is unavailable, so are
  your environment and apps. Surviving that needs environments in other regions,
  which is not designed here.
- The service has no built-in backup of applications or data. Keep configuration
  in code and data outside the environment.

**Spend drivers**
([ACA-SRC-017](https://learn.microsoft.com/en-us/azure/container-apps/billing)):

- Workload profile type: Consumption bills allocated resources and HTTP requests,
  and Dedicated bills instances plus a management fee.
- Minimum replicas: a replica above zero has a standing cost. The resource
  standard requires two on every production app, unless the workload owner records
  that lower availability or scale to zero is acceptable. Three for apps with
  ingress is advice (CONTAINERAPPS-MS-002).
- Private endpoints and planned maintenance add a management charge on any plan.
- Your own VNet, part of the baseline, adds a billed load balancer and public IP
  address
  ([ACA-SRC-010](https://learn.microsoft.com/en-us/azure/container-apps/custom-virtual-networks)).
- Also estimate log ingestion, the egress device and the registry.

Zone redundancy itself adds no charge beyond standard pricing
([ACA-SRC-009](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps)).

Pillar lens: [Microsoft Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/pillars).
Service guidance: SRC-004 and the sources listed at the end. Detailed service
behaviour, regional availability, limits, quotas, prices and current versions
remain unverified.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer / dependency responsibility | Evidence |
| --- | --- | --- | --- |
| Onboarding | Define environment eligibility, access, ingress, capacity and hand-off. | Supply owner, image, network and scaling needs. Test access. | Consumer contract and onboarding checks remain unverified. |
| Operations | Monitor service, environment health, scaling, capacity, incidents and cost. Maintain and recover integrations. | Own workload behaviour and alerts. Shared-service owners resolve dependencies. | Alert routes, on-call, support boundaries and exercises missing. |
| Change and transition | Assess environment and interface compatibility, controls, dependency and consumer impact. Stage change, communicate and define rollback triggers. | Test workload compatibility and migration. | Baseline, version compatibility and rollback feasibility unverified. Define forward recovery where rollback is impossible. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review or expiry date. Recommend notice and retirement process. | Authorised risk owner accepts. Consumers migrate. | No approved exception, schedule or acceptance. |
| Offboarding | Revoke access, retire resources and follow the agreed retention and disposal process. | Authorise handover and removal of consumer assets. | Offboarding remains unverified. |

**Azure can delete an environment automatically**
([ACA-SRC-007](https://learn.microsoft.com/en-us/azure/container-apps/environment)).
This happens when any one of these lasts longer than 90 days:

- The environment is idle, with no active apps or jobs.
- It is in a failed state because of VNet or Azure Policy configuration.
- It blocks infrastructure updates because of VNet or Azure Policy configuration.

The platform owner (recommended) alerts on environment health and acts on
notifications. Treat standby environments as at risk, and be able to rebuild any
environment from code.

## Deployment and guardrails

Engineering must verify the example inputs, provider compatibility and ownership of protected state.
Cross-domain composition belongs only in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently limited to base networking and optional network candidates. The external
[ACR root](../../../infra/terraform/examples/container-registry/README.md)
is registry-only, not a Container Apps entrypoint. Protected state and
dependencies are the registry operator's responsibility.

| Requirements | Pattern / component / entrypoint | Inputs, evidence and owner |
| --- | --- | --- |
| 001–007 | The [example root](../../../infra/terraform/examples/container-apps/README.md) calls the [Container Apps module](../../../infra/terraform/modules/containers/container-apps/README.md) with AzureRM 4.81.0. | Supply both subnets, the private DNS zone, workspace, image digest, pull identity and tags. Engineering must test the app and its dependencies in Azure. |
| 002–004 | Optional VNet pattern. See the [virtual network component test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Address management and external network dependencies TBD. Network and engineering owners check control notes before use. |
| 007 | Optional private ACR pattern, buildable, and registry-only root above. | Existing resource group, name, location and tags. Network and identity external. The [ACR component test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) covers registry settings. A Container Apps pull remains untested. |

The following are partial lifecycle mappings, not evidence of equivalent
coverage or enforcement. The GR-011 image-list pilot exists for this module. Other Container Apps controls remain incomplete.
For a separately supplied registry, consult the ACR notes. VNet controls apply
only to virtual networks declared in Terraform. They do not check Container Apps
or a platform-managed network.

| Requirement / guardrail | Checkov | OPA and tests | Azure Policy / assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| 002 / [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No Container Apps check identified. [ACR check](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py) checks registry public access only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json). Assignment unverified. | Ingress, egress, DNS and isolation need design and tests. Network and policy owners. |
| 003 / [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | No Container Apps check identified. [ACR admin check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py) only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), admin only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json). Assignment unverified. | Neither Container Apps encryption, TLS nor identity is covered. ACR omission/default Deny concern requires Azure testing before assignment. Security and policy owners. |
| 004 / [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | No Container Apps check identified. [VNet](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [ACR](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py) checks are resource-specific. | [VNet policy](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). [ACR policy](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego). | [VNet](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json), [ACR](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json). Assignments unverified. | Check actual taggable resources, approved values and attribution. Governance and policy owners. |

See [ACR controls](../../../infra/policy-as-code/ACR.md) and
[VNet controls](../../../infra/policy-as-code/VNet.md) for scope and known
limitations. This author ran no control tests. Prior reported local tests do
not prove live Azure assignment or runtime enforcement.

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
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to images, release records and runtime configuration. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Applies to container images. Release owners compare approved digests, scans and runtime support before rollout. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to images, release records and runtime configuration. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

The GR-011 pilot checks regular containers against an independently supplied approved-image list. It does not verify signatures, jobs or live pulls.

## Promotion gates and acceptance

Recommended gates, subject to repository owner agreement. All remain open.

| Gate | Evidence / accountable reviewers |
| --- | --- |
| Design review | Platform architect and repository owner review scope, sources, requirements and open items. Acceptance missing. |
| Architecture approval | Architecture, security, engineering and operations independently review decisions, threat model, exceptions and responsibilities. Acceptances missing. |
| Deployable | Engineering, security and operations verify implementation, entrypoint, controls, tests and runbooks for intended use. Evidence missing. |
| Environment verification | Separately authorised operators verify placement, integrations, policy assignment and operations for the environment. No deployment requested or performed. |

Architecture approval does not prove deployability or deployment. Deployability
does not prove live enforcement or operational acceptance.

## Validation checklist

- [ ] Confirm requirements, owners, acceptance criteria and trace provenance.
- [ ] Verify environment options, ingress, scaling, network, identity and interfaces.
- [ ] Review threats, guardrails, controls, tests and residual risks.
- [ ] Check all WAF pillars, capacity, operations, recovery and lifecycle.
- [ ] Verify patterns, roots, state, policy scope and separate gate acceptances.
- [ ] Produce and inspect the requested diagrams. Validate links and sources.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| ACA-OPEN-001 | 001, 006. ACA-DEC-001/006 | Confirm consumers, the selected variant, scaling, region, quotas, limits and versions using current primary sources. | Platform and evidence-verifier | Selection and regional check missing. Open. |
| ACA-OPEN-002 | 002–003. ACA-DEC-002/003 | **Blocks creating an environment:** private name resolution, subnet sizing inputs, and platform outbound destinations. The internal baseline without an endpoint also needs a GR-001 exception. Also decide ingress, egress, network, identity, TLS and key responsibilities. | Network and security owners | Approved flows and tests missing. Open. |
| ACA-OPEN-003 | 004–006. ACA-DEC-004/005/006 | Agree targets, capacity, costs, support, recovery, second region and ownership. | Platform, operations and governance | Agreement and exercises missing. Open. |
| ACA-OPEN-004 | 001–007 | Verify the private endpoint example against the resource standard. Add lifecycle controls and assess security. | Engineering and security | Azure tests, threat model and acceptance missing. Open. |
| ACA-OPEN-005 | 007, ACA-DEC-007 | Verify registry path, identity, digest and provenance integration. | Release and registry owners | Integration evidence missing. Open. |

## Related artefacts and sources

- [Container Apps pattern](../../patterns/containers/containerapps-standard.md) and [operations and recovery runbook](../../runbooks/container-apps.md).
- [Container Apps resource standard](../../standards/container-apps.md), listed in
  [resource standards](../../standards/README.md). Not approved by this design.
- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).
  Container Apps-specific service guide not identified.
- [Container Registry standard](../../standards/container-registry.md). It
  concerns an optional external dependency.
- [ADR catalogue](../../standards/decisions/README.md). ADR-0001 and ADR-0002 are Recommended.
- [Container Apps overview](https://learn.microsoft.com/en-us/azure/container-apps/overview),
  opened and checked 2026-12-08 as stated in SRC-004.
- ACA-SRC-005: [Container Apps networking](https://learn.microsoft.com/en-us/azure/container-apps/networking)
  (evidence review 2026-12-08).
- ACA-SRC-006: [Set scaling rules](https://learn.microsoft.com/en-us/azure/container-apps/scale-app)
  (evidence review 2026-12-08).
- ACA-SRC-007: [Environments](https://learn.microsoft.com/en-us/azure/container-apps/environment)
- ACA-SRC-008: [Ingress](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview)
- ACA-SRC-009: [Reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps)
- ACA-SRC-010: [Virtual network configuration](https://learn.microsoft.com/en-us/azure/container-apps/custom-virtual-networks)
- ACA-SRC-011: [Network security groups](https://learn.microsoft.com/en-us/azure/container-apps/firewall-integration)
- ACA-SRC-012: [Private endpoints and DNS](https://learn.microsoft.com/en-us/azure/container-apps/private-endpoints-with-dns)
- ACA-SRC-013: [Authentication](https://learn.microsoft.com/en-us/azure/container-apps/authentication)
- ACA-SRC-014: [Manage secrets](https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets)
- ACA-SRC-015: [Environment ingress](https://learn.microsoft.com/en-us/azure/container-apps/ingress-environment-configuration)
- ACA-SRC-016: [Log options](https://learn.microsoft.com/en-us/azure/container-apps/log-options)
- ACA-SRC-017: [Billing](https://learn.microsoft.com/en-us/azure/container-apps/billing)
- ACA-SRC-007 to 017 were read on 2026-12-08, 012, 014 and 016 as search excerpts
  only. They are not yet in the [source register](../../../sources/README.md) for
  this document, and no person has approved them.
- No workload composition, Azure deployment, independent security review or
  independent evidence-verifier review is claimed for this design.
