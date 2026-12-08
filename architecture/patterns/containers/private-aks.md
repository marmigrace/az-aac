---
type: pattern
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private Azure Kubernetes Service cluster baseline

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. A Terraform module with mock-provider tests exists, but it does not build AKS Automatic. No automated policy checks or deployment exist |
| Version | 0.1 |
| Domain | [Containers](../../capabilities/azure-domain-register.yaml); networking, identity, security and governance dependencies |
| Owner | Platform owner unverified; Terraform and policy engineering owners to confirm |
| Last reviewed | 2026-12-08; Microsoft Learn source check only |

## Purpose and selection

Recommend a baseline for **one** private AKS Automatic cluster in an existing
virtual network. It is not a complete container platform or a workload design.
Platform context, ownership and open decisions are in the
[AKS platform reference architecture](../../reference-architectures/containers/azure-kubernetes-service-platform.md).
Check the need for Kubernetes against the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).

Microsoft recommends AKS Automatic for most new production workloads, unless
the workload needs specialised customisation or more control
([AKS Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service)).

| Requirement and source | Recommended decision | Trade-off / verification |
| --- | --- | --- |
| Production starting point, Well-Architected guide | AKS Automatic | Less control of nodes and cluster components. Confirm region and feature compatibility. |
| Private management path, [GR-001](../../guardrails/GR-001-network-isolation.md) | Private cluster with API server virtual network integration, which Automatic preconfigures; public FQDN disabled | Operators and pipelines need a connected network and private DNS. |
| Controlled egress, GR-001 | User-defined route to an external firewall or appliance | Operator must build and maintain the egress rules. |
| Identity, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Microsoft Entra ID with Azure RBAC, workload identity and a user-assigned cluster identity | Role assignments and access reviews are external. |
| Cost metadata, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Four mandatory tags on the cluster | Tags on AKS-managed resources are unverified. |

### Deviations from Microsoft defaults

These are recommended deviations. The adopting organisation decides whether to
accept them.

| Default or guidance | Baseline | Reason and trade-off |
| --- | --- | --- |
| Automatic uses an AKS-managed virtual network by default | Existing (custom) virtual network | Needed for enterprise connectivity, DNS and egress. Adds subnet, identity and rule ownership. |
| Custom-network egress can be load balancer, NAT gateway or user-defined route; the Bicep quickstart uses a load balancer | User-defined route | Central egress control under GR-001. A missing rule can break the cluster or workloads. |
| AKS creates a private DNS zone in the node resource group by default | Existing custom private DNS zone | Automatic locks the node resource group, which prevents virtual network links on the default zone. |
| A private cluster might keep a public FQDN | Public FQDN disabled | Management only over private paths. |

### When to use

Use it for Linux workloads that need Kubernetes, accept Automatic's
preconfigured settings and must keep API server access private.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| Windows node pools | Automatic does not support them | AKS Standard, separately designed |
| Long-term support, bring-your-own CNI or full control of cluster components | Beyond this baseline | AKS Standard |
| Dapr or Azure Machine Learning cluster extensions | Not supported on Automatic | AKS Standard |
| Converting an existing non-Automatic cluster | Migration to Automatic is not supported | New cluster and workload migration |
| Virtual network encryption is required | API server virtual network integration does not support it | Assess another design |
| Kubernetes interfaces are not needed | Unnecessary operating effort | [Azure Container Apps](../../reference-architectures/containers/azure-container-apps-platform.md) |

Do not make the API server public to work around a connection or DNS failure.

### Use cases

Illustrative, none tested: a platform team offers a private Kubernetes runtime to
internal services that reach their dependencies over private paths.

## Logical diagram

**Private AKS cluster, logical view.** Maturity: guidance; not deployed. Version
0.1, 2026-12-08; owner as above.
[Source](../../diagrams/private-aks-logical.mmd).

```mermaid
flowchart LR
  operators["External: operators and release agents<br/>on a connected private network"]
  dns["External: custom private DNS zone"]

  subgraph vnet["Trust boundary: virtual network (external)"]
    api["Not in code: API server endpoint<br/>delegated API server subnet"]
    system["Not in code: managed system node subnet"]
    nodes["Not in code: user node subnet<br/>workload pods"]
  end

  subgraph managed["Trust boundary: AKS-managed"]
    control["Not in code: AKS Automatic control plane<br/>and managed system node pools"]
  end

  egress["External: firewall or network virtual appliance"]
  acr["External: private container registry"]
  entra["External: Microsoft Entra ID"]
  monitor["External: monitoring and security services"]

  operators -->|"resolve API name"| dns
  operators -->|"manage over TCP 443"| api
  operators -->|"authenticate"| entra
  control -->|"project API server endpoint"| api
  control -->|"operate system nodes"| system
  system -->|"call API"| api
  nodes -->|"call API"| api
  nodes -->|"pull images over private endpoint"| acr
  nodes -->|"outbound via user-defined route"| egress
  nodes -->|"send signals"| monitor
```

Legend: "Not in code" marks what the current module does not configure as drawn.
"External" marks what others supply. Boxes with a boundary label are trust
boundaries. The diagram shows the recommended Automatic design, not the module.

Text description: operators on a connected network resolve the private API name
and manage the cluster. AKS projects the API server into a delegated subnet.
Nodes pull images privately and send outbound traffic through an external
firewall. Ingress is not shown because it is not designed.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Cluster | AKS Automatic, private | Runs workloads; Azure manages system node pools and node provisioning | Required | Platform |
| API access | API server virtual network integration | Private endpoint for the Kubernetes API | Required | Platform and network |
| Pod networking and policy | Azure CNI Overlay with Cilium (Automatic networking) | Pod connectivity; supports network policy | Required; confirm with custom network | Platform; workload teams write policies |
| Egress | User-defined route and firewall | Controls outbound traffic | Required; external | Network |
| Registry | Private container registry | Supplies images | Required; external | Registry owner |
| Ingress | Not selected | Receives client traffic | Workload dependent | Platform and workload |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Operators and pipelines | API server | Manage and deploy | HTTPS (TCP 443); Microsoft Entra ID |
| Nodes | API server | Cluster communication | TCP 443 and 4443; node identity details unverified |
| Nodes | Registry | Pull images | HTTPS over a private path; managed identity, to be verified |
| Nodes and pods | Firewall | Outbound traffic | Rules TBD; workload identity for Azure services |

## Assumptions, dependencies and constraints

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Region | Platform operator | Check the Automatic region list in the [private custom network quickstart](https://learn.microsoft.com/en-us/azure/aks/automatic/quick-automatic-private-custom-network), and quota. |
| API server subnet | Network owner | Dedicated, delegated to `Microsoft.ContainerService/managedClusters`, at least /28. AKS reserves at least nine addresses. |
| System and user node subnets | Network owner | Sizes not decided. Plan for scaling and upgrades. |
| NSG rules | Network owner | Allow the traffic listed for [API server virtual network integration](https://learn.microsoft.com/en-us/azure/aks/api-server-vnet-integration) and the quickstart. |
| Egress route and firewall | Network owner | `0.0.0.0/0` route to a gateway or appliance, with [AKS outbound type](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype) `userDefinedRouting`. Allow the AKS required outbound rules. |
| Private DNS | DNS owner | For API server virtual network integration, [private DNS zone](https://learn.microsoft.com/en-us/azure/aks/private-clusters) names take the `private.<region>.azmk8s.io` form. Custom DNS servers must resolve it. Do not change or delete the zone after cluster creation. |
| Cluster identity | Identity owner | User-assigned; Network Contributor on the virtual network for node auto-provisioning and on the API server subnet; Private DNS Zone Contributor for the custom zone. Review this scope against least privilege. |
| User access | Identity owner | Azure Kubernetes Service Cluster User role plus a suitable AKS RBAC role. |
| Management and pipelines | Platform and release owners | Connected network required. Azure DevOps Microsoft-hosted agents are not supported with private clusters. |
| Registry path | Registry and network owners | Private endpoint or peering and pull permission. See the [private ACR pattern](private-acr.md), which is not verified in Azure. |
| Resource providers | Subscription owner | Preregister `Microsoft.PolicyInsights`; confirm other prerequisites in the quickstart. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Partial. The module builds a private `Base` SKU cluster with its own node pools, not AKS Automatic. Maturity stays guidance because no automated policy checks exist for it |
| Terraform component | [`infra/terraform/modules/containers/kubernetes-service/`](../../../infra/terraform/modules/containers/kubernetes-service/README.md) |
| Version or revision | Wraps the Azure Verified Module `avm-res-containerservice-managedcluster` 0.9.0 with AzAPI; the module itself is not versioned. The Microsoft quickstart states that `azurerm_kubernetes_automatic_cluster` needs AzureRM provider v4.81 or later; the module does not use that resource |
| Preconfigured baseline | In code: private cluster, public FQDN disabled, existing node subnet, user-assigned identity, mandatory tags. Not in code: Automatic, API server virtual network integration, custom private DNS zone. The outbound type is an operator input, not fixed to a user-defined route |

### Deployment entrypoint

| Field | Value |
| --- | --- |
| Root configuration or deployment mechanism | [Single-service root](../../../infra/terraform/examples/kubernetes-service/README.md); it deploys the module's variant, not the Automatic baseline |
| Terragrunt orchestration | None exists |
| Prerequisites | Terraform 1.9 or later (below 2.0) and AzAPI 2.12; operator inputs are the root's variables. Permissions not defined |
| State and migration | No backend is configured. Terraform state can hold cluster credentials; protect it. Migration not designed |
| Deployment steps | Gap; the root README covers local validation and tests only |
| Verification evidence | Mock-provider tests exist; the module README records an offline plan on 2026-12-08. Nothing deployed to Azure |

| Recommended parameter for the Automatic baseline | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| `name`, `location`, `resource_group_name` | String; required | Supported region | Placement |
| `api_server_subnet_id` | String; required | Delegated, at least /28 | Private API access |
| `node_subnet_id`, `system_node_subnet_id` | String; required | Existing subnets | Node placement |
| `private_dns_zone_id` | String; required | Provider support for Automatic unverified | Private name resolution |
| `identity_id` | String; required | User-assigned identity with roles above | Network and DNS permissions |
| `tags` | Map; required | GR-003 keys | Cost allocation |

The baseline treats private cluster, disabled public FQDN and user-defined
routing as fixed; changing any of them invalidates it. The module fixes only the
first two. It requires `outbound_type` and also accepts NAT gateway and load
balancer values, so choose `userDefinedRouting` to follow the baseline.

The module does not accept `api_server_subnet_id`, `system_node_subnet_id` or
`private_dns_zone_id`, and takes `parent_id` in place of `resource_group_name`.
It also needs `admin_group_object_ids`, `system_node_pool` and `user_node_pool`;
see [variables.tf](../../../infra/terraform/modules/containers/kubernetes-service/variables.tf).
It outputs cluster ID, name, private FQDN, OIDC issuer URL and kubelet identity,
not the node resource group ID.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Automatic, custom network, private | Baseline | Unverified; test in the chosen region | Guidance only; not in code |
| AKS Standard, private | Conditions under "When not to use" | Pools default to zones 1, 2 and 3; behaviour untested | The module builds this kind of cluster, but this pattern does not design it; operator must check the Well-Architected recommendations that Automatic would preconfigure |
| Network isolated cluster | No outbound internet allowed | Unverified | Not designed |
| Multi-region | Regional failure must be tolerated | Not designed; Microsoft advises multiple regions for critical workloads | Workload design needed |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | Automatic includes uptime and pod readiness SLAs; these are not workload targets. Workload teams set replicas, probes, resource requests and pod disruption budgets. Backup and recovery are not designed. |
| Security | Automatic enforces deployment safeguards and baseline Pod Security Standards. Defender for Containers, network policies, secrets handling and ingress web application firewall are not designed. Use separate clusters for unrelated workloads where strong isolation is needed. |
| Cost Optimization | Automatic uses the Standard tier. Node, firewall, registry and monitoring costs and budget are not estimated. |
| Operational Excellence | Automatic upgrades the cluster and node images; set planned maintenance windows and test workload compatibility. |
| Performance Efficiency | Node auto-provisioning, HPA, KEDA and VPA are available by default; workload teams must configure and load test scaling. |
| Identity | Azure RBAC and workload identity are preconfigured. Verify local accounts are disabled, as Microsoft recommends. |
| Network | On AKS 1.36 and later, new Automatic clusters default to Gateway API through application routing. Private ingress is a gap; the quickstart sample exposes a public IP address, so do not copy it. |
| Data | Persistent storage, encryption key choice and data recovery are not designed. |
| Operations | Confirm metrics and log collection after deployment: some monitoring defaults apply only to CLI or portal creation, so Terraform may need explicit configuration. |

## Requirement inheritance

No requirement register exists for this slice yet, so there is no
`private-aks.requirements.yaml`. No requirement is claimed as inherited, met or
verified. The solution architect must create the register before this pattern
can progress. The `AKS-REQ` identifiers in the reference architecture are not
a register.

## Guardrail lifecycle mapping

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../guardrails/GR-001-network-isolation.md): private API, controlled ingress and egress | Gap | Gap | Gap; no definition or assignment | No controls; policy and network owners |
| [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption, TLS and identity | Gap | Gap | Gap; no definition or assignment | No controls; security and policy owners |
| [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): mandatory tags | Gap | Gap | Gap; no definition or assignment | No controls; governance and policy owners |

No Checkov check, OPA policy or Azure Policy definition exists for the AKS
module. Its input validation and mock tests are not guardrail controls.
Existing ACR and virtual network controls do not cover AKS. Automatic's
built-in safeguards are service behaviour, not evidence of these guardrails.
Runtime compliance, drift and exception handling are not designed.

## Tests and validation

| Requirement or control | Test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Private API | Resolves and connects from approved networks only; no public FQDN | Not run | Network |
| Egress | Required destinations succeed; others are denied and logged | Not run | Network |
| Access | Authorised roles succeed; others and local credentials are denied | Not run | Identity |
| Image pull | Pull succeeds over the private path | Not run | Registry |
| Guardrails | Compliant and non-compliant cases for each engine | Gap; no controls | Policy engineering |
| Upgrade and recovery | Workload stays within agreed targets | Not run; targets not agreed | Operations |

## Operations

Operators must supply the dependencies above, grant access, configure
monitoring, alerting, maintenance windows and backup, and test connectivity
after each network or DNS change. No runbook exists. No exception is recorded.

## Known limitations

- The Automatic baseline is not implemented. The module builds a different
  variant, has mock-provider tests only and has not been deployed.
- No automated policy checks exist for the module.
- Private ingress, custom DNS support for Automatic in Terraform,
  backup, threat protection and zone behaviour are unresolved.
- Service levels, capacity, recovery targets and cost are not agreed.

## Related artefacts and sources

- [AKS platform reference architecture](../../reference-architectures/containers/azure-kubernetes-service-platform.md)
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) and
  [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md), both Recommended

Microsoft Learn, opened 2026-12-08:

- [What is AKS Automatic?](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)
- [Private AKS Automatic cluster in a custom virtual network](https://learn.microsoft.com/en-us/azure/aks/automatic/quick-automatic-private-custom-network)
- [API server virtual network integration](https://learn.microsoft.com/en-us/azure/aks/api-server-vnet-integration)
- [Private AKS clusters](https://learn.microsoft.com/en-us/azure/aks/private-clusters)
- [AKS outbound types](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype)
- [AKS Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service)
