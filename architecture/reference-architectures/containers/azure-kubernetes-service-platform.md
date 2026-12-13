---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Kubernetes Service technology platform

This is a design for a shared Azure Kubernetes Service (AKS) platform that
several workload teams use. It is for platform teams deciding whether to offer
Kubernetes, and how. It is guidance only. The Kubernetes Service test kit passed one Azure test run on
2026-12-11 ([evidence](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md)), and no
choice here is approved.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not verified end-to-end |
| Version | 0.1 |
| Domain | Containers, with networking, identity, security and governance dependencies |
| Owner | Platform owner unverified |
| Last reviewed | 2026-12-08, repository context and authoring source check |

## Start here

### Choose the mode first

AKS has two modes. In **Automatic**, Azure manages more of the cluster, such as
nodes, scaling and upgrades. In **Standard**, you configure and operate more
yourself.

| Question | Answer |
| --- | --- |
| What does Microsoft recommend? | Automatic for most teams and workloads ([AKS overview](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)). |
| When should you pick Automatic? | You want Azure to manage infrastructure operations, and your workloads pass compatibility checks. |
| When should you pick Standard? | You need custom networking, Windows node pools, VM sizes not yet available in Automatic, or existing automation built on manual cluster management. |
| What can this repository build today? | Standard only. No Automatic pattern, module or control exists. The built module also has Linux pools only. |
| Is it reasonable to accept Standard only because the code exists? | It is a documented deviation, not a finding that Automatic is unsuitable. Assess Automatic first if you do not need the extra control. |
| Who signs the deviation? | The adopting organisation names the person. Recommended: the platform owner. |
| Can you change mode later? | It depends on the direction. Microsoft lists [Standard to Automatic with managed system node pools as preview, and Automatic with managed system node pools to Standard as supported](https://learn.microsoft.com/azure/aks/automatic/aks-automatic-sku-migration). Previews are not meant for production. |

### Steps

These steps are for the built Standard cluster. They do not make it ready for
production.

1. Platform owner: check [fit](#applicability-and-boundaries) and record the
   mode decision. Done when a named person has signed it.
2. Engineering: gather the inputs. They are subscription, name, resource group,
   region, node subnet, user-assigned identity, outbound type, administrator
   groups, node pool VM sizes and tags. See the
   [single-service root](../../../infra/terraform/examples/kubernetes-service/README.md).
3. Network, DNS and identity owners: supply the "before apply" rows in the
   [prerequisites](#prerequisites-for-the-built-cluster).
4. Engineering: in `infra/terraform/examples/kubernetes-service`, run
   `terraform init -backend=false`, `terraform validate` and `terraform test`.
   Done when all pass. The tests use mock providers and do not contact Azure.
5. Engineering: stop here until deployment is authorised. Follow the [draft build procedure](../../patterns/containers/private-aks.md#build-it). Its operational steps and exact permissions remain untested. Configure an approved remote backend and never commit state, plans or real IDs.
6. Platform and dependency owners: after apply, complete the "after apply"
   rows. Then run the
   [checks](#check-the-cluster-after-deployment).

### Prerequisites for the built cluster

The module creates no ingress, registry, firewall, private DNS zone, role
assignment, policy assignment or backup.

| Item | When | Who supplies it and what to know |
| --- | --- | --- |
| Resource group, region, VM sizes and quota | Before apply | Subscription and platform owners. Check zone support, VM size availability and quota. |
| Node subnet | Before apply | Network owner. One existing subnet for both pools. Its size is not decided. Plan for scaling and upgrades. NSG rules are not designed. |
| Egress route and firewall | Before apply, for `userDefinedRouting` | Network owner. Allow the [AKS required outbound rules](https://learn.microsoft.com/en-us/azure/aks/outbound-rules-control-egress). |
| NAT gateway | Before apply, for `userAssignedNATGateway` | Network owner. [Create the NAT gateway](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype) and associate it with the node subnet. |
| User-assigned cluster identity with rights on the subnet and route table | Before apply | Identity owner. Exact roles are unverified. Keep least privilege. |
| Administrator group | Before apply | Identity owner. At least one Microsoft Entra group object ID. |
| Private DNS | Before apply if you use custom DNS servers | DNS and network owners. The module sets no zone, so AKS is expected to create one in the node resource group. Custom DNS must [resolve it](https://learn.microsoft.com/en-us/azure/aks/private-clusters), and nodes must reach those servers on UDP and TCP 53. |
| Log Analytics workspace | Before apply, if you set logs or Defender | Operations and security owners. Both carry a charge. |
| Operator path to the private API | Before you can manage the cluster | Network and platform owners. See the options below. |
| Maintenance window | After apply, before production use | Platform owner. Set it outside the module. |
| Other role assignments | After apply | Identity owner. |
| Private registry path and pull permission for the kubelet identity | After apply, before workloads | Registry and network owners. Read the kubelet identity from the cluster. For traditional registry RBAC, grant `AcrPull`. For RBAC Registry + ABAC Repository Permissions, manually assign `Container Registry Repository Reader`. Add a repository condition when limiting access. Do not use `--attach-acr` in ABAC mode. See [AKS–ACR authentication](https://learn.microsoft.com/en-us/azure/aks/cluster-container-registry-integration). |
| Policy assignments, pod security and network policies | After apply, before workloads | Security and governance owners. |
| Ingress | Before workloads that need inbound traffic | Platform and workload owners. Not designed. |
| Backup | Before workloads hold data you must recover | Operations owner. Not designed. |

Run Command is off, so you cannot use it to reach the private API. You need
network and DNS access to the private endpoint. Microsoft lists these
[connection options](https://learn.microsoft.com/en-us/azure/aks/private-cluster-connect).
None is chosen or tested here:

- A VM in the cluster virtual network, outside the node subnet.
- A peered network, with the private DNS zone linked to it.
- ExpressRoute or VPN.
- A private endpoint to the cluster, with its own private DNS records.
- Azure Cloud Shell deployed into a connected virtual network.
- Azure Bastion native client tunnelling, which is in **preview**.

Azure DevOps Microsoft-hosted agents are not supported with private clusters.
Use self-hosted agents on a connected network. Do not make the API server
public to work around a connection or DNS failure.

### Check the cluster after deployment

These are recommended checks. None has been run.

| Check | It worked if |
| --- | --- |
| From the operator path, run `kubectl get nodes` | At least three system and two user nodes show `Ready`. |
| Run `nslookup` on the cluster private FQDN from each management network | It resolves to a private IP address. |
| Read the cluster with `az aks show` | It is private, the public FQDN is off and `disableLocalAccounts` is `true`. |
| Run `az aks get-credentials` with `--admin` | It fails with a message that [static credentials are not allowed](https://learn.microsoft.com/azure/aks/local-accounts). |
| Try the API from an unapproved network and with an unauthorised identity | Both are refused. |
| Deploy a test image by digest from the private registry | The pod runs and the digest matches the approved record. For repository-scoped ABAC, also attempt a pull from a repository outside the condition with an uncached image. Confirm the registry denies access and record the reason. |
| Send traffic to an approved and a denied outbound destination | The first succeeds. The second is denied and logged. |
| Read tags on the cluster and both node pools | The four required tags have approved values. |
| If you set `diagnostic_settings`, query the workspace | Control plane logs arrive. |

## Business need and platform outcome

Several workload teams may need a reusable Kubernetes platform (SRC-001, a
design assumption). The recommended outcome is a container platform service that
can be operated, with an explicit consumer contract. It is not a design for any
one application. Business sponsor, baseline, target deployment, demand and
measures of success are unverified.

## Applicability and boundaries

Consider AKS when consumers need a Kubernetes platform and accept its platform
interfaces and operating duties. Consider
[Azure Container Apps](azure-container-apps-platform.md) when a managed
serverless container service is a better fit. Neither choice is approved.
Application topology, data design, build pipelines and workload-specific
availability are outside scope.

This design assumes others can supply landing-zone placement, network, DNS,
identity, image registry, telemetry and support services. Owners must confirm
they are available and compatible. Without them there is no usable service.
Region, classification, demand, compliance obligations and the current deployed
baseline are unknown. This design recommends a target direction, not a
deployment.

### Built baseline

Here, built means the configuration defined in Terraform. The test record covers a particular run.

The repository's code differs from the recommended starting point. The
[module](../../../infra/terraform/modules/containers/kubernetes-service/README.md)
builds an AKS **Standard mode** cluster (`Base` SKU, `Standard` tier), not
Automatic. The recorded Azure test covers the test kit configuration only.

| Area | Baseline |
| --- | --- |
| API access | Private cluster, public FQDN off, Run Command off |
| Identity | Microsoft Entra with Azure role-based access control (RBAC), local accounts off, workload identity, user-assigned cluster identity |
| Nodes and network | System and user pools in one existing subnet, Azure CNI Overlay with Cilium |
| Pod traffic | The Cilium policy engine is on, but no network policies are written. Pod traffic is not restricted. |
| Pod security | Azure Policy add-on on, but nothing is assigned. No pod security standard or deployment safeguards. |
| Secrets | Key Vault secrets provider with rotation. You supply the vault, roles and provider classes. |
| Egress | Operator input (`outbound_type`). The pattern recommends a user-defined route. |
| Upgrades | `stable` and `NodeImage` channels, no maintenance window |
| Monitoring | No resource logs unless you set `diagnostic_settings`. No workspace or alerts. Defender for Containers is off. |
| Not built | Ingress, registry, firewall, private DNS zone, role and policy assignments, backup |

The [private AKS pattern](../../patterns/containers/private-aks.md) records the
settings and the deviation from Automatic, which is AKS-DEC-001's starting
point. The adopting organisation decides whether to accept it.

The [AKS resource standard](../../standards/aks.md) says what any AKS cluster
here must meet. The module does not meet all of it for you. You must set the
lines marked "You set it", including:

- AKS-STD-006, control plane logs to Log Analytics.
- AKS-STD-007, at least the Baseline Pod Security Standards.
- AKS-STD-010, managed identity and workload identity instead of stored secrets.
- AKS-STD-011, Microsoft Defender for Containers.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform operators manage the service. Authorised workload teams use a Kubernetes interface to deploy and manage. Access methods, API versions, tenancy and eligibility are unverified. | Platform, identity and consumer owners to agree. No contract evidence. |
| Variants and prerequisites | Assess Automatic first. Assess Standard for specific control needs. Verify service compatibility, placement, identity, registry, DNS, networking, quota and tooling. | Platform and dependency owners. No supported variant is agreed. |
| Service expectations | Availability, support hours, response times, service level objective (SLO), recovery time objective (RTO), recovery point objective (RPO), capacity and maintenance windows are TBD. No commitment. | Accountable owner and agreement unverified. |
| Ownership | Recommended: the platform team operates shared infrastructure and access. Consumers own workloads, images and application recovery. Enterprise teams supply shared services. | Roles, hand-offs, provider boundary and escalation need confirmation. |

Roles used in this document. Named people are an input from your organisation.

| Role | Supplies or decides |
| --- | --- |
| Platform owner | Mode, service contract, capacity, upgrades and cluster operation |
| Network and DNS owners | Subnet, routes, firewall, DNS and management path |
| Identity owner | Cluster identity, administrator groups, role assignments and access reviews |
| Security owner | Threat review, policies, Defender and risk acceptance route |
| Registry and release owners | Registry, image pull access and release evidence |
| Operations owner | Monitoring, alerts, runbooks, backup and recovery |
| Governance owner | Tags, policy scope, cost allocation and exceptions |
| Subscription owner | Resource group, provider registration and quota |
| Engineering | Terraform inputs, state, tests and deployment steps |

## Requirements and traceability

The IDs below describe the design and the repository guardrails. The
adopting organisation supplies the values marked as inputs. A short ID such
as 002 refers to AKS-REQ-002.

001 consumer service, 002 network paths, 003 data and identity, 004 cost tags,
005 recovery and operations, 006 capacity, performance and cost, 007 image
consumption.

| Source ID | Source and status |
| --- | --- |
| SRC-001 | Design assumption: a reusable Kubernetes platform for several workload teams, with contract, traceability, threats and operations. No approval record. Approval is an adopter input. |
| SRC-002 | Repository requirements: [GR-001 network isolation](../../standards/all-resources/GR-001-network-isolation.md), [GR-002 encryption and TLS](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003 cost tags](../../standards/all-resources/GR-003-mandatory-finops-tags.md). Applicability depends on actual resources and paths. |
| SRC-003 | [ADR-0001 hub-spoke and Private Link](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and [ADR-0002 container promotion](../../standards/decisions/0002-immutable-container-promotion-acr.md). Both Recommended, dated 2026-12-07. |
| SRC-004 | [AKS overview](https://learn.microsoft.com/en-us/azure/aks/what-is-aks), opened 2026-12-08. Microsoft recommends Automatic for most teams, and Standard for specific control needs, including Windows node pools. |
| SRC-005 | [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md), repository guidance. |
| SRC-006 | [AKS Automatic overview](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic), opened 2026-12-08. |
| SRC-007 | [Application routing add-on](https://learn.microsoft.com/en-us/azure/aks/app-routing), opened 2026-12-08. NGINX support date and tenancy warning. |
| SRC-008 | [Application routing Gateway API](https://learn.microsoft.com/en-us/azure/aks/app-routing-gateway-api), opened 2026-12-08. Limitations. |
| SRC-009 | [AKS automatic upgrade](https://learn.microsoft.com/en-us/azure/aks/auto-upgrade-cluster), opened 2026-12-08. Maintenance windows and platform-initiated upgrades. |
| SRC-010 | [AKS resource standard](../../standards/aks.md), repository guidance. |

| Requirement | Statement and source | Target or acceptance criterion | Response and pattern | Validation / owner |
| --- | --- | --- | --- | --- |
| AKS-REQ-001 | Reusable service and consumer interface, SRC-001. | Consumer workloads pass compatibility tests. Input: eligibility and supported versions. | AKS-DEC-001, the contract and the [private AKS pattern](../../patterns/containers/private-aks.md). | Not run. Platform owner. |
| AKS-REQ-002 | Controlled network paths, SRC-002. | Approved flows succeed and others are denied. Input: flows and exceptions. | AKS-DEC-002, GR-001 network isolation and the private AKS pattern. | Not run. Network owner. |
| AKS-REQ-003 | Protect data and identities, SRC-002. | Unauthorised access and local credentials are denied. Input: TLS, key and access criteria. | AKS-DEC-003 and GR-002 encryption and TLS. | Not run. Security and identity owners. |
| AKS-REQ-004 | Apply cost metadata to taggable resources, SRC-002. | Required tags present and cost reconciles to an owner. Input: tag values and allocation. | AKS-DEC-004 and GR-003 cost tags. | Not run. Governance owner. |
| AKS-REQ-005 | Recoverable service and operations, SRC-001. | A recovery exercise meets the targets. Input: SLO, RTO, RPO and retention. | AKS-DEC-005 and the operating model. | Not run. Operations owner. |
| AKS-REQ-006 | Capacity, performance and cost management, SRC-001. | Load test passes within budget. Input: demand and budget. | AKS-DEC-005 and the Well-Architected assessment. | Not run. Platform owner. |
| AKS-REQ-007 | Controlled image consumption, SRC-001 and SRC-003. | The deployed digest matches the approved record. Input: release criteria. | AKS-DEC-006 and the external [private ACR pattern](../../patterns/containers/private-acr.md), buildable (standalone registry tested in Azure, private pulls unverified). | Not run. Release and platform owners. |

| Record | Version, provenance and source of truth | Trace and verification |
| --- | --- | --- |
| AKS-REQ-001 to 007 and AKS-DEC-001 to 006 | This design 0.1. Canonical requirements and approval record unverified. | Trace below. Accountable owners and acceptance missing. |
| ADR-0001 and ADR-0002 | Repository ADRs, 2026-12-07, Recommended, not approved. | AKS-DEC-002 and 006. Validate applicability. |
| Pattern and controls | [Pattern index](../../patterns/README.md), [control inventory](../../../infra/policy-as-code/README.md). Working-tree revision unverified. | An AKS module and single-service root exist. See deployment and guardrails. |
| Tests and evidence | Mock-provider tests exist for the AKS module and root. The kit records cluster [configuration and drift](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md) and [audit log delivery](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md). | Engineering and security to establish evidence. No shared machine-readable traceability model identified. |

## Platform architecture

### Topology and flows

The [private AKS pattern](../../patterns/containers/private-aks.md#logical-diagram) shows one implementation of this platform. Its logical view separates the kubelet's private registry path from the operator's path to the Kubernetes API. The platform's deployment layout depends on the chosen region, network and identities.

Recommended logical flows, not deployed paths:

1. Operators cross the enterprise identity and management boundary to manage
   the platform. Consumers cross a separately authorised boundary to deploy.
2. The runtime gets approved images from an external registry through
   independently supplied identity, DNS and connectivity.
3. Consumer traffic crosses an ingress boundary. Egress and inter-consumer
   paths cross network trust boundaries. Exposure and segmentation are not
   decided.
4. Platform signals flow to external telemetry and incident services. Policy
   and governance systems evaluate resources within agreed scopes.

The built baseline settles private API access for Standard mode. Network
topology, ingress, egress rules, regional layout and the management path remain
unresolved. All of these, and API access, are unresolved for Automatic. Do not
assume a private endpoint is available for every AKS path.

**Do not use NGINX ingress from the application routing add-on.** This add-on is
an AKS feature that runs a managed ingress controller. Microsoft provided
critical security patches for its NGINX resources only through November 2026,
which has passed (SRC-007).

- **Who is affected:** any cluster running that NGINX controller. The built
  module installs no ingress, so a cluster is affected only if someone added it.
- **How to check:** run `kubectl get pods -n app-routing-system` and
  `kubectl get ingress --all-namespaces`. The add-on's default ingress class is
  `webapprouting.kubernetes.azure.com`.
- **Tenancy:** do not use managed NGINX as a security boundary between tenants
  that share a cluster (SRC-007).
- **Replacement:** use a Gateway API implementation or another supported
  ingress, and migrate existing NGINX ingress now. Gateway API is the Kubernetes
  successor to the Ingress API. Microsoft names the application routing Gateway
  API implementation and Application Gateway for Containers (SRC-007).
- **Check limits first:** the application routing Gateway API implementation
  cannot configure request header or body size limits, Lua scripts or rate
  limiting. It cannot be enabled with the Istio service mesh add-on at the same
  time. It does not manage egress (SRC-008).
- **Exposure:** Microsoft's example Gateway creates an external load balancer.
  For private ingress, configure an internal one (SRC-008).

For Automatic, new clusters on AKS 1.36 or later use Gateway API through
application routing by default. Earlier versions use managed NGINX (SRC-006).
The AKS overview still lists managed NGINX for Automatic without a version
(SRC-004). Check what each cluster runs, and plan migration for Automatic
clusters that use NGINX.

### Components, standards and interfaces

| Building block | Role and requirement | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| AKS | Kubernetes platform, AKS-REQ-001, 005 and 006 | Management and Kubernetes interfaces. Versions and service-specific constraints unverified. | Platform owner. SRC-004 supports the mode starting point only. |
| Identity and access | Operator, consumer and runtime trust, AKS-REQ-003 | Enterprise identity, authorisation and lifecycle. Prefer managed identity where supported, under GR-002. | Identity and security owners. Support and assignments unverified. |
| Connectivity | API, ingress, egress, DNS and registry paths, AKS-REQ-002 | Network and DNS services. Protocols and topology TBD. | Network owner. No flow design or tests. |
| Registry and release | Image supply, AKS-REQ-007 | External registry and release process. Verify digest references and access. | Release and registry owners. [ACR platform](azure-container-registry-platform.md) is design. |
| Telemetry and governance | Monitoring and allocation, AKS-REQ-004 to 006 | External signals, alert routes, tags and policy scopes. | Operations and governance owners. Integration unverified. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and shared services. Platform checks quotas and regional compatibility. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. |
| Identity | Identity owner supplies identities and access lifecycle. Consumers request only required access. | Roles, federation, credentials and access review unverified. |
| Networking | Network owner designs allowed paths, DNS, routing, segmentation and egress. Platform and consumers validate. | Day-0 (before creation) API and data paths undecided. ADR-0001 Recommended. |
| Governance | Governance owner agrees scopes, tags, exceptions and policies. Platform supplies inventory. | Assignment, exceptions and effect unverified. |
| Monitoring | Operations supplies telemetry, retention, alert routing and escalation. Consumers supply workload signals. | The [runbook](../../runbooks/aks.md) is untested. Integration unverified. |

## Technical design and decisions

All local decisions below are **recommendations**, not accepted ADRs.
Decision-makers are unconfirmed platform roles. Check product features, mode
differences and compatibility beyond the cited sources against current primary
sources.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| AKS-DEC-001 | 001, 006 | Start the compatibility assessment with Automatic, Microsoft's recommended starting point for most teams. Consider Standard for specific control needs. Validate required features and operations before selection. See [choose the mode](#choose-the-mode-first). | Recommended. SRC-004. Platform owner. |
| AKS-DEC-002 | 002 | Decide Day-0 API access, network model, ingress, egress, DNS and segmentation only after context and supported options are confirmed. Apply GR-001 and assess recommended ADR-0001. | Open. Network and platform owners. No approved topology. |
| AKS-DEC-003 | 003 | Separate operator, consumer and runtime privileges. Protect data and paths under GR-002. Verify service support, key ownership and TLS baseline. | Recommended. Security and identity owners. |
| AKS-DEC-004 | 004 | Supply GR-003 tags on taggable resources. Investigate attribution for unsupported resources. | Recommended. Governance owner. |
| AKS-DEC-005 | 005, 006 | Agree topology, capacity, monitoring, recovery, upgrade and budget with consumers. Test representative demand. More redundancy and operational controls may increase cost. | Open. Platform and operations owners. |
| AKS-DEC-006 | 007 | Assess recommended ADR-0002's recorded digest and provenance flow with an external registry. Verify runtime compatibility and delivery path. | Recommended ADR, not a runtime capability claim. Release owner. |

### Alternatives and variants

| Option | IDs and fit | Trade-off / status |
| --- | --- | --- |
| AKS Automatic | 001, 006. Microsoft-recommended starting point for most teams, subject to compatibility. | Check capabilities, limits and operational control for your context. Not selected. |
| AKS Standard | 001, 006. Assess where specific control requirements exist. Use Standard for Windows node pools (SRC-004). | More control may need different operating duties. Details unverified. Not selected. |
| Container Apps | 001, 005, 006. Consider for serverless platform consumers who do not need Kubernetes interfaces. | Different contract and duties. Compare the [design](azure-container-apps-platform.md). No selection approved. |

### Automatic variant: recommended service design

Start with Automatic when its managed defaults fit. Choose Standard when
the workload needs control that Automatic cannot provide, such as Windows
node pools. The repository supplies Terraform for the Standard configuration
only. The [Microsoft comparison](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)
describes the product defaults. The table distinguishes those defaults from
this repository's choices.

| Decision | Automatic | Standard in this repository |
| --- | --- | --- |
| Nodes and scaling | AKS provisions nodes from workload requests. Teams must set realistic requests and test scale-out against quota. | The module defines system and user pools. Size them for peak load and upgrades. |
| Network | A managed network uses Azure CNI Overlay with Cilium and managed NAT. A custom network supports private clusters and other outbound options. | Private API, existing subnet and Cilium. The network team supplies the egress path. |
| Ingress | New clusters from Kubernetes 1.36 default to Gateway API. Earlier versions default to managed NGINX. Check the version and migration limits above. | No ingress controller is included. Select and test the gateway, certificate, DNS and backend route together. |
| Maintenance | AKS manages upgrades on the stable and NodeImage channels. | The module chooses the same channels. Set maintenance windows separately and test disruption budgets. |

For either mode, do not choose Azure Linux 2.0 for new node pools. Microsoft ended security updates on 30 November 2025 and began removing its node images on 31 October 2026. Existing affected pools cannot scale once their images are removed. Inventory and migrate them to a supported Kubernetes version or `AzureLinux3` before relying on scaling or replacement ([AKS Automatic overview](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)).

A team using Automatic still owns its application, resource requests, images,
data recovery and alerts. Test the API path, registry access, denied traffic,
scale-out and upgrade behaviour before offering either mode. The Automatic
variant has no deployment root or environment test here.

### Choose a tenant boundary

| Boundary | Use when | Remaining exposure and cost |
| --- | --- | --- |
| Namespaces | Teams trust the same administrators and can share upgrades. Apply role assignments, quotas and default-deny network policies. | Lowest overhead. A cluster fault or privileged change can affect every team. |
| Separate node pools | Workloads need different compute or scheduling. Enforce placement and restrict who can change it. | Dedicated capacity costs more. The control plane and cluster administrators are shared. |
| Separate clusters | Teams need independent administration, failure containment or upgrade windows. | More capacity and operational work. Isolate network access, identities and shared dependencies separately. |

### Establish egress before provisioning

For `userDefinedRouting`, associate the node subnet with a route table.
Send `0.0.0.0/0` to the chosen gateway or firewall. The next hop must
forward traffic and provide the required outbound translation. AKS does
not build that path. Check DNS, effective routes and the
[required outbound destinations](https://learn.microsoft.com/en-us/azure/aks/outbound-rules-control-egress)
from the intended network before provisioning. Verify API connectivity and
image pulls after deployment. Stop if a required path is blocked.

For a user-assigned NAT gateway, create and associate it before cluster
creation. Do not assume a subnet NAT gateway overrides a route to a firewall.

**Changing outbound type interrupts existing connections and can change
public source addresses.** Check the [migration table](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype)
for the network type and direction. Allow the new addresses in downstream
firewalls and API authorised ranges where applicable. Schedule downtime,
test reconnects and remove old entries after cutover. If the reverse change
is unsupported, plan a replacement cluster before starting.

## Security and threat model

Assets include platform configuration, management and Kubernetes access,
identities, secrets, images, consumer traffic and telemetry. Trust boundaries
and flows are described above. No platform threat model or risk acceptance was
found, so the security owner must produce one. These are candidate threats, not
a completed review.

| Threat | Requirements / controls | Recommended mitigation and owner | Tests / residual risk |
| --- | --- | --- | --- |
| AKS-TH-001: unauthorised management or consumer access | 001, 003. GR-002 | Separate identities and least privilege. Identity and security owners. | Negative access and audit tests missing. Privilege escalation risk and acceptance unverified. |
| AKS-TH-002: exposed API, or unintended lateral or egress path | 002. GR-001 | Approve flows and restrict paths. Network and platform owners. | Reachability and denial tests missing. Exposure and exception acceptance unverified. |
| AKS-TH-003: compromised image or pull path | 003, 007. GR-002. ADR-0002 Recommended | Verify provenance and digest, and protect pull identity and transport. Release and security owners. | Integration and security tests missing. A digest alone does not establish trust. |
| AKS-TH-004: data disclosure or service disruption | 003, 005. GR-002 | Assess encryption, keys, telemetry and recovery. Security and operations owners. | Configuration and recovery tests missing. Residual risk owner and acceptance unverified. |
| AKS-TH-005: secret exposed in manifests, images or the cluster | 003. AKS-STD-010 | Keep secrets in Key Vault, reached with workload identity. Put no secrets in manifests. Security owner and consumers. | Tests missing. The vault, roles and provider classes are not supplied. |
| AKS-TH-006: one tenant reaches another in a shared cluster | 002, 003 | Do not treat namespaces as a strong boundary. Use separate clusters where strong isolation is required. Apply default-deny network policy. Platform and security owners. | No policy is written and no test run. Tenancy model not decided. |

## Pattern selection

| Requirements | Pattern / readiness | Fit and gap |
| --- | --- | --- |
| 001 to 006 | [Private AKS](../../patterns/containers/private-aks.md), Standard test kit run recorded. AKS Standard mode, as built by the [module](../../../infra/terraform/modules/containers/kubernetes-service/README.md). | Deviates from the Automatic starting point. Platform owner to accept it or assess Automatic. No deployment readiness. |
| 002 to 004 | [Virtual Network](../../patterns/networking/virtual-network.md), buildable, component exercised in the [virtual network component test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Assess only if you need a virtual network. It does not establish routing, DNS or isolation. Network owner must confirm integration. |
| 007, 002, 003 | [Private ACR](../../patterns/containers/private-acr.md), module available. | Optional external registry, not part of the AKS code. Endpoint, DNS, identity and release inputs stay external. Review its fixed import bypass and customer-managed key (CMK) limitations. |

## Well-Architected Framework and evidence

This is a platform-level assessment only, not certification. SRC-004 supports
the starting-point decision, not the detailed operating recommendations below.

| Pillar | Requirements / decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 005. AKS-DEC-005 | Test node loss during an upgrade. Reserve capacity for rescheduling and compare measured recovery with the workload target. |
| Security | 002, 003, 007. AKS-DEC-002, 003 and 006 | Match the tenant boundary to the administration model. Test denied traffic as well as permitted flows. Separate pools still share administrators. |
| Cost Optimization | 004, 006. AKS-DEC-004 and 005 | Compare spare capacity per cluster with shared pools. Attribute idle capacity as well as running workloads. |
| Operational Excellence | 001, 005. AKS-DEC-001 and 005 | Mode choice affects the operating contract. Ownership is not agreed. The upgrade and failure [runbook](../../runbooks/aks.md) is untested, and security incident response is missing. |
| Performance Efficiency | 006. AKS-DEC-001 and 005 | Replay a peak workload. Measure scheduling delay, quota exhaustion and scale-out time before promising capacity. |

Cost drivers for the built cluster. No estimate or budget exists.

- At least three system nodes and two user nodes. The module accepts no lower
  minimum, so this is a fixed floor.
- Node VM sizes and any nodes the autoscaler adds.
- The `Standard` or `Premium` cluster tier.
- The external firewall or egress service, and the registry.
- Resource logs, where `kube-audit` can cost a lot.
- Defender for Containers.

Pillar lens: [Microsoft Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/pillars).
Service guidance: SRC-004 and the Microsoft
[AKS service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service).
The [resource standard](../../standards/aks.md#also-advised-by-microsoft) lists
how the repository answers that guide, including what is not covered. Detailed
service behaviour, regional availability, limits and current versions remain
unverified. SRC-004 and the pillars page are recorded as checked 2026-12-08.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer / dependency responsibility | Evidence |
| --- | --- | --- | --- |
| Onboarding | Define eligibility, access, capacity and hand-off. | Supply owners, image, connectivity and support needs. Test access. | Contract and onboarding runbook missing. |
| Operations | Monitor platform, capacity, security events and cost. Triage, maintain and recover. | Own workloads and workload alerts. Shared-service owners resolve dependencies. | Alerts, on-call, support boundaries and recovery exercises missing. |
| Change and transition | Assess mode and version compatibility, controls, dependencies and consumer impact. Stage rollout, communicate and define rollback triggers. | Test workload compatibility and migration. | Baseline, migration plan, supported versions and rollback feasibility unverified. Define forward recovery where rollback is impossible. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review or expiry date. Recommend a notice and retirement process. | Risk owner accepts where authorised. Consumers migrate. | No approved exception, schedule or acceptance. |
| Offboarding | Revoke access, retire platform resources and follow the agreed retention and disposal process. | Authorise handover and removal of consumer assets. | Runbook and verification missing. |

### Upgrades happen automatically

The built cluster upgrades itself, including minor versions, and has no
maintenance window. Before production use:

- Set a maintenance window. Microsoft highly recommends one for AKS Standard
  and says to make it four hours or more (SRC-009). The module has no input for
  it, so configure it outside the module and check for drift.
- Test workload compatibility ahead of channel upgrades.
- Name an owner who keeps clusters on a supported Kubernetes version.
  Recommended: the platform owner.

**From 1 June 2027,** AKS upgrades any cluster still on an unsupported version
after its 60-day platform support grace period (SRC-009). That upgrade does not
follow your maintenance window and does not stop for deprecated API use. It can
override a Pod Disruption Budget, so workloads might be disrupted.

### Failure behaviour and limits

| Event or limit | Behaviour | Owner |
| --- | --- | --- |
| Zone loss | Both pools default to zones 1, 2 and 3. Behaviour is untested. | Platform |
| Region loss | Not designed. Microsoft advises multiple regions for critical workloads. | Platform and workload |
| Egress firewall or route lost, or a rule missing | Can break the cluster or workloads. Untested. | Network |
| Registry or DNS loss | Untested. | Registry and DNS |
| API server private endpoint deleted or changed | The [cluster stops functioning](https://learn.microsoft.com/en-us/azure/aks/private-clusters). | Network and platform |
| Node maximum reached | Default maximum is five nodes per pool, a starting value to replace with your own. Behaviour at the limit is untested. | Platform |
| Subnet addresses or VM quota used up | Subnet size is not decided. Untested. | Network and subscription |

## Deployment and guardrails

An [AKS module](../../../infra/terraform/modules/containers/kubernetes-service/README.md)
and [single-service root](../../../infra/terraform/examples/kubernetes-service/README.md)
exist. They build the private AKS Standard mode cluster
that the pattern describes, with its own system and user node pools. They have
mock-provider tests, and the test kit passed one Azure test run on 2026-12-11
([evidence](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md)). The 11 December run omitted workloads, logging, policy assignments and Defender.
The [AKS diagnostics test](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md) subsequently recorded 908 admin audit rows in a shared workspace. Workload image pulls still need a test from the private cluster.
The root exposes the module's production inputs. The pattern is buildable, which does not mean
deployable. State and backend
ownership are unverified, and engineering must define and test them.

Cross-domain composition belongs only in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently limited to base networking and optional network candidates. The external
[ACR root](../../../infra/terraform/examples/container-registry/README.md) is
registry-only, not an AKS entrypoint. The registry operator is responsible for
its protected state and dependencies.

**Changes that can cause an outage.** Decide the outbound type and node subnet
before you create the cluster. Changing the outbound type disrupts connectivity,
changes the egress IP address and causes downtime. Treat a node subnet change as
a cluster rebuild. Changing the user pool VM size **deletes the old pool
first**. Read
[changes that cause an outage](../../../infra/terraform/modules/containers/kubernetes-service/README.md#changes-that-cause-an-outage)
before you apply to a running cluster.

| Requirements | Pattern / component / entrypoint | Inputs, evidence and owner |
| --- | --- | --- |
| 001 to 006 | [Private AKS pattern](../../patterns/containers/private-aks.md), buildable. AKS Standard mode module and single-service root. | Operator supplies region, network, outbound path, identity, administrator groups, VM sizes and tags. Mode decision and protected backend TBD. Engineering owner. |
| 002 to 004 | Optional VNet pattern, buildable. See the [virtual network component test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Address management and external network dependencies TBD. Network and engineering owners check control notes before use. |
| 007 | Optional private ACR pattern, buildable, and the registry-only root above. | Existing resource group, name, location and tags. Network and identity external. Local reports are in the pattern, tested revision missing. No runtime integration evidence. |

AKS guardrail coverage is partial. The
[guardrail coverage register](../../standards/all-resources/coverage.yaml), entry
`containers/kubernetes-service`, is the record.
[AKS guardrail coverage](../../../infra/policy-as-code/AKS.md) explains it.
Controls for a separately supplied registry or VNet do not cover AKS.

| Guardrail | Automated cover | Platform gap and owner |
| --- | --- | --- |
| [GR-001 network isolation](../../standards/all-resources/GR-001-network-isolation.md) (002) | Partial: private cluster and node public IPs disabled. The Azure Policy definition checks the private cluster only. | API, ingress, egress, DNS and isolation need design and tests. Network and policy owners. |
| [GR-002 encryption and TLS](../../standards/all-resources/GR-002-encryption-and-tls.md) (003) | **None.** No Checkov, OPA or Azure Policy control. | Encryption, TLS and identity criteria. Security and policy owners. |
| [GR-003 cost tags](../../standards/all-resources/GR-003-mandatory-finops-tags.md) (004) | Partial: tag keys with non-blank values on the cluster and node pools. The Azure Policy definition checks the cluster only and does not reject whitespace-only values. | Taggable resources, approved values and attribution. Governance and policy owners. |

The checks do not match `azurerm_kubernetes_cluster`, its node pools or
`azapi_resource_action`, so those pass unchecked. Checkov can pass a plan with
unknown inline node pools, while OPA fails it. No live Azure Policy assignment
or enforcement is evidenced.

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

## Promotion gates and acceptance

These gates are recommended, subject to repository owner agreement. All remain
open.

| Gate | Evidence / accountable reviewers |
| --- | --- |
| Design review | Platform architect and repository owner review scope, sources, requirements and open items. Acceptance missing. |
| Architecture approval | Architecture, security, engineering and operations independently review decisions, threat model, exceptions and responsibilities. Acceptances missing. |
| Deployable | Engineering, security and operations verify implementation, entrypoint, controls, tests and runbooks for intended use. Evidence missing. |
| Environment verification | Separately authorised operators verify placement, integrations, policy assignment and operations for the environment. No deployment requested or performed. |

Architecture approval does not prove deployability or deployment.
Deployability does not prove live enforcement or operational acceptance.

## Validation checklist

- [ ] Confirm requirements, owners, acceptance criteria and trace provenance.
- [ ] Verify mode compatibility, Day-0 API access, network, identity and interfaces.
- [ ] Review threats, guardrails, controls, tests and residual risks.
- [ ] Check all Well-Architected pillars, capacity, operations, recovery and lifecycle.
- [ ] Verify patterns, roots, state, policy scope and separate gate acceptances.
- [ ] Produce and inspect the requested diagrams. Validate links and sources.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| AKS-OPEN-001 | 001, AKS-DEC-001 | Confirm consumers, mode compatibility, region, limits and versions using current primary sources. | Platform owner and evidence verifier | Review and source dates missing. Open. |
| AKS-OPEN-002 | 002, 003, AKS-DEC-002 and 003 | Decide Day-0 API access, management path, network, egress, identity, TLS and key responsibilities. | Network and security owners | Approved flows and tests missing. Open. |
| AKS-OPEN-003 | 004 to 006, AKS-DEC-004 and 005 | Agree targets, capacity, costs, support, recovery and ownership. | Platform, operations and governance owners | Agreement and exercises missing. Open. |
| AKS-OPEN-004 | 001 to 007 | Agree whether to accept the pattern's AKS Standard mode or design Automatic. Add lifecycle controls and a security assessment. | Engineering and security | Tests, threat model and acceptance missing. Open. |
| AKS-OPEN-005 | 007, AKS-DEC-006 | Verify registry path, identity, digest and provenance integration. | Release and registry owners | Integration evidence missing. Open. |
| AKS-OPEN-006 | 005, AKS-DEC-005 | Set a maintenance window and name the owner of supported versions before 1 June 2027. | Platform owner | No window or owner. Open. |

## Related artefacts and sources

The source table under
[requirements and traceability](#requirements-and-traceability) lists the
sources by ID.

- [Private AKS pattern](../../patterns/containers/private-aks.md), buildable, and
  the [AKS module](../../../infra/terraform/modules/containers/kubernetes-service/README.md).
- [AKS runbook](../../runbooks/aks.md), untested.
- [AKS resource standard](../../standards/aks.md).
- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).
  No AKS service guide was identified in this repository.
- [Container Registry standard](../../standards/container-registry.md). It
  concerns an optional external dependency.
- [ADR catalogue](../../standards/decisions/README.md). ADR-0001 and ADR-0002
  are Recommended.

No workload composition, Azure deployment, independent security review or
independent evidence-verifier review is claimed for this design.
