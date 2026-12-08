---
type: recommendations
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Kubernetes Service: Microsoft recommendations and our answer

Generated from the YAML file beside this page. Do not edit by hand.

Source: [Microsoft guidance for Azure Kubernetes Service](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service).
Summaries are in our words; read the source before relying on a row.

79 recommendations: 0 in code, 42 for you to do, 37 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

## Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-001 | Use availability zones, add regions for critical workloads and plan IP space for scaling and failover. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Multi-region is not designed and zone behaviour is unverified. |
| AKS-MS-002 | Monitor the health of the cluster and workloads, and build workloads to scale out and report readiness. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). No alerts, health model or log collection is set up. |
| AKS-MS-003 | Run application pods in user node pools, apart from system pods, with enough nodes in each. | Not covered | The pattern says Azure manages system node pools; it gives no pod placement or node count guidance. |
| AKS-MS-004 | Set pod disruption budgets so planned disruption leaves enough replicas running. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams write the budgets. |
| AKS-MS-005 | Include the AKS uptime SLA in your availability and recovery targets. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). We set no targets; they are yours. |
| AKS-MS-006 | Protect the cluster, its applications and data with Azure Backup. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Operators are told to configure backup; Azure Backup is not named and recovery is not designed. |
| AKS-MS-007 | Keep node selectors and affinity for workloads that need particular node capabilities. | Not covered | Node selection is not discussed. |
| AKS-MS-008 | Choose a network plugin to suit your needs and size, with Azure CNI Overlay as the default and no kubenet for new clusters. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Overlay with Cilium is recommended; confirm it works with your custom network. |
| AKS-MS-009 | Use the AKS uptime SLA for production clusters. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Comes with AKS Automatic; nothing is deployed. |
| AKS-MS-010 | Spread nodes across availability zones. | Not covered | Zone behaviour is recorded as unverified. |
| AKS-MS-011 | Set pod resource requests and limits, and enforce limits with Azure Policy. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams set requests; limits and their policy enforcement are not described. |
| AKS-MS-012 | Keep the system node pool free of application workloads and give it a large enough VM size. | Not covered | The pattern says Azure manages system node pools; no isolation or sizing guidance. |
| AKS-MS-013 | Avoid many node pools; dedicate one only for a real hardware or security need. | Not covered | Node pool layout is not discussed. |
| AKS-MS-014 | Use a NAT gateway where workloads make many concurrent outbound connections. | Not covered | The baseline uses a user-defined route; NAT gateway is not assessed for connection volume. |
| AKS-MS-015 | Use Azure Backup so you can restore the cluster to another region in a disaster. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Operators are told to configure backup; restore to another region is not described. |
| AKS-MS-016 | Schedule cluster and node image upgrades with planned maintenance. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). You choose the windows. |

## Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-017 | Use Microsoft Entra ID with role-based access control and least privilege for cluster access. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Role assignments and access reviews are yours. |
| AKS-MS-018 | Send threat detections and cluster logs to security monitoring, such as Defender for Containers and Microsoft Sentinel. | Not covered | Threat protection is not designed. |
| AKS-MS-019 | Segment the network and control traffic, using a private cluster or an API server allow list. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Private API and controlled egress are recommended; network policies are not designed. |
| AKS-MS-020 | Put a web application firewall in front of incoming traffic. | Not covered | Ingress and its firewall are not designed. |
| AKS-MS-021 | Automate mutual TLS between ingress and service mesh services. | Not covered | Service mesh is not discussed. |
| AKS-MS-022 | Harden the software supply chain with container-aware scanning in your pipelines. | You do it | [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Image provenance and digests are covered; scanning and pipeline hardening are not. |
| AKS-MS-023 | Add further protection for sensitive or regulated workloads. | Not covered | No PCI DSS or IL5 guidance. |
| AKS-MS-024 | Assess each cluster extension as part of the security boundary, and enable and update only what you need. | Not covered | Extension governance is not discussed. |
| AKS-MS-025 | Use a managed identity for the cluster. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). A user-assigned identity is recommended; you create it and assign roles. |
| AKS-MS-026 | Give workloads access to Azure resources with Microsoft Entra Workload ID. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Federation and role assignments are yours. |
| AKS-MS-027 | Pull images from Azure Container Registry with Microsoft Entra authentication. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Pull identity is recorded as still to be verified. |
| AKS-MS-028 | Use a private cluster where you need stronger separation of API server traffic. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Guidance only; no cluster is deployed. |
| AKS-MS-029 | On public clusters, limit API server access to authorised IP address ranges. | Not covered | The baseline is private only; public clusters are not designed. |
| AKS-MS-030 | Control API server access with Microsoft Entra role-based access control and disable local accounts. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Verify that local accounts are disabled. |
| AKS-MS-031 | Restrict traffic between pods with Azure CNI Powered by Cilium. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). No network policies are written. |
| AKS-MS-032 | Enforce cluster and pod rules with Azure Policy and deployment safeguards. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Relies on AKS Automatic safeguards; there are no AKS policy definitions or assignments here. |
| AKS-MS-033 | Limit what containers can do and avoid root and privilege escalation. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Only the baseline Pod Security Standards of AKS Automatic are mentioned. |
| AKS-MS-034 | Send cluster egress through a firewall or HTTP proxy. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). You build and maintain the firewall and its rules. |
| AKS-MS-035 | Configure HTTP proxy support where your environment requires a proxy. | Not covered | HTTP proxy is not discussed. |
| AKS-MS-036 | Add a custom certificate authority only where internal PKI trust is needed. | Not covered | Custom certificate authorities are not discussed. |
| AKS-MS-037 | Keep secrets in Key Vault, reached with workload identity and the Secrets Store CSI Driver. | Not covered | Secrets handling is not designed. |
| AKS-MS-038 | Protect clusters and containers with Microsoft Defender for Containers. | Not covered | Recorded as not designed. |

## Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-039 | Include AKS pricing tiers in your cost model. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). The tier is named; no estimate or budget is made. |
| AKS-MS-040 | Get the best rates through suitable VM sizes, reservations, savings plans, Spot or Hybrid Benefit. | Not covered | Purchasing options are not discussed. |
| AKS-MS-041 | Reduce component costs through region choice, small images and an economical monitoring setup. | Not covered | None of these is discussed. |
| AKS-MS-042 | Choose scaling settings that meet requirements at lowest cost and scale in when quiet. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Test scaling and cost yourself; no scale-in settings are given. |
| AKS-MS-043 | Collect and review cost data with finance, operations and engineering. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Tags and cost monitoring are asked for; no report or review rhythm exists. |
| AKS-MS-044 | Make workloads more sustainable by cutting cost, carbon and energy use. | Not covered | Sustainability is not discussed. |
| AKS-MS-045 | Match the AKS tier and managed disk sizes to the workload. | Not covered | No tier or disk sizing guidance beyond the AKS Automatic default. |
| AKS-MS-046 | Use node auto-provisioning to pick and scale suitable VM sizes. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Comes with AKS Automatic; not tested. |
| AKS-MS-047 | Consider Arm64 node pools for better price for performance. | Not covered | Arm64 is not discussed. |
| AKS-MS-048 | Scale nodes in with the cluster autoscaler or node auto-provisioning. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Relies on node auto-provisioning in AKS Automatic. |
| AKS-MS-049 | Scale pod counts with the Horizontal Pod Autoscaler. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams configure it. |
| AKS-MS-050 | Right-size pod requests and limits with the Vertical Pod Autoscaler. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams configure it. |
| AKS-MS-051 | Turn on the AKS cost analysis add-on. | Not covered | The add-on is not discussed. |

## Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-052 | Deploy clusters with infrastructure as code kept in source control. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). There is no AKS Terraform; only proposed parameters. |
| AKS-MS-053 | Automate cluster and workload deployment with tested pipelines, using GitOps for cluster bootstrap. | Not covered | No pipeline or GitOps guidance. |
| AKS-MS-054 | Use Azure Kubernetes Fleet Manager where you run several clusters. | Not covered | Fleet Manager is not discussed. |
| AKS-MS-055 | Monitor cluster and workload logs and metrics, including control plane diagnostics and alerts. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Control plane diagnostics and alert rules are not described. |
| AKS-MS-056 | Test in production, including chaos experiments against Kubernetes. | Not covered | Recovery exercises are asked for; chaos testing is not described. |
| AKS-MS-057 | Govern workloads with Azure Policy. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). No policy assignments exist; scopes and exceptions are yours. |
| AKS-MS-058 | Use blue-green or canary releases, with stamp-level blue-green for mission-critical workloads. | Not covered | Release patterns are not discussed. |
| AKS-MS-059 | Apply cluster and pod standards with Azure Policy and deployment safeguards. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Relies on AKS Automatic safeguards; no custom standards are defined. |
| AKS-MS-060 | Use Azure CNI static block allocation where you need predictable pod addresses. | Not covered | The baseline uses Azure CNI Overlay; static block allocation is not assessed. |
| AKS-MS-061 | Scale nodes with node auto-provisioning, or the cluster autoscaler for fixed node pools. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Comes with AKS Automatic; not tested. |
| AKS-MS-062 | Use the KAITO AI toolchain operator to serve AI models. | Not covered | AI model serving is not discussed. |
| AKS-MS-063 | Use AKS Automatic for managed cluster operations. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Recommended starting point; check compatibility before selecting it. |
| AKS-MS-064 | Reach a private API server through an Azure Bastion tunnel. | Not covered | A connected network is required; Bastion is not discussed. |
| AKS-MS-065 | Turn on automatic cluster upgrades. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). AKS Automatic upgrades clusters; test workload compatibility. |
| AKS-MS-066 | Manage updates across clusters with Fleet Manager and approval gates. | Not covered | Fleet Manager is not discussed. |
| AKS-MS-067 | Place workloads across clusters with Fleet Manager resource placement. | Not covered | Fleet Manager is not discussed. |
| AKS-MS-068 | Manage ingress and layer 7 traffic with the Kubernetes Gateway API. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). The AKS Automatic default is noted; private ingress is a gap. |

## Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| AKS-MS-069 | Plan capacity, covering VM sizes, autoscaling, IP addresses and failover, and revisit the plan. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md), [azure-kubernetes-service-platform.md](../../architecture/reference-architectures/containers/azure-kubernetes-service-platform.md). Demand and subnet sizes are not decided. |
| AKS-MS-070 | Define how the cluster and workloads will scale. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams configure scaling; no strategy is set. |
| AKS-MS-071 | Load test the pod and cluster autoscalers against your targets. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). No tests or targets are supplied. |
| AKS-MS-072 | Put workloads and flows in separate node pools so they scale independently. | Not covered | Node pool separation is not discussed. |
| AKS-MS-073 | Speed up and protect DNS resolution with LocalDNS. | Not covered | LocalDNS is not discussed. |
| AKS-MS-074 | Scale nodes with the cluster autoscaler and pods with the horizontal and vertical autoscalers. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Node scaling relies on AKS Automatic; pod autoscalers are yours. |
| AKS-MS-075 | Evaluate eBPF host routing for latency-sensitive or high-throughput pod traffic. | Not covered | eBPF host routing is not discussed. |
| AKS-MS-076 | Separate workloads into node pools and scale the user pools. | Not covered | Node pool layout is not discussed. |
| AKS-MS-077 | Use advanced scheduler features where workloads need particular placement. | Not covered | Scheduling choices are to be compared, but no features are recommended. |
| AKS-MS-078 | Use KEDA to scale on events and workload signals. | You do it | [private-aks.md](../../architecture/patterns/containers/private-aks.md). Workload teams configure it. |
| AKS-MS-079 | Use Container Insights high scale mode for clusters with hundreds of nodes. | Not covered | High scale mode is not discussed. |
