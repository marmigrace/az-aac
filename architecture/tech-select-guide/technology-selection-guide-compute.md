---
type: selection-guide
maturity: guidance
sources_checked: null
review_by: 2027-01-08
---

# Technology Selection Guide - Compute

## 1. Business Context

### 1.1 Drivers & Objectives

Choose a hosting model that meets the workload's operating system, runtime, scaling, and operational needs.

Use Kubernetes when its orchestration capabilities are required; compare its operational responsibilities with simpler hosting options.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| New builds and migrations | Detailed design for a chosen technology is covered by its Reference Architecture ([App Service](../reference-architectures/compute/azure-app-service-platform.md), [virtual machines](../reference-architectures/compute/azure-virtual-machine-platform.md), [scale sets](../reference-architectures/compute/azure-virtual-machine-scale-sets-platform.md), [Functions](../reference-architectures/compute/azure-functions-platform.md), [AKS](../reference-architectures/containers/azure-kubernetes-service-platform.md), [Container Instances](../reference-architectures/containers/azure-container-instances-platform.md), and exception candidates [Batch](../reference-architectures/compute/azure-batch-platform.md) and [Container Apps](../reference-architectures/containers/azure-container-apps-platform.md)) and patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

Workloads are routed by what they need. For a migration, first assess how ready the workload is for the cloud and record what it cannot change; this guide does not define readiness criteria.

Where more than one option fits, the one with less operational overhead comes first, and PaaS before IaaS. Operating-system and vendor support constraints are checked first, because they can rule PaaS out.

### 2.2 Decision Tree

Apply to each part of the workload. Stop at the first yes. The result is the
starting candidate, confirmed by the
[selection validation](#41-selection-validation) checks.

1. Is it batch or high-performance computing? Architecture review (candidate:
   Azure Batch).
2. Is full operating system control needed, or is it a vendor product that
   can't run on App Service? **Azure Virtual Machines**, with scale sets where
   it must autoscale.
3. Is full container orchestration needed, with a recorded justification the
   accountable architecture role accepts?
   - Yes, and you need to own and tune platform decisions, such as Windows node
     pools, long-term support or bring-your-own CNI: **AKS Standard**.
   - Yes, otherwise: **AKS Automatic**.
4. Is it event-driven code with short-lived processes? **Azure Functions**.
5. Is it a single container or container group, not a long-running web
   application or API, whose runtime, networking and scaling needs fit ACI?
   **Azure Container Instances**.
6. Can it run as an application or container on App Service? **Azure App
   Service**.
7. None of these: architecture review (candidates include Azure Container Apps).

### 2.3 Alternatives and Exceptions

| What the default can't provide | Use instead |
| --- | --- |
| Full control of the operating system, or an off-the-shelf vendor product that can't run on App Service | Azure Virtual Machines |
| Event-driven code with short-lived processes | Azure Functions |
| Full container orchestration, with a justification the accountable architecture role accepts | AKS Automatic |
| Full container orchestration where you must own platform decisions, such as Windows node pools, long-term support or bring-your-own CNI | AKS Standard |
| A single container or container group, not a long-running web application or API, whose runtime, networking and scaling needs fit ACI | Azure Container Instances |
| None of the above fits, such as batch or high-performance computing | An architecture review. Candidates include Azure Batch and Azure Container Apps |

The AKS Standard triggers come from the
[AKS Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service).
The [private AKS pattern](../patterns/containers/private-aks.md) builds Standard
mode as a documented deviation from Microsoft's AKS Automatic recommendation. It
covers Linux pools only, and has no input for long-term support or
bring-your-own CNI, so those need a separate design.

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure Functions | PaaS | Event-driven, serverless code, run on the App Service technology (unverified) | [Microsoft Learn](https://learn.microsoft.com/azure/azure-functions/functions-overview) |
| Azure Container Instances | PaaS | Containers with no orchestration | [Microsoft Learn](https://learn.microsoft.com/azure/container-instances/container-instances-overview) |
| Azure App Service | PaaS | Applications and containers on a managed platform | [Microsoft Learn](https://learn.microsoft.com/azure/app-service/overview) |
| Azure Virtual Machines | IaaS | Full control of the operating system | [Microsoft Learn](https://learn.microsoft.com/azure/virtual-machines/overview) |
| AKS Automatic | not assessed | Kubernetes where Azure manages setup, node provisioning, scaling and patching | [Microsoft Learn](https://learn.microsoft.com/azure/aks/intro-aks-automatic) |
| AKS Standard | not assessed | Kubernetes where you own and tune more platform decisions | [Microsoft Learn](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service) |

This guide does not compare cost or billing drivers. Assess them for each
candidate before selecting.

### 3.2 Basic Features

| Technology | Application composition | Density | Minimum nodes | State | Web hosting |
| --- | --- | --- | --- | --- | --- |
| App Service | Applications, containers | Multiple apps per instance through an App Service plan | 1 | Stateless | Built-in |
| Virtual Machines | Agnostic | Agnostic | One VM can run the workload. Higher SLA eligibility depends on a documented topology with two or more VMs, using availability zones, Flexible virtual machine scale sets or availability sets. Check the topology conditions. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/virtual-machines/availability-set-overview> | Stateless or stateful | Agnostic |
| Functions | Functions, containers | Serverless on the Flex Consumption plan. The Consumption plan is [legacy](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale) | Serverless on the Flex Consumption plan | Stateless, or stateful with durable functions | Not applicable |
| Container Instances | Containers | No dedicated instances | No dedicated nodes | Stateless | Agnostic |
| AKS (Automatic and Standard) | Containers | Many workloads per cluster | Microsoft pages differ. The [AKS guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service) gives at least three system and two user nodes; the [compute decision tree](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/compute-decision-tree) gives three per user pool. Plan for three in each | not assessed | not assessed |

### 3.3 Operations and Support

| Technology | Required skills | Operational overhead | Application update |
| --- | --- | --- | --- |
| App Service | Web development, application deployment | Low. The platform handles infrastructure | Deployment slots on Standard, Premium or Isolated plans. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots> |
| Virtual Machines | Operating system administration, networking, security patching | High. Full infrastructure management | No built-in support |
| Functions | Event-driven programming, serverless patterns | Very low | Deployment slots depend on the hosting plan. Flex Consumption has no deployment slots. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-deployment-slots> |
| Container Instances | Container basics | Very low. No orchestration | Not applicable |
| AKS (Automatic and Standard) | Kubernetes | not assessed. Standard leaves more to you than Automatic | not assessed |

### 3.4 Scale and Other Criteria

| Technology | Autoscaling | TLS | GPU | Suits |
| --- | --- | --- | --- | --- |
| App Service | Built in | Supported | No | Web-queue-worker |
| Virtual Machines | Virtual machine scale sets | Set up in the VM | Yes | N-tier, high-performance computing |
| Functions | Built in | Supported | No, except when hosted on Azure Container Apps | Microservices, event-driven |
| AKS | Pod and cluster autoscaling | Ingress controller | Yes | Microservices, event-driven |
| Container Instances | Not supported | Sidecar container | No | Microservices, task automation, batch jobs |

### 3.5 Container Options

Where the workload runs in containers, more control means more operational effort. [Microsoft's container service guide](https://learn.microsoft.com/en-us/azure/architecture/guide/choose-azure-container-service) compares Container Apps, AKS and Web App for Containers. The tables below show only Web App for Containers and AKS Automatic; AKS Standard is not assessed here. The guide doesn't cover Container Instances, whose values are in the tables above.

| Technology | Control and ease of use | Hosting model |
| --- | --- | --- |
| App Service, Web App for Containers | Simplicity before control. The platform handles orchestration, OS updates, scaling and diagnostics | One workload per App Service plan, because apps in a plan share compute, memory and storage |
| AKS Automatic | Full Kubernetes API. Azure manages setup, node provisioning, scaling and patching, which limits topology options | Many workloads, isolated by namespaces, access controls and network policies |

| Consideration | App Service, Web App for Containers | AKS Automatic |
| --- | --- | --- |
| Networking | Fewer choices, set through App Service networking | Most control over network flow, with more effort. Network design is hard to change later |
| Security | Key Vault and managed identities. Azure manages more of the infrastructure | Key Vault and managed identities. Supports runtime threat protection and network policies, which you must configure |
| Operations | Azure handles OS updates. Fewer hardware options | Flexible hardware. Scaling is simpler than AKS Standard, but still needs Kubernetes skills |
| Reliability | Simple health probes and a single SLA. Zone redundancy where the region supports it | Configurable health probes. Control plane and node pool SLAs compound. Zone redundancy where the region supports it |

## 4. Applicability

### 4.1 Selection Validation

| Check | Evidence |
| --- | --- |
| The vendor supports the chosen technology | Written vendor support statement |
| Every feature the design needs is available on the chosen service | Feature list checked against Microsoft Learn |
| For AKS, the need for Kubernetes orchestration is accepted by the accountable architecture role | Recorded justification |
| For AKS, a workload with a regulatory boundary, such as PCI DSS, has a separation design | Separation design |
| An accountable team can operate and support the service | Service ownership and support plan |

### 4.2 Use Cases

| Scenario | Outcome | Reason |
| --- | --- | --- |
| A function that runs when a file lands in storage | Azure Functions | Event-driven and short-lived |
| An off-the-shelf vendor product that installs on Windows Server | Azure Virtual Machines | It can't run on App Service |

## 5. References

| Reference | What it supports |
| --- | --- |
| [Choose an Azure compute service](https://learn.microsoft.com/azure/architecture/guide/technology-choices/compute-decision-tree) | Decision tree logic and comparison values |
| [Choose an Azure container service](https://learn.microsoft.com/azure/architecture/guide/choose-azure-container-service) | Container control and ease of use, hosting model and shared considerations |
| [AKS Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service) | When to choose AKS Standard, and minimum node counts |
