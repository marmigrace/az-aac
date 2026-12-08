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
| Maturity | Guidance. A Terraform module with mock-provider tests builds this cluster; nothing is deployed. Control coverage is in the [coverage register](../../standards/all-resources/coverage.yaml) |
| Version | 0.2 |
| Domain | Containers; networking, identity, security and governance dependencies |
| Owner | Platform owner unverified; Terraform and policy engineering owners to confirm |
| Last reviewed | 2026-12-08; module code and Microsoft Learn sources only |

## Purpose and selection

Recommend a baseline for **one** private AKS cluster in an existing virtual
network, with its own system and user node pools. It uses AKS Standard mode:
SKU `Base`, pricing tier `Standard`. It is not a complete container platform or a
workload design. Platform context, ownership and open decisions are in the
[AKS platform reference architecture](../../reference-architectures/containers/azure-kubernetes-service-platform.md).
Check the need for Kubernetes against the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).

| Requirement and source | Recommended decision | Trade-off / verification |
| --- | --- | --- |
| Build from code that exists and has tests | AKS Standard mode (`Base` SKU), `Standard` tier, one system and one user node pool | A documented deviation from Microsoft's recommendation of AKS Automatic. The operator owns more settings. |
| Private management path, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Private cluster; public FQDN disabled; Run Command off | Operators and pipelines need a connected network and private DNS. |
| Controlled egress, GR-001 | User-defined route to an external firewall or appliance | The module does not fix this. The operator sets `outbound_type`, and builds and maintains the route and rules. |
| Identity, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Microsoft Entra ID with Azure RBAC, local accounts off, workload identity and a user-assigned cluster identity | Role assignments and access reviews are external. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Four mandatory tags on the cluster | Tags on AKS-managed resources are unverified. |

### AKS Automatic and why this pattern does not use it

Microsoft recommends AKS Automatic for most new production workloads, unless
the workload needs specialised customisation or more control
([AKS Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service)).
**This pattern deviates from that recommendation.** The reason is practical: the
repository's module builds an AKS Standard mode cluster and has mock-provider
tests, and no Automatic module exists here. It is not a finding that Automatic is
unsuitable. If your workload has no need for the extra control, assess Automatic
first. The adopting organisation decides whether to accept the deviation.

The Automatic behaviour below comes from
[What is AKS Automatic?](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)
and the
[private custom network quickstart](https://learn.microsoft.com/en-us/azure/aks/automatic/quick-automatic-private-custom-network).

| Area | AKS Automatic would give | This pattern | What the operator owns as a result |
| --- | --- | --- | --- |
| Nodes | Managed system node pools and node auto-provisioning | Two pools with the cluster autoscaler | VM sizes, node counts, capacity and zone support |
| API access | API server virtual network integration, preconfigured | Not set | Private name resolution and testing of the management path |
| Safeguards | Deployment safeguards and baseline Pod Security Standards enforced | Azure Policy add-on on; nothing assigned | Policy assignments, pod security and exceptions |
| Pod scaling | HPA, KEDA and VPA available by default | KEDA and VPA add-ons not turned on | Turning on and configuring pod scaling |
| Upgrades | Cluster and node images upgraded for you | `stable` channel and `NodeImage` channel | Maintenance windows and compatibility tests, including for minor version changes |
| Service levels | Uptime and pod readiness SLAs | `Standard` tier uptime SLA; no pod readiness SLA claimed | Availability targets |
| Ingress | On AKS 1.36 and later, new clusters default to Gateway API through application routing | None | The whole ingress design |

Automatic also limits control: it does not support Windows node pools or the Dapr
and Azure Machine Learning cluster extensions. Migrating an existing non-Automatic
cluster to Automatic is not supported, so a later move means a new cluster and a
workload migration.

### Deviations from Microsoft defaults and recommendations

These are recommended deviations. The adopting organisation decides whether to
accept them.

| Default or guidance | Baseline | Reason and trade-off |
| --- | --- | --- |
| AKS Automatic for most new production workloads | AKS Standard mode | See above. More settings to own and review. |
| [Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service): node auto-provisioning to choose and scale VM sizes | Fixed system and user pools with the cluster autoscaler | The module has no auto-provisioning setting. The operator sizes the pools. |
| [Outbound type](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype) can be a load balancer, NAT gateway or user-defined route | User-defined route | Central egress control under GR-001. A missing rule can break the cluster or workloads. |
| A private cluster might keep a public FQDN | Public FQDN disabled | Management only over private paths. |

### When to use

Use it for Linux workloads that need Kubernetes, must keep API server access
private and have a platform team able to own node pools, upgrades and policy.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| The team wants Azure to manage nodes and safeguards | This pattern leaves them to the operator | AKS Automatic, separately designed |
| Windows node pools | The module builds Linux pools only | AKS Standard mode, separately designed |
| Long-term support, bring-your-own CNI or more than one user pool | The module has no input for them | A separate design |
| API server virtual network integration or your own private DNS zone is required | The module has no input for either | A separate design |
| Kubernetes interfaces are not needed | Unnecessary operating effort | [Azure Container Apps](../../reference-architectures/containers/azure-container-apps-platform.md) |

Do not make the API server public to work around a connection or DNS failure.

### Use cases

Illustrative, none tested: a platform team offers a private Kubernetes runtime to
internal services that reach their dependencies over private paths.

## Logical diagram

**Private AKS cluster, logical view.** Maturity: guidance; not deployed. Version
0.2, 2026-12-08; owner as above.
[Source](../../diagrams/private-aks-logical.mmd).

```mermaid
flowchart LR
  operators["External: operators and release agents<br/>on a connected private network"]
  dns["AKS default: private DNS zone<br/>in the node resource group"]

  subgraph vnet["Trust boundary: virtual network (external)"]
    api["AKS default: private endpoint<br/>for the API server"]
    subgraph subnet["External: node subnet"]
      system["In code: system node pool"]
      user["In code: user node pool<br/>workload pods"]
    end
  end

  subgraph managed["Trust boundary: AKS-managed"]
    control["In code: private cluster control plane"]
  end

  egress["External: firewall or network virtual appliance"]
  acr["External: private container registry"]
  entra["External: Microsoft Entra ID"]
  monitor["External: monitoring and security services"]

  operators -->|"resolve API name"| dns
  operators -->|"manage over TCP 443"| api
  operators -->|"authenticate"| entra
  api -->|"Private Link connection"| control
  system -->|"call API"| api
  user -->|"call API"| api
  user -->|"pull images over private path"| acr
  subnet -->|"outbound via user-defined route"| egress
  subnet -->|"send signals"| monitor
```

Legend: "In code" marks what the module configures. "AKS default" marks behaviour
expected when the module sets nothing; it has not been verified in Azure.
"External" marks what others supply. Boxes with a boundary label are trust
boundaries.

Text description: operators on a connected network resolve the private API name
and manage the cluster through a private endpoint. System and user node pools
share one existing subnet. Workload nodes pull images privately, and outbound
traffic goes through an external firewall. Ingress is not shown because it is not
designed. The diagram has not been visually reviewed against the diagram
standard.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Cluster | AKS Standard mode, private, `Standard` tier | Runs the Kubernetes control plane | Required | Platform |
| System node pool | Autoscaled, default 3 to 5 nodes, `CriticalAddonsOnly` taint | Runs system pods | Required | Platform |
| User node pool | Autoscaled, default 2 to 5 nodes | Runs workload pods | Required | Platform; workload teams consume |
| Node operating system | Ubuntu, the [AKS default](https://learn.microsoft.com/azure/aks/node-images#default-node-images) | Runs the nodes | Required | Platform |
| API access | [Private cluster](https://learn.microsoft.com/en-us/azure/aks/private-clusters) | Private path to the Kubernetes API | Required | Platform and network |
| Pod networking and policy | Azure CNI Overlay with Cilium | Pod connectivity; supports network policy | Required | Platform; workload teams write policies |
| Egress | User-defined route and firewall | Controls outbound traffic | Required; external | Network |
| Registry | Private container registry | Supplies images | Required; external | Registry owner |
| Ingress | Not selected; not application routing NGINX Ingress, whose [support has ended](https://learn.microsoft.com/en-us/azure/aks/app-routing) | Receives client traffic | Workload dependent | Platform and workload |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Operators and pipelines | API server | Manage and deploy | HTTPS (TCP 443); Microsoft Entra ID |
| Nodes | API server | Cluster communication | TCP 443; other ports and node identity details unverified |
| Nodes | Registry | Pull images | HTTPS over a private path; kubelet identity with AcrPull |
| Nodes and pods | Firewall | Outbound traffic | Rules TBD; workload identity for Azure services |

## Assumptions, dependencies and constraints

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Region and VM sizes | Platform operator | Check zone support, VM size availability and quota. |
| Resource group | Subscription owner | Must exist. Confirm resource provider registration. |
| Node subnet | Network owner | One existing subnet for both pools. Size not decided; plan for scaling and upgrades. |
| NSG rules | Network owner | Not designed. Test required and denied flows. |
| Egress route and firewall | Network owner | For `userDefinedRouting`, prepare the route and appliance before creating the cluster, and allow the AKS required outbound rules ([outbound types](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype)). |
| Private DNS | DNS and network owners | The module sets no private DNS zone, so AKS is expected to create one in the node resource group ([private clusters](https://learn.microsoft.com/en-us/azure/aks/private-clusters)). Make the API name resolve from every management network and test it. |
| Cluster identity | Identity owner | User-assigned, with network rights on the subnet and route table. Exact roles unverified; keep to least privilege. |
| Administrator groups and user access | Identity owner | At least one Microsoft Entra group object ID. Other role assignments are external. |
| Management and pipelines | Platform and release owners | Connected network required. Run Command is off. Azure DevOps Microsoft-hosted agents are not supported with private clusters. |
| Registry path | Registry and network owners | Private endpoint or peering, and AcrPull for the kubelet identity. See the [private ACR pattern](private-acr.md), which is not verified in Azure. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Module and single-service root exist. Maturity stays guidance: no [requirement inheritance](../README.md) is recorded. Nothing is deployed, and control coverage is as the [coverage register](../../standards/all-resources/coverage.yaml) records |
| Terraform component | [`infra/terraform/modules/containers/kubernetes-service/`](../../../infra/terraform/modules/containers/kubernetes-service/README.md) |
| Version or revision | Wraps the Azure Verified Module `avm-res-containerservice-managedcluster` 0.9.0 with AzAPI; the module itself is not versioned. The Microsoft module is before version 1.0 and manages node pools through a preview API version |
| Preconfigured baseline | In code: `Base` SKU, private cluster, public FQDN disabled, Run Command off, Microsoft Entra with Azure RBAC, local accounts off, OIDC issuer and workload identity, image cleaner, Azure Policy add-on, Key Vault secrets provider with rotation, Azure CNI Overlay with Cilium, Ubuntu nodes without public IPs, `stable` and `NodeImage` upgrade channels |

### Deployment entrypoint

| Field | Value |
| --- | --- |
| Root configuration or deployment mechanism | [Single-service root](../../../infra/terraform/examples/kubernetes-service/README.md). It exposes the module's production inputs; unset ones keep the module defaults |
| Terragrunt orchestration | None exists |
| Prerequisites | Terraform 1.9 or later (below 2.0) and AzAPI 2.12; operator inputs are the root's variables. Permissions not defined |
| State and migration | No backend is configured. Terraform state can hold cluster credentials; protect it. Migration not designed |
| Deployment steps | Gap; the root README covers local validation and tests only |
| Verification evidence | Mock-provider tests exist; the module README records an offline plan on 2026-12-08. Nothing deployed to Azure |

Types and validation are in
[variables.tf](../../../infra/terraform/modules/containers/kubernetes-service/variables.tf).

| Input | Type and default | Constraint | Operator reason |
| --- | --- | --- | --- |
| `name`, `location`, `parent_id` | Strings; required | `parent_id` is an existing resource group ID | Identify and place the cluster |
| `tags` | Map; required | GR-003 keys | Cost allocation |
| `node_subnet_id` | String; required | Existing subnet | Node placement |
| `identity_id` | String; required | User-assigned identity | Network permissions |
| `admin_group_object_ids` | List; required | At least one group | Cluster administration |
| `outbound_type` | String; required | `userDefinedRouting` for this baseline; `userAssignedNATGateway` and `loadBalancer` are also accepted. `managedNATGateway` is rejected (see below) | Egress path |
| `system_node_pool`, `user_node_pool` | Objects; VM size required; counts default to 3 to 5 and 2 to 5 | At least three system nodes and two user nodes | Capacity from load testing |
| `availability_zones` | List; default 1, 2 and 3 | Empty only in a region without zones | Zone placement |
| `sku_tier` | String; default `Standard` | `Standard` or `Premium` | Service level and cost |
| `defender_workspace_id` | String; default null (off) | Has a charge | Threat protection |
| `diagnostic_settings`, `lock` | Default empty and null (off) | `CanNotDelete` locks only. A diagnostic entry collects selected log categories, without `kube-audit` (see below) | Logs and delete protection |

Microsoft says to use
[`managedNATGateway` for AKS-managed virtual networks and
`userAssignedNATGateway` for your own virtual network](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype).
This module always uses an existing subnet, so input validation rejects
`managedNATGateway`. Choose the outbound type before creating the cluster.
**Changing it later disrupts network connectivity, changes the egress IP address
and causes downtime for existing connections** (same source).

**Changing `user_node_pool.vm_size` replaces the user pool and deletes the old
pool first**, so workloads have nowhere to run until the new pool is ready. Read
[changes that cause an outage](../../../infra/terraform/modules/containers/kubernetes-service/README.md#changes-that-cause-an-outage)
before changing a running cluster.

A `diagnostic_settings` entry collects selected log categories by default, not
`allLogs`. The selection is the module's choice and includes `kube-audit-admin`,
which leaves out `get` and `list` events. It does not include `kube-audit`. If
you need those events, add `kube-audit` to `log_categories`; a list you supply
replaces the default, so keep the other categories you need. To collect
everything, set `log_categories = []` and `log_groups = ["allLogs"]`. Resource
logs have a charge, and Microsoft warns that
[AKS logs, particularly `kube-audit`, can cost a lot](https://learn.microsoft.com/azure/aks/monitor-aks).
**An existing entry that relied on the earlier `allLogs` default stops collecting
`kube-audit` at the next apply.**

The module outputs cluster ID, name, private FQDN, OIDC issuer URL and kubelet
identity. It creates no registry, firewall, workspace, role assignment, backup or
policy assignment.

## Implementation variants

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| AKS Standard mode, private, user-defined route | Baseline | Pools default to zones 1, 2 and 3; behaviour untested | In code; not deployed |
| User-assigned NAT gateway or load balancer egress | No central egress inspection is required | As for the baseline | Accepted by the module; deviates from the baseline and needs review under GR-001. Not a safe in-place change on a running cluster |
| AKS Automatic, private | Managed operations are preferred | Unverified; test in the chosen region | Not designed here; not in code |
| Network isolated cluster | No outbound internet allowed | Unverified | Not designed |
| Multi-region | Regional failure must be tolerated | Not designed; Microsoft advises multiple regions for critical workloads | Workload design needed |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | Workload teams set replicas, probes, resource requests and limits, and pod disruption budgets. Backup and recovery are not designed. The cluster uptime SLA is not a workload target. |
| Security | The module assigns no policy, sets no deployment safeguards or pod security standard and writes no network policies. Defender for Containers is off by default. Secrets handling and ingress web application firewall are not designed. Use separate clusters for unrelated workloads where strong isolation is needed. |
| Cost Optimization | Node, tier, firewall, registry and monitoring costs and budget are not estimated. |
| Operational Excellence | The cluster uses the `stable` channel; Microsoft [recommends stable or regular for production](https://learn.microsoft.com/azure/architecture/operator-guides/aks/aks-upgrade-practices#enroll-clusters-in-automatic-upgrade-release-channels). Automatic upgrades can change the minor version, so test workload compatibility ahead of them. The module sets no planned maintenance window and has no input for one. Configure windows outside the module and check for drift. |
| Performance Efficiency | The cluster autoscaler scales nodes only. Workload teams configure HPA, KEDA or VPA and load test scaling. |
| Identity | Azure RBAC, workload identity and disabled local accounts are fixed. Federated credentials and role assignments are external. |
| Network | Pod and service address ranges are not set; check that the defaults do not clash with connected networks. Private ingress is a gap. Do not design new ingress on the application routing add-on's NGINX Ingress: Microsoft's [support for its critical security patches ran through November 2026](https://learn.microsoft.com/en-us/azure/aks/app-routing). Choose a supported ingress route from current Microsoft guidance; none has been assessed for this pattern. |
| Data | Persistent storage, encryption key choice and data recovery are not designed. |
| Operations | No logs are collected by the module unless `diagnostic_settings` is set. Alerts and runbooks are not designed. |

## Requirement inheritance

This pattern does not yet record how it meets each line of a resource
standard, so no requirement is claimed as inherited, met or verified. The
solution architect must record this before the pattern can progress. The
`AKS-REQ` identifiers in the reference architecture are not lines of a
standard.

## Guardrail lifecycle mapping

The [guardrail coverage register](../../standards/all-resources/coverage.yaml), entry
`containers/kubernetes-service`, records which Checkov, OPA and Azure Policy
controls exist and their gaps.

| Guardrail | Intent for this pattern | Owner |
| --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Private API, controlled ingress and egress | Policy and network |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Encryption, TLS and identity | Security and policy |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Mandatory tags | Governance and policy |

The module's input validation and mock tests are not guardrail controls, and
turning on the Azure Policy add-on assigns nothing. Existing ACR and virtual
network controls do not cover AKS. Live assignment, runtime compliance, drift
and exception handling are not designed.

## Tests and validation

| Requirement or control | Test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Private API | Resolves and connects from approved networks only; no public FQDN | Not run | Network |
| Egress | Required destinations succeed; others are denied and logged | Not run | Network |
| Access | Authorised roles succeed; others and local credentials are denied | Not run | Identity |
| Image pull | Pull succeeds over the private path | Not run | Registry |
| Guardrails | Compliant and non-compliant cases for each engine | See the [coverage register](../../standards/all-resources/coverage.yaml) | Policy engineering |
| Upgrade and recovery | Workload stays within agreed targets | Not run; targets not agreed | Operations |

## Operations

Operators must supply the dependencies above, grant access, configure
monitoring, alerting, maintenance windows, backup and policy assignments, prepare
workloads for automatic version upgrades, and test connectivity after each
network or DNS change.
No runbook exists. No exception is recorded.

## Known limitations

- The module has mock-provider tests and an offline plan only. Nothing has been
  deployed.
- Control coverage is limited to what the
  [coverage register](../../standards/all-resources/coverage.yaml) records.
- It deviates from Microsoft's recommendation of AKS Automatic.
- Private ingress, enterprise private DNS, backup, threat protection and zone
  behaviour are unresolved.
- Service levels, capacity, recovery targets and cost are not agreed.

## Related artefacts and sources

- [AKS platform reference architecture](../../reference-architectures/containers/azure-kubernetes-service-platform.md)
- [Resource standard and Microsoft advice](../../standards/aks.md#also-advised-by-microsoft)
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and
  [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md), both Recommended

Microsoft Learn sources, recorded as checked on the front matter date. They were
not opened again for later edits, no independent evidence check is claimed, and
no behaviour is verified in Azure:

- [What is AKS Automatic?](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)
- [Private AKS Automatic cluster in a custom virtual network](https://learn.microsoft.com/en-us/azure/aks/automatic/quick-automatic-private-custom-network)
- [Private AKS clusters](https://learn.microsoft.com/en-us/azure/aks/private-clusters)
- [AKS outbound types](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype)
- [Application routing add-on](https://learn.microsoft.com/en-us/azure/aks/app-routing)
- [Default node images](https://learn.microsoft.com/azure/aks/node-images#default-node-images)
- [AKS upgrade practices](https://learn.microsoft.com/azure/architecture/operator-guides/aks/aks-upgrade-practices)
- [AKS Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service)
