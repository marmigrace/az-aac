---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Container Instances technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Containers, with networking, identity, security and management dependencies |
| Owner | A container platform owner is recommended. The accountable owner is unverified. |
| Last reviewed | 2026-12-08. Repository context and authoring source check, not an independent evidence review. |

## Business need and platform outcome

Azure Container Instances (ACI) runs Linux or Windows containers without virtual machines (VMs) to manage or a higher-level service to adopt (ACI-SRC-003). This design is for a platform team that offers ACI to other teams. It is not a workload architecture. Nothing here is deployable yet.

The thing you create is a **container group**: one or more containers that are deployed together and share the same infrastructure (ACI-SRC-009). A **network-integrated group** is a container group deployed into a subnet of an Azure virtual network (VNet).

The recommended outcome is a controlled interface for short-lived or other suitable container execution, without operating VMs. The [programme](../../../COVERAGE.md) and task request (ACI-SRC-001) call for this reusable platform. Sponsor, baseline, targets and success measures are unverified.

### Start here

1. Check that ACI fits, using [Applicability and boundaries](#applicability-and-boundaries). You are done when no "do not use" line applies to you.
2. Read the known limits. Choose the operating system and network mode. You are done when the chosen combination hits no blocker.
3. Make the [runtime choices](#runtime-choices): restart policy, zone, replacement and scale. You are done when each has a named owner.
4. Ask the network, identity and registry owners for the subnet, outbound path, DNS, identity, role assignment and registry. You are done when each has agreed or refused.
5. In an environment you are authorised to use, test one group. It worked only if all of these are true:
   - The image is pulled by digest.
   - The group is running, or a run-once task ends with the expected exit code.
   - Logs are visible to operators.
   - A path that should be denied is refused.

The [private Linux job pattern](../../patterns/containers/containers-containerinstances-standard.md) covers the group in step 5. Deployment remains blocked pending provider confirmation and a registry exception. A direct apply and destroy of the example on 2026-12-15 used a Microsoft sample image and did not test the job or these steps.

## Applicability and boundaries

**Consider ACI when:**

- You need individual container execution, such as burst work, task automation or build jobs (ACI-SRC-010).
- You can accept its networking, lifecycle, scale and operational limits.

**Do not use ACI when:**

- You need a long-running web application or API. The [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md) excludes these.
- You need Kubernetes orchestration or a managed application platform. Evaluate [AKS](azure-kubernetes-service-platform.md) (Azure Kubernetes Service) or [Container Apps](azure-container-apps-platform.md).
- You expect built-in scale, load balancing or certificates. ACI does not provide them. To run five instances you create five (ACI-SRC-010).
- Your design needs a combination that the known limits rule out.

Do not assume ACI provides a scheduler, service platform, persistent storage, stable endpoints or orchestration equivalent to AKS or Container Apps. Builds, application logic, data stores, workload availability and workload-specific security remain external.

Assume an authorised landing zone, identity, DNS (name resolution), image registry, monitoring and support can be supplied. Before onboarding, verify:

- Linux or Windows image compatibility and licensing.
- Region, quotas and container group capacity.
- Networking and service dependencies.
- Public or private exposure, subnet integration, DNS, address lifecycle, registry pull and runtime administration for each candidate variant.

Baseline and implemented target are unknown.

### Known limits: data loss, replacement and restarts

- You cannot add availability zones to an existing nonzonal group, or change a group's zone. You must delete the group and create another (ACI-SRC-009). Save any data you need first.
- A restart may change the group's IP address. Do not hard-code it (ACI-SRC-003).
- Platform maintenance may restart container groups (ACI-SRC-003).
- ACI is a single-region service. If the region is unavailable, so are its groups (ACI-SRC-009).

### Known limits: operating system and images

- Only x64 (AMD64) images are supported, not ARM64 (ACI-SRC-003).
- Container images cannot be larger than 15 GB. Larger images may cause unexpected behaviour. Privileged container operations are not allowed (ACI-SRC-003).
- These are currently Linux only: multiple containers per group, volume mounting (including secret volumes) and Azure Monitor resource usage metrics (ACI-SRC-003).
- **A Windows group in a VNet cannot generate a managed identity token** (ACI-SRC-007). Do not offer that combination where code in the container needs a workload identity.
- Windows containers do not have the metadata server. Outside a VNet, code must use `IDENTITY_ENDPOINT` and `IDENTITY_HEADER`. `az login` and libraries that depend on the metadata server do not work (ACI-SRC-007).

### Known limits: network-integrated groups

From the virtual network page (ACI-SRC-005):

- Currently, no public IP address or fully qualified domain name (FQDN) on the group.
- No global (cross-region) VNet peering. Currently, no IPv6.
- The group does not read or inherit the VNet's DNS settings. Set DNS on the group, and test private endpoint and hub DNS names.
- The subnet is delegated to ACI, can contain only container groups and must be in the same subscription as the group.
- Microsoft advises a subnet of at least /24, because smaller ones are known to cause "subnet full" failures. The tutorial in ACI-SRC-006 gives /29 as the smallest supported size.
- Scale in increments of 1000 groups per subnet and do not exceed 3000.
- Connecting to a storage account requires a service endpoint. Check this against the private endpoint default in GR-001.
- Outbound ports 25 and 19390 are not currently supported. The same page says port 19390 must be open in a firewall for Azure portal connections.
- From a private registry (one without a public IP address), ACI can pull only from Azure Container Registry (ACR).

**Outbound traffic is unresolved, because Microsoft's pages conflict.** The overview and virtual network page say a NAT (network address translation) gateway is the only supported outbound configuration (ACI-SRC-003, ACI-SRC-005). A tutorial routes group traffic through Azure Firewall with a user-defined route (ACI-SRC-006). Confirm support for forced egress with Microsoft before relying on either.

A NAT gateway does not filter by destination. If you require central egress inspection, and Microsoft has not confirmed the firewall route, do one of these:

- Record the [GR-001](../../standards/all-resources/GR-001-network-isolation.md) direct-egress exception, with compensating controls, approver and review date.
- Do not use ACI.

Either way, define outbound network security group rules on the subnet and test them.

### Secrets

A shell variable only supplies the deployment input. Passing its contents as an ordinary ACI environment variable can expose the value in the group properties. For an application secret the group needs at start-up, supply the value through the service's `secureValue` field and keep the deployment input out of source control and logs. [Microsoft Learn: secure environment values](https://learn.microsoft.com/azure/container-instances/container-instances-environment-variables).

Recommended, in this order, under [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md):

1. Use a managed identity where the target service supports it.
2. Otherwise keep the secret in an approved managed secret store, such as Key Vault read with a managed identity (ACI-SRC-007).
3. If you must pass a secret into the group, use a secure environment value (`secureValue`) or, on Linux only, a secret volume (ACI-SRC-008).

Do not put secrets in plain environment variables, because their values show in the group's properties. A secure value can still be read from inside the container, so restrict command access to running containers (ACI-SRC-008). A Windows group in a VNet cannot use steps 1 or 2 from code.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised teams request container groups and supply approved configuration. Operators use a versioned management and deployment interface. Client and API versions, tenancy and eligibility TBD (to be decided). | Platform and consumer owners. Agreement missing. |
| Variants and prerequisites | Candidates: Linux or Windows, public or network-integrated, and isolated or shared groups (the sharing model is undecided). Subject to verified service support and the known limits. No variant is currently supported by contract. Supply image, registry access, capacity, flow and data requirements. | Platform, network, release and consumer owners. Compatibility matrix missing. |
| Service expectations | Availability, support hours, provisioning, restart, recovery time and recovery point objectives (RTO and RPO), retention and capacity targets TBD. No service level objective is committed. | Accountable owner and agreement unverified. |
| Ownership | Recommended: the platform team provisions groups and common access controls. Consumers own image, configuration, workload data and recovery acceptance. Enterprise owners provide dependencies. Runtime access and escalation boundary require agreement. | Handoffs and provider responsibilities unverified. |

## Requirements and traceability

These are example design needs derived from the request and guardrails. They are not approved targets. Your organisation supplies its own requirements and values. Bare numbers in later tables denote ACI-REQ identifiers. GR means guardrail and ADR means architecture decision record.

| Source ID | Source and verification |
| --- | --- |
| ACI-SRC-001 | This repository's [programme](../../../COVERAGE.md) and the task request, 2026-12-08. Background only: not a requirement authority for adopters, and no approval of this design. |
| ACI-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), read 2026-12-08. GR-001 applies to workload and shared network paths. |
| ACI-SRC-003 | [ACI overview](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview), checked 2026-12-08. An evidence review the same day added the outbound, Linux-only and credential limits. |
| ACI-SRC-004 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md), Recommended 2026-12-07. [Container patterns](../../patterns/containers/README.md) and [landing zone network root](../../../infra/terraform/environments/reference-landing-zone/README.md), read 2026-12-08. |
| ACI-SRC-005 | [Virtual network scenarios](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-virtual-network-concepts), checked 2026-12-08. |
| ACI-SRC-006 | [Static egress IP through Azure Firewall](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-egress-ip-address), checked 2026-12-08. |
| ACI-SRC-007 | [Managed identities](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-managed-identity), checked 2026-12-08. |
| ACI-SRC-008 | [Environment variables and secure values](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-environment-variables), checked 2026-12-08. |
| ACI-SRC-009 | [Reliability in ACI](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-instances), checked 2026-12-08. |
| ACI-SRC-010 | [Best practices and considerations](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-best-practices-and-considerations), checked 2026-12-08. |
| ACI-SRC-011 | [Image pull from ACR with a managed identity](https://learn.microsoft.com/en-us/azure/container-instances/using-azure-container-registry-mi) and [ACR trusted services](https://learn.microsoft.com/en-us/azure/container-registry/allow-access-trusted-services), checked 2026-12-08. |
| ACI-SRC-012 | [Restart policies](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-restart-policy), checked 2026-12-08. |

| Requirement | Source and acceptance | Response / pattern | Validation and owner |
| --- | --- | --- | --- |
| ACI-REQ-001 | Offer controlled container execution and a consumer interface (SRC-001, 003). Versions and eligibility TBD. | ACI-DEC-001. See the [private job profile](#pattern-selection). | Verify OS, group and deployment compatibility. Platform owner. |
| ACI-REQ-002 | Restrict network paths and protect identity and data (SRC-002). Flows, access and exceptions TBD. | ACI-DEC-002, GR-001 and GR-002. Network pattern may contribute. | Positive and negative network, identity, encryption and admin tests. Security and network owners. |
| ACI-REQ-003 | Operate and recover execution (SRC-001). Availability, RTO, RPO and retention TBD. | ACI-DEC-003. The [runbook](../../runbooks/container-instances-operations.md) covers restart and checkpoint reconciliation. | Restart, dependency and data restore exercises. Operations and consumer owners. |
| ACI-REQ-004 | Manage capacity, performance and cost allocation (SRC-001, 002). Quotas, budget and tag values TBD. | ACI-DEC-004, GR-003. | Load, limit, tagging and billing tests. Platform and FinOps (cloud cost management) owners. |
| ACI-REQ-005 | Control image supply and lifecycle (SRC-001, 004). Provenance and release criteria TBD. | ACI-DEC-005. The [private ACR pattern](../../patterns/containers/private-acr.md) is buildable, but as built does not meet the ACI pull prerequisite. | Validate pull identity, path, digest and provenance. Release and platform owners. |

| Record | Version, provenance and source of truth | Trace and action |
| --- | --- | --- |
| ACI-REQ-001–005 and ACI-DEC-001–005 | This design v0.1. Enterprise requirements, decision authority and approval record unverified. | Platform owner to agree criteria and review choices. |
| ADRs and patterns | ACI-SRC-004. Repository working-tree revision unrecorded. Both ADRs are Recommended. | 002, 005. Verify applicability, versions and dependencies. |
| Controls and evidence | ACI-SRC-002 and the [control inventory](../../../infra/policy-as-code/README.md). Tested revision unrecorded. | 002, 004–005. Security and engineering to establish scoped coverage and evidence. |

No shared machine-readable traceability model or canonical cross-artefact evidence record was identified. The repository owner is to confirm provenance and tested revision. A file existing is not deployment evidence.

## Platform architecture

### Topology and flows

The image pull has a network dependency and an identity dependency. The proposed layout below shows the two subnets needed for a private registry endpoint.

![A container group uses a user-assigned identity to pull an image via a private endpoint on a separate subnet. The endpoint connects to the registry service.](../../diagrams/aci-private-registry-pull.drawio.svg)

The registry owner must also address the [trusted services prerequisite](#image-pull-from-a-private-registry). The repository's ACR module disables that bypass. This path remains untested. [Editable draw.io diagram](../../diagrams/aci-private-registry-pull.drawio).

Recommended flows, not deployment evidence:

1. A consumer requests execution with an approved image and configuration. An authorised operator or deployment identity crosses the Azure management-plane boundary. Protect configuration, state and permissions.
2. ACI retrieves the image from an external registry using a supported identity and network path. Registry and runtime owners must validate DNS, reachability and pull authorisation. The management path is not automatically the image data path.
3. Container groups exchange traffic with clients and external data or services only through agreed ingress and egress boundaries. Validate network mode, group communication, DNS and address lifecycle for the chosen variant. Do not infer private access or fixed addresses.
4. Runtime and platform telemetry goes to external monitoring. Application data, if any, crosses a separate storage boundary. Operators need supported logs, diagnostics and incident access. Do not assume host or interactive shell access is always available.

All elements are recommended or externally supplied. Regional placement, runtime isolation, endpoints, service-specific private connectivity and control and data paths remain unverified for this design.

### Components, standards and interfaces

Use the [Container Instances standard](../../standards/container-instances.md) alongside the [Container Registry](../../standards/container-registry.md) and [Virtual Network](../../standards/virtual-network.md) standards where applicable.

| Building block | Role and requirements | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| ACI and container groups | Managed container execution (001, 003–004) | Management configuration, OS and resources. Current versions, quotas and group behaviour to verify. | Platform owner. Sources ACI-SRC-003 to 012, no live test evidence. |
| Registry and release | Approved image supply (005) | External registry and release process. Verify identity, digest reference support and pull path. | Registry and release owners. [ACR platform](azure-container-registry-platform.md) design. |
| Identity and network | Management, image and workload trust paths (002) | Enterprise access, DNS, routes and connectivity. Verify actual runtime integrations. | Identity and network owners. Assignments and modes unknown. |
| Data and secrets | External data and sensitive configuration (002–003) | Approved stores, encrypted transport and recovery. See [Secrets](#secrets). Lifecycle unverified. | Consumer, security and data owners. |
| Telemetry and governance | Incident and cost handling (003–004) | Collection, retention, alert routing, tag catalogue and policy scopes are supplied externally. | Operations and governance owners. Evidence missing. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies scope and shared services. Platform checks region, quotas and placement. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking only for this design. |
| Identity | Identity owner provides scoped deployment and pull identities. Consumer requests workload access. | Image pull from ACR needs a user-assigned identity (SRC-011). Windows VNet token limit applies (SRC-007). Not tested. |
| Networking | Network owner supplies flow matrix, DNS, egress and segmentation. Consumer specifies traffic. | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended. See [network limits](#known-limits-network-integrated-groups). Forced egress and private pull are untested. A [NAT gateway design](../networking/nat-gateway-platform.md) and a [guidance pattern](../../patterns/networking/natgateway-standard.md) exist (Azure tests not run). |
| Governance | Governance owner agrees tags, policy scopes and exceptions. Engineering implements controls. | GR-001–003. Live assignments unknown. |
| Monitoring and recovery | Operations routes platform alerts. Consumer owns application telemetry and validates data recovery. | Runtime diagnostics, retention and restore runbooks unverified. |

## Technical design and decisions

All local decisions are recommendations. Decision authority and acceptance are unverified. Product behaviour and limits not covered by the sources above require current primary-source verification.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| ACI-DEC-001 | 001, 003 | Offer a constrained container group interface where simple execution fits. It avoids VM management but does not promise a higher-level orchestrator. | Recommended. Platform owner. |
| ACI-DEC-002 | 002 | Document and restrict management, ingress, egress, image and data paths under GR-001 and GR-002. Assess ADR-0001 only where the service supports the design. | Recommended. Security and network owners. |
| ACI-DEC-003 | 003 | Agree the [runtime choices](#runtime-choices), monitoring, recovery and data ownership before onboarding. Application recovery remains a consumer responsibility. | Recommended. Operations and consumer owners. |
| ACI-DEC-004 | 004 | Set catalogue limits only after regional, quota and representative testing. Tag supported resources under GR-003. | Recommended. Platform and FinOps owners. |
| ACI-DEC-005 | 005 | Assess ADR-0002's recommended recorded digest and provenance process with an external registry. Meet the [pull prerequisites](#image-pull-from-a-private-registry) and test the pull before use. | Recommended. Release and platform owners. |

### Runtime choices

| Choice | Options and when to pick each | Owner |
| --- | --- | --- |
| Restart policy (SRC-012) | `Always` (the default) for processes that should keep running. `OnFailure` for tasks that should retry after failure. `Never` for tasks you do not want restarted after success. With a nonzero exit code, the platform might restart even under `Never`. | Consumer owner. |
| Zone placement (SRC-009) | Zonal to choose the zone, usually as two or more groups in different zones. Nonzonal if the workload accepts downtime from a zone problem. Zonal groups need the Standard SKU, are not available with the Confidential SKU, and support Linux and Windows Server 2019. Spot groups are always nonzonal. | Consumer owner, platform owner to offer. |
| Replacement after zone or region failure (SRC-009) | For groups you create yourself, you detect the failure, redirect traffic and fail over. Name who does it and how. | Operations and consumer owners. |
| Scale-out (SRC-009, 010) | Create more groups yourself and route traffic to them. NGroups (preview) can manage several groups, and needs its own assessment. | Consumer owner. |

### Image pull from a private registry

Microsoft's instructions for pulling from ACR with a managed identity require (SRC-011):

- A Premium registry with **trusted services enabled**.
- A user-assigned identity. That page says system-assigned identity pulls are not supported. The trusted services page says either type works. Recommended: use user-assigned.
- A role for the identity on the registry: `AcrPull`, or `Container Registry Repository Reader` for registries using attribute-based access control (ABAC).
- For a private endpoint: a network-integrated group, with the endpoint in a different subnet from the delegated one. The same subnet makes deployment fail.

Microsoft also says this access can be configured only through an ARM or Bicep template or the latest Azure CLI. Terraform support is unverified.

**Warning: the [private ACR pattern](../../patterns/containers/private-acr.md) as built does not meet the trusted services prerequisite.** Its module sets the trusted-services bypass to `None`. Expect the pull to fail until a reviewed variant exists or a test proves otherwise. A bypass change needs engineering and architecture review and the GR-001 exception process.

A public (not network-integrated) group has no path to a private endpoint. It is therefore not expected to pull from this private baseline (inference, to be tested). Using one needs a different registry design or an approved GR-001 exception. Do not open the registry without it.

### Alternatives and variants

| Option | IDs and fit | Trade-off / status |
| --- | --- | --- |
| Linux or Windows containers | 001, 004–005. Candidates where image, licence and regional support fit. | Features and networking differ. See the known limits. Verify each combination. No variant approved. |
| Public or network-integrated group | 002–003. Assess reachability and exposure needs. | A public group can have a public IP address and FQDN. A network-integrated group cannot, and its outbound design is unresolved. Public exposure requires documented justification and any required exception. Neither selected. |
| [AKS](azure-kubernetes-service-platform.md) | 001, 003–004. Evaluate when Kubernetes-facing orchestration or controls are required. | Different API, operations and responsibility model. No equivalence or selection implied. |
| [Container Apps](azure-container-apps-platform.md) | 001, 003–004. Evaluate when a managed application platform is required. | Different ingress, scaling and environment contract. Verify fit independently. No equivalence implied. |

## Security and threat model

Assets include images, registry permissions, deployment configuration and state, runtime identities, secrets, data and logs. Trust boundaries and flows are above. No threat model or risk acceptance was identified. The security owner is to assess.

| Threat | Requirements / controls | Recommended mitigation and owner | Tests and residual risk |
| --- | --- | --- | --- |
| ACI-TH-001: unauthorised management or runtime access | 001–002, GR-002 | Separate deployment, pull and workload access. Minimise privilege and verify supported operational access. Identity and security owners. | Negative access and audit tests missing. Privilege misuse remains unaccepted. |
| ACI-TH-002: unexpected ingress, egress or lateral access | 002, GR-001 | Review exposure, DNS, group boundaries, subnet rules and allowed paths. Do not treat a NAT gateway as destination filtering. Network owner. | Reachability and denial tests missing. Shared network risk unaccepted. |
| ACI-TH-003: malicious or substituted image | 005, GR-002, ADR-0002 (Recommended) | Verify provenance, digest and pull permissions. Release and security owners. | Runtime digest and integration tests missing. A digest alone does not establish safety. |
| ACI-TH-004: secret disclosure or data loss | 002–003, GR-002 | Follow [Secrets](#secrets). Protect configuration, logs and data paths. Define external persistence and restore. | Secret, encryption and recovery tests missing. Residual risk owner and acceptance unknown. |

## Pattern selection

The [pattern catalogue](../../pattern-catalogue.md) lists the ACI pattern (`containers-containerinstances-standard`) as guidance with an offline example.

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| 001–004 | The [private Linux job pattern](../../patterns/containers/containers-containerinstances-standard.md) is guidance. See the [container index](../../patterns/containers/README.md). | One private group with an external checkpoint. Engineering must confirm network and identity support and the registry owner must approve the pull path. |
| 005 | [Private ACR](../../patterns/containers/private-acr.md) component exercised in the [ACR component test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md). | External registry component only. Premium, with private endpoint, DNS and pull identity dependencies. **Bypass `None` conflicts with the [ACI pull prerequisite](#image-pull-from-a-private-registry).** ACI compatibility and digest support unverified. |
| 002 | [VNet pattern](../../patterns/networking/virtual-network.md), component exercised in the [virtual network component test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Potential network dependency only. It does not establish the ACI subnet, NAT gateway, routing, DNS or registry connectivity. |

## Well-Architected Framework and evidence

This is a platform view, not certification. The [Microsoft Well-Architected Framework (WAF) pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars) are a reference, checked 2026-12-08. A documentation search on 2026-12-08 found no WAF service guide for ACI.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 003, DEC-003 | A group is in one zone or nonzonal. Microsoft recommends at least two groups in two zones, and liveness and readiness probes. Its pages advise you to consider (SRC-009) or run (SRC-010) groups in more than one region. For groups you create yourself, failover is yours (SRC-009). Restart, dependency failures and state recovery need explicit design. No recovery targets or exercises. |
| Security | 002, 005, DEC-002 and DEC-005 | Tight paths and limited privileges add integration effort. Image, network and admin controls need threat review. |
| Cost Optimization | 004, DEC-004 | See cost drivers below. Prices, licence, utilisation and attribution are unverified. |
| Operational Excellence | 003, 005, DEC-003 and DEC-005 | Simpler VM operations do not remove image, log, incident and change duties. Diagnostic access and the operating procedure need live verification. |
| Performance Efficiency | 001, 004, DEC-001 and DEC-004 | Resource and regional limits, provisioning latency and demand need representative tests. Network-integrated deployments are typically slower (SRC-005). No scale guarantee. |

Cost drivers to estimate:

- **Every group:** allocated vCPU and memory, billed by the second (SRC-003). Run time depends on the restart policy (SRC-012). More zones or regions mean more groups. Zone selection itself has no extra cost (SRC-009).
- **Network-integrated groups:** standing cost of a NAT gateway and public IP address, or a firewall if that route is confirmed.
- **Private registry pattern:** standing cost of a Premium registry and private endpoint.
- **All variants:** log ingestion and retention.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence / action |
| --- | --- | --- | --- |
| Onboarding | Check OS, region, quota, network mode, image access, licence and approved inputs. | Supply image provenance, capacity, flows, data and operational contacts. Validate compatibility. | Agreement and support matrix missing. |
| Operations | Monitor provisioning, execution and shared dependencies. Define incident access, escalation and cost review. | Diagnose the application, maintain image and data, and validate recovery. Registry and network owners support dependencies. | Agree logging, supported diagnostics and retention. Exercise the runbook. |
| Change and transition | Version deployment inputs and images. Assess API, OS, identity, DNS and consumer impact. Stage rollout and define rollback triggers. | Test image and application compatibility. Approve migration and data recovery. | Rollback may not reverse external data changes. Define restore before rollout. Enabling or updating an identity restarts the group (SRC-007). |
| Exceptions and deprecation | Record scope, risk, compensation, approver, review or expiry, and notices. | Risk owner accepts any exception and plans migration. | No exception, schedule or approval evidenced. |
| Offboarding | Revoke grants and retire groups after authorisation. Coordinate state, log and secret retention. | Confirm data export, disposal and closure before groups are deleted. | Offboarding procedure untested. Evidence missing. |

## Deployment and guardrails

The Terraform example uses an existing subnet, registry and identity. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. Cross-domain composition belongs there, and modules are not roots. Engineering must establish versions, protected state and backend ownership, and dependencies before deployment.

| Requirements | Pattern / component and entrypoint | Inputs and evidence |
| --- | --- | --- |
| 001–004 | Private Linux job [module](../../../infra/terraform/modules/containers/container-instances/README.md), [example](../../../infra/terraform/examples/container-instances/README.md) and [runbook](../../runbooks/container-instances-operations.md). | AzureRM 4.81.0. Supply the region, image digest, subnet, identity and review references. Engineering must verify capacity and record live results. |
| 005 | [ACR module and single-service root](../../../infra/terraform/examples/container-registry/README.md). | Registry only, not ACI, with [bypass `None`](#image-pull-from-a-private-registry). The root expects an existing protected backend. The ACR pattern documents Terraform and provider versions and external network, DNS and identity inputs. The ACR test covered registry settings. Backend integration and an ACI pull remain unverified. |

| Requirements / guardrail | Checkov | OPA and tests | Azure Policy | Coverage and action |
| --- | --- | --- | --- | --- |
| 002 / GR-001 network boundaries | [ACR public-access check](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py), registry only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_001.rego), [test](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json), assignment unverified. | Partial ACR setting, not ACI paths, DNS or network isolation. Network and policy owners. |
| 002, 005 / GR-002 encryption, TLS and identity | [ACR admin check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py), registry only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_002.rego), [test](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json), assignment unverified. | The admin setting is not a complete encryption, TLS or identity control. ACI coverage missing. Security and policy owners. |
| 004 / GR-003 tags | [ACR check](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), registry only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_003.rego), [test](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json), assignment unverified. | Partial tag-key coverage, not ACI resources or approved values. Policy owner. |

See the [ACR control inventory](../../../infra/policy-as-code/ACR.md) for scope and known issues. A file existing does not prove equivalence, test success or enforcement. The separate [ACI-STD-004](../../../infra/policy-as-code/opa/container-instances/ACI_STD_004.rego) and its [tests](../../../infra/policy-as-code/opa/container-instances/ACI_STD_004_test.rego) check only the planned private address type.
The [offline checks](../../../docs/architecture/compute-recovery/validation.md) leave effective access, real pulls, restarts and policy assignment unverified. Route implementation gaps to Terraform and policy owners through the repository owner.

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

Recommended only. The repository owner must agree decision rights and evidence.

| Gate | Required evidence / accountable reviewers |
| --- | --- |
| Design review | Platform owner reviews scope, requirements, contract, sources and gaps. Acceptance missing. |
| Architecture approval | Architecture, security, engineering and operations separately review threat model, trade-offs and handoffs. All approvals missing. |
| Deployable | Engineering, security and operations verify implementation, prerequisites, control coverage, tests and runbooks. Evidence missing. |
| Environment verification | Separately authorised operators verify region, quota, OS, pull path, runtime access, policy and recovery for the intended environment. No Azure operation authorised or performed. |

Architecture approval is not deployability, deployment or operational acceptance.

## Validation checklist

- [ ] Agree requirements, acceptance criteria, traceability and service contract.
- [ ] Verify primary sources, region, OS, quotas, network modes and operational limitations.
- [ ] Review threat model, integration flows, guardrails and all WAF trade-offs.
- [ ] Verify patterns, entrypoints, controls, test revision and live assignments separately.
- [ ] Agree operations, recovery, consumer lifecycle and separate promotion approvals.

## Open items

| Item | Related IDs | Gap / action | Owner | Status |
| --- | --- | --- | --- | --- |
| ACI-OPEN-001 | 001, 004 | Confirm consumers, OS, region, quota, licence, capacity and supported variants against current Microsoft sources. | Platform owner | Open |
| ACI-OPEN-002 | 002, 005 | Confirm forced egress support with Microsoft. Resolve the registry bypass and identity-type conflicts. Verify network mode and compatibility, and test DNS, address, egress, registry pull, digest and identity paths. | Network and release owners | Open |
| ACI-OPEN-003 | 002–003 | Verify supported diagnostics and operational access. Complete threat model, data recovery and runbooks. | Security and operations owners | Open |
| ACI-OPEN-004 | 001–005 | Check the runtime pattern against the standard. Establish controls, tested revision, policy scope and separate approvals. | Engineering, policy and repository owners | Open |
| ACI-OPEN-005 | 001–005 | Primary sources checked 2026-12-08 during authoring. Independently verify product behaviour, limits and WAF evidence for the intended context. | Evidence verifier and repository owner | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md). [AKS](azure-kubernetes-service-platform.md), [Container Apps](azure-container-apps-platform.md) and [ACR](azure-container-registry-platform.md) designs.
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md), both Recommended. [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- [Microsoft ACI overview](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview) and the other Microsoft pages listed under [Requirements and traceability](#requirements-and-traceability). [Container Registry standard](../../standards/container-registry.md).
- No ACI service guide in this repository, deployment evidence or workload composition identified.
