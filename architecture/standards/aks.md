---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Kubernetes Service (AKS) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Kubernetes Service (AKS), it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- |
| AKS-STD-001 | Run the cluster as a private cluster (repository default). | An approved GR-001 exception allows a public API server limited to authorised IP ranges. A recorded exception also needs a skip of the repository policy check. | [kubernetes-service](../../infra/terraform/modules/containers/kubernetes-service) | GR-001 | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AKS-STD-002 | Authorise users with Microsoft Entra ID and Azure role-based access control, and disable local accounts. | Fine-grained permissions inside the cluster: add Kubernetes role-based access control. The repository module supports Azure role-based access control only. | [kubernetes-service](../../infra/terraform/modules/containers/kubernetes-service) | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/aks/concepts-cluster-authorization) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| AKS-STD-003 | Use the Standard or Premium pricing tier for production clusters, not Free. | No exception | [kubernetes-service](../../infra/terraform/modules/containers/kubernetes-service) | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-aks) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| AKS-STD-004 | Run separate system and user node pools across availability zones, with at least three system nodes and two user nodes. | Zones only: the region has none. Pools: AKS Automatic manages the system pool. | [kubernetes-service](../../infra/terraform/modules/containers/kubernetes-service) | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| AKS-STD-005 | Turn on automatic upgrades for both the Kubernetes version and the node operating system. | No exception | [kubernetes-service](../../infra/terraform/modules/containers/kubernetes-service) | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/aks/auto-upgrade-cluster) | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:10](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/enable-automation) |
| AKS-STD-006 | Send kube-apiserver, kube-audit-admin and guard logs to Log Analytics with a diagnostic setting. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/aks/monitor-aks) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| AKS-STD-007 | Enforce at least the Baseline Pod Security Standards with Azure Policy. | A namespace has an approved exclusion, or the policy runs with the audit effect while workloads are fixed. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/aks/use-azure-policy) | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| AKS-STD-008 | Tag the cluster and node pools with non-blank cost_centre, owner, environment and data_classification values. | No exception | [kubernetes-service](../../infra/terraform/modules/containers/kubernetes-service) | GR-003 | [Microsoft](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| AKS-STD-009 | Give nodes no public IP address. | A workload needs direct inbound connections to nodes, approved as an exception. A recorded exception also needs a skip of the repository policy check. | [kubernetes-service](../../infra/terraform/modules/containers/kubernetes-service) | GR-001 | [Microsoft](https://learn.microsoft.com/en-us/azure/aks/use-node-public-ips) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| AKS-STD-010 | Use managed identity for the cluster and Microsoft Entra Workload ID for pods, not service principals or stored secrets. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| AKS-STD-011 | Turn on Microsoft Defender for Containers. | A non-production environment, where the security owner accepts the risk. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-containers-introduction) | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 9 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | No line |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service).
Also used: <https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/compute-decision-tree>.
Also used: <https://learn.microsoft.com/en-us/azure/aks/app-routing>.
Summaries are in our words; read the source before relying on a row.

79 recommendations: 20 in code, 31 for you to do, 28 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-001 | Use availability zones, add regions for critical workloads and plan IP space for scaling and failover. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. Node pools default to zones 1, 2 and 3 only. An empty list is allowed, multi-region and IP planning are yours, and zone behaviour is untested. |
| AKS-MS-002 | Monitor the health of the cluster and workloads, and build workloads to scale out and report readiness. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). diagnostic_settings is optional and empty by default. No alerts or health model is set up; workload readiness is yours. |
| AKS-MS-003 | Run application pods in user node pools, apart from system pods, with at least two nodes in each user pool and three in the system pool. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. A tainted system pool and a separate user pool, with defaults of 3 and 2 minimum nodes. The module requires at least three system nodes and two user nodes. Microsoft pages differ on user pools (the compute decision tree gives three per user pool); three is the safer reading. VM sizes, capacity and pod placement are yours. |
| AKS-MS-004 | Set pod disruption budgets so planned disruption leaves enough replicas running. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams write the budgets. |
| AKS-MS-005 | Include the AKS uptime SLA in your availability and recovery targets. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). We set no targets; they are yours. |
| AKS-MS-006 | Protect the cluster, its applications and data with Azure Backup. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Operators are told to configure backup; Azure Backup is not named and recovery is not designed. |
| AKS-MS-007 | Keep node selectors and affinity for workloads that need particular node capabilities. | Not covered | Node selection is not discussed. |
| AKS-MS-008 | Choose a network plugin to suit your needs and size, with Azure CNI Overlay as the default and no kubenet for new clusters. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. Azure CNI Overlay with Cilium is fixed. Pod and service address ranges are not set, and fit and size with your network are untested. |
| AKS-MS-009 | Use the AKS uptime SLA for production clusters. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. The tier defaults to Standard and Free is rejected. Nothing is deployed. |
| AKS-MS-010 | Spread nodes across availability zones. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. Both pools default to zones 1, 2 and 3. An empty list is allowed; check region and VM size support, and test. |
| AKS-MS-011 | Set pod resource requests and limits, and enforce limits with Azure Policy. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). The module turns on the Azure Policy add-on but assigns no policy. Workload teams set requests and limits. |
| AKS-MS-012 | Keep the system node pool free of application workloads and give it a large enough VM size. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. The system pool carries the CriticalAddonsOnly taint. You choose the VM size; the module does not check it is large enough. |
| AKS-MS-013 | Avoid many node pools; dedicate one only for a real hardware or security need. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. The module creates one system and one user pool and has no input for more. Pools added outside it are not controlled. |
| AKS-MS-014 | Use a NAT gateway where workloads make many concurrent outbound connections. | You do it | [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). outbound_type has no default. You can choose a NAT gateway; assessing connection volume and preparing the gateway are yours. |
| AKS-MS-015 | Use Azure Backup so you can restore the cluster to another region in a disaster. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Operators are told to configure backup; restore to another region is not described. |
| AKS-MS-016 | Schedule cluster and node image upgrades with planned maintenance. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). The module sets upgrade channels but no planned maintenance window, and has no input for one. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-017 | Use Microsoft Entra ID with role-based access control and least privilege for cluster access. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. Microsoft Entra with Azure RBAC is fixed and an administrator group is required. Role assignments, least privilege and access reviews are yours. |
| AKS-MS-018 | Send threat detections and cluster logs to security monitoring, such as Defender for Containers and Microsoft Sentinel. | You do it | [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). defender_workspace_id and diagnostic_settings are optional and off by default. Microsoft Sentinel is not configured. |
| AKS-MS-019 | Segment the network and control traffic, using a private cluster or an API server allow list. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. The private cluster is fixed. No network policies, security group rules or egress firewall are created. |
| AKS-MS-020 | Put a web application firewall in front of incoming traffic. | Not covered | Ingress and its firewall are not designed. |
| AKS-MS-021 | Automate mutual TLS between ingress and service mesh services. | Not covered | Service mesh is not discussed. |
| AKS-MS-022 | Harden the software supply chain with container-aware scanning in your pipelines. | You do it | [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Image provenance and digests are covered; scanning and pipeline hardening are not. |
| AKS-MS-023 | Add further protection for sensitive or regulated workloads. | Not covered | No PCI DSS or IL5 guidance. |
| AKS-MS-024 | Assess each cluster extension as part of the security boundary, and enable and update only what you need. | Not covered | Extension governance is not discussed. |
| AKS-MS-025 | Use a managed identity for the cluster. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. A user-assigned cluster identity is required. You create it and assign its roles. |
| AKS-MS-026 | Give workloads access to Azure resources with Microsoft Entra Workload ID. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). Partial. The OIDC issuer and workload identity are on. Federated credentials, service accounts and role assignments are yours. |
| AKS-MS-027 | Pull images from Azure Container Registry with Microsoft Entra authentication. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [outputs.tf](../../infra/terraform/modules/containers/kubernetes-service/outputs.tf). The module creates no registry or role assignment. It outputs the kubelet identity for you to grant AcrPull. |
| AKS-MS-028 | Use a private cluster where you need stronger separation of API server traffic. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). Partial. Private API server with no public name and Run Command off. No API server virtual network integration or custom private DNS zone; not deployed. |
| AKS-MS-029 | On public clusters, limit API server access to authorised IP address ranges. | Not covered | The baseline is private only; public clusters are not designed. |
| AKS-MS-030 | Control API server access with Microsoft Entra role-based access control and disable local accounts. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. Azure RBAC is on and local accounts are off. Role assignments and access reviews are yours. |
| AKS-MS-031 | Restrict traffic between pods with Azure CNI Powered by Cilium. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). The module turns on the Cilium policy engine but writes no network policies, so it restricts no pod traffic. |
| AKS-MS-032 | Enforce cluster and pod rules with Azure Policy and deployment safeguards. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). The module turns on the Azure Policy add-on, but assigns no policy and sets no deployment safeguards. |
| AKS-MS-033 | Limit what containers can do and avoid root and privilege escalation. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). The module sets no pod security standard. AKS Automatic would enforce a baseline; with this cluster it is yours. |
| AKS-MS-034 | Send cluster egress through a firewall or HTTP proxy. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). outbound_type has no default. You choose the path and build the firewall or proxy and its rules. |
| AKS-MS-035 | Configure HTTP proxy support where your environment requires a proxy. | Not covered | HTTP proxy is not discussed. |
| AKS-MS-036 | Add a custom certificate authority only where internal PKI trust is needed. | Not covered | Custom certificate authorities are not discussed. |
| AKS-MS-037 | Keep secrets in Key Vault, reached with workload identity and the Secrets Store CSI Driver. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). Partial. Key Vault secrets provider with rotation and workload identity are on. You supply the vault, role assignments and secret provider classes. |
| AKS-MS-038 | Protect clusters and containers with Microsoft Defender for Containers. | You do it | [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). defender_workspace_id is optional and null by default, so Defender for Containers is off. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-039 | Include AKS pricing tiers in your cost model. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). The tier is named; no estimate or budget is made. |
| AKS-MS-040 | Get the best rates through suitable VM sizes, reservations, savings plans, Spot or Hybrid Benefit. | Not covered | Purchasing options are not discussed. |
| AKS-MS-041 | Reduce component costs through region choice, small images and an economical monitoring setup. | Not covered | None of these is discussed. |
| AKS-MS-042 | Choose scaling settings that meet requirements at lowest cost and scale in when quiet. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). The node autoscaler is on with default limits. Choosing limits that meet your requirements at lowest cost is yours. |
| AKS-MS-043 | Collect and review cost data with finance, operations and engineering. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Tags and cost monitoring are asked for; no report or review rhythm exists. |
| AKS-MS-044 | Make workloads more sustainable by cutting cost, carbon and energy use. | Not covered | Sustainability is not discussed. |
| AKS-MS-045 | Match the AKS tier and managed disk sizes to the workload. | Not covered | The tier defaults to Standard. There is no tier or disk sizing guidance, and no disk size input. |
| AKS-MS-046 | Use node auto-provisioning to pick and scale suitable VM sizes. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). The module does not turn on node auto-provisioning; it uses two fixed pools with the cluster autoscaler. The pattern records this as a deviation. |
| AKS-MS-047 | Consider Arm64 node pools for better price for performance. | Not covered | Arm64 is not discussed. |
| AKS-MS-048 | Scale nodes in with the cluster autoscaler or node auto-provisioning. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. The cluster autoscaler is on for both pools, down to no fewer than three system nodes and two user nodes, the module minimums (see AKS-MS-003). Scale-in settings are not tuned or tested. |
| AKS-MS-049 | Scale pod counts with the Horizontal Pod Autoscaler. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams configure it. |
| AKS-MS-050 | Right-size pod requests and limits with the Vertical Pod Autoscaler. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams configure it. The module does not turn on the add-on. |
| AKS-MS-051 | Turn on the AKS cost analysis add-on. | Not covered | The add-on is not discussed. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-052 | Deploy clusters with infrastructure as code kept in source control. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. A Terraform module and single-service root exist. No state backend, pipeline or deployment. |
| AKS-MS-053 | Automate cluster and workload deployment with tested pipelines, using GitOps for cluster bootstrap. | Not covered | No pipeline or GitOps guidance. |
| AKS-MS-054 | Use Azure Kubernetes Fleet Manager where you run several clusters. | Not covered | Fleet Manager is not discussed. |
| AKS-MS-055 | Monitor cluster and workload logs and metrics, including control plane diagnostics and alerts. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). diagnostic_settings is optional and empty by default, so no control plane logs are collected. No alert rules. |
| AKS-MS-056 | Test in production, including chaos experiments against Kubernetes. | Not covered | Recovery exercises are asked for; chaos testing is not described. |
| AKS-MS-057 | Govern workloads with Azure Policy. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). The module turns on the Azure Policy add-on, but no policy assignments exist; scopes and exceptions are yours. |
| AKS-MS-058 | Use blue-green or canary releases, with stamp-level blue-green for mission-critical workloads. | Not covered | Release patterns are not discussed. |
| AKS-MS-059 | Apply cluster and pod standards with Azure Policy and deployment safeguards. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). The module turns on the Azure Policy add-on, but defines no standards and sets no deployment safeguards. |
| AKS-MS-060 | Use Azure CNI static block allocation where you need predictable pod addresses. | Not covered | The baseline uses Azure CNI Overlay; static block allocation is not assessed. |
| AKS-MS-061 | Scale nodes with node auto-provisioning, or the cluster autoscaler for fixed node pools. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. Cluster autoscaler on two fixed pools. Node auto-provisioning is not used; scaling is untested. |
| AKS-MS-062 | Use the KAITO AI toolchain operator to serve AI models. | Not covered | AI model serving is not discussed. |
| AKS-MS-063 | Use AKS Automatic for managed cluster operations. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md), [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). Documented deviation. The pattern and module use a Base SKU, Standard tier cluster with its own node pools. Adopting AKS Automatic needs a separate design. |
| AKS-MS-064 | Reach a private API server through an Azure Bastion tunnel. | Not covered | A connected network is required; Bastion is not discussed. |
| AKS-MS-065 | Turn on automatic cluster upgrades. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf). Partial. Stable channel for the cluster and NodeImage for nodes. Upgrades can change the minor version; maintenance windows and compatibility tests are yours. |
| AKS-MS-066 | Manage updates across clusters with Fleet Manager and approval gates. | Not covered | Fleet Manager is not discussed. |
| AKS-MS-067 | Place workloads across clusters with Fleet Manager resource placement. | Not covered | Fleet Manager is not discussed. |
| AKS-MS-068 | Manage ingress and layer 7 traffic with the Kubernetes Gateway API. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). The module configures no ingress or Gateway API. Private ingress is a gap. Do not build on application routing add-on NGINX Ingress. Microsoft's support for its critical security patches ran only through November 2026. Use a Gateway API implementation or Application Gateway for Containers. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-069 | Plan capacity, covering VM sizes, autoscaling, IP addresses and failover, and revisit the plan. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Demand and subnet sizes are not decided. |
| AKS-MS-070 | Define how the cluster and workloads will scale. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). The module sets node autoscaler limits only. Workload scaling and the overall strategy are yours. |
| AKS-MS-071 | Load test the pod and cluster autoscalers against your targets. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). No tests or targets are supplied. |
| AKS-MS-072 | Put workloads and flows in separate node pools so they scale independently. | Not covered | The module has one user pool; separate pools for workloads or flows are not provided. |
| AKS-MS-073 | Speed up and protect DNS resolution with LocalDNS. | Not covered | LocalDNS is not discussed. |
| AKS-MS-074 | Scale nodes with the cluster autoscaler and pods with the horizontal and vertical autoscalers. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. Node scaling only, through the cluster autoscaler. Pod autoscalers are yours. |
| AKS-MS-075 | Evaluate eBPF host routing for latency-sensitive or high-throughput pod traffic. | Not covered | eBPF host routing is not discussed. |
| AKS-MS-076 | Separate workloads into node pools and scale the user pools. | In code | [main.tf](../../infra/terraform/modules/containers/kubernetes-service/main.tf), [variables.tf](../../infra/terraform/modules/containers/kubernetes-service/variables.tf). Partial. System and user pools are separate and the user pool autoscales. There is only one user pool for all workloads. |
| AKS-MS-077 | Use advanced scheduler features where workloads need particular placement. | Not covered | Scheduling choices are to be compared, but no features are recommended. |
| AKS-MS-078 | Use KEDA to scale on events and workload signals. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams configure it. The module does not turn on the add-on. |
| AKS-MS-079 | Use Container Insights high scale mode for clusters with hundreds of nodes. | Not covered | High scale mode is not discussed. |
