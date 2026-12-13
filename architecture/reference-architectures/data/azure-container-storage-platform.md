---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Container Storage platform reference architecture

## Terraform coverage

The [module](../../../infra/terraform/modules/data/container-storage/README.md) and [example](../../../infra/terraform/examples/container-storage/README.md) include an optional `nvme_pool` input. Install the extension on an existing AKS cluster and optionally add a dedicated NVMe node pool. Terraform renders a storage class and a disposable workload. The cluster owner applies them separately and checks recovery from an external checkpoint.

The profile covers one configuration. The service owner still needs to verify the deployed controls and recovery steps.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.3 |
| Domain | Data (storage). Depends on containers, compute, networking, security and management |
| Owner | Container or storage platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-12. Checked backing storage, identity, recovery and deployment coverage. No live service test. |

Azure Container Storage creates volumes for applications on Azure Kubernetes
Service (AKS). This design covers version 2.x on AKS. Use it if you run a
platform that offers persistent storage to stateful AKS workloads.

1. Read the [risks](#data-loss-and-deployment-risks) and check
   [applicability](#applicability).
2. Make the [decisions](#variants-and-key-decisions). Elastic SAN also needs a
   [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) exception
   before you build.
3. Follow the [build sequence](#build-sequence) on a test cluster. It has not
   been run.

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [C-INTRO] are listed under
[sources](#related-artefacts-and-sources).

Terms used here:

| Term | Meaning |
| --- | --- |
| Claim | A persistent volume claim (PVC), a workload's request for storage |
| Persistent volume (PV) | The Kubernetes object for the volume that satisfies a claim |
| StorageClass | The Kubernetes object that says what kind of volume a claim gets |
| Container Storage Interface (CSI) driver | The component that creates and attaches volumes |
| Kubelet identity | The Azure managed identity of the cluster's nodes. The driver uses it to manage Azure resources |
| Node resource group | The resource group AKS creates and manages for the cluster's nodes |
| Local NVMe | Disks physically on the node's virtual machine (VM) |
| Elastic SAN | An Azure storage area network (SAN). Volumes sit in volume groups and nodes reach them over the iSCSI network protocol |
| Dynamic, pre-provisioned, static | The driver creates the SAN resources. You create the SAN first and the driver creates volumes. You create the volume too |
| LRS, ZRS | Locally redundant storage (one location). Zone-redundant storage (three availability zones) |

## Data loss and deployment risks

Read these before designing or changing anything.

- **Local NVMe data is lost when the VM is stopped or deallocated** [C-NVME], or
  redeployed [C-AKSS]. A claim can be annotated to accept ephemeral storage. Its
  data is still lost if the node is deleted or the pod moves to another node
  [C-NVME]. **Inference:** node image or Kubernetes upgrades, scale-in and
  cluster stop remove or deallocate nodes, so they lose this data too.
- **AKS Backup skips these volumes.** Azure Container Storage persistent volumes
  are not supported, and unsupported volumes are skipped automatically
  [C-AKSB].
- **Moving from 1.x to 2.x is destructive.** Version 1.x must be removed
  [C-INST], and deleting its extension deletes existing storage pools [V1-REM].
  Pools backed by Azure Disks have no 2.x equivalent [C-INTRO]. Migrate data
  first.
- **Default StorageClasses use `reclaimPolicy: Delete`** [C-ESAN], [C-NVME].
  **Inference:** deleting a claim deletes the Elastic SAN volume, and its
  [snapshots go with it](azure-elastic-san-platform.md#data-loss-and-deployment-risks).
  Exact driver behaviour is unverified. Do not let workloads use the default
  classes (CS-D7).
- **Deleting the cluster deletes its persistent volumes**, and AKS normally
  deletes the node resource group [C-REM]. Microsoft's pre-provisioned steps
  create the SAN in that group [C-ESAN]. **Inference:** that SAN is deleted with
  the cluster. Microsoft does not say where dynamic provisioning creates the
  SAN. Treat it as inside that group, where `Retain` does not protect it from
  cluster deletion.
- **Back up or export data before uninstalling.** Then delete all claims and
  persistent volumes [C-REM]. With the default `Delete` policy, deleting them
  can destroy the data.
- **Elastic SAN iSCSI has no authentication.** CHAP and initiator registration
  are not supported [E-PLAN]. **Inference:** access to the data is controlled by
  the network only. Anything that can reach the volume group's endpoint might
  connect to its volumes.
- **Elastic SAN data in transit is not encrypted** [E-INTRO]. This does not meet
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md).
- **Pods can reach the node's identity by default.** All pods can reach the
  Azure Instance Metadata Service (IMDS) [A-IMDS]. The AKS restriction that
  blocks this is in preview and does not support Azure Container Storage
  [A-IMDS]. See [identity and access](#identity-and-access).
- **The Elastic SAN endpoint type cannot be changed** after the volume group is
  created [C-ESAN]. The default is service endpoints.
- **A single local NVMe disk used for an ephemeral OS disk leaves no capacity**
  for Container Storage [C-NVME]. The OS disk type cannot change after the node
  is created [C-BPN]. Unless managed disks are requested for the OS, AKS uses an
  ephemeral OS disk where the node pool configuration allows [C-AKSS].
  **Recommended:** request a managed OS disk explicitly when local NVMe holds
  data.
- **A restrictive egress firewall can break installation or runtime** unless the
  documented endpoints are allowed [C-FAQ].
- **Do not copy the published private endpoint role command.** It names
  `Network Contributorr` and has a malformed scope [C-ESAN]. Use the corrected
  form in the [build sequence](#build-sequence).
- **Do not copy the published static volume manifest unchanged** [C-ESAN].
  **Inference** from reading the YAML, not run: the unquoted
  `volumeHandle: #{rg}#{san}#{vg}#{vol}` parses as a comment. See
  [backup and recovery](#backup-and-recovery) for the quoted form.

## Problem

Stateful workloads on AKS need volumes that are created on request, perform as
expected and survive the failures the application cannot. Without a shared
design, teams treat node-local storage as durable. They assume cluster backup
covers every volume. They lose data when a claim, node or cluster is removed.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| AKS persistent volumes as a storage guide exception candidate | [Storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md), S-REQ-001 | Recommended for review only, not a default |
| Documented, controlled network paths | [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Repository guardrail |
| Encryption and authenticated access | [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Repository guardrail, with gaps |
| Cost attribution | [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrail |

## Benefits

Expected, not measured:

- Workload teams request volumes with Kubernetes claims.
- The platform offers a small set of reviewed StorageClasses.
- Durability limits are explicit before a workload stores data.

## Scope

### Applicability

Azure Container Storage is persistent volume orchestration for Kubernetes
[C-INTRO]. For persistent volume backing storage, version 2.x supports local
NVMe and Azure Elastic SAN, selected through a StorageClass. It does not support
Azure Disks [C-INTRO]. Version 2.x also manages distributed accelerator for
cloud storage (DACS), in preview [C-INTRO]. Storage pools belong to version 1
[V1].

It does not fit where:

- A read-write-many volume is needed. Use the Azure Files or Blob CSI driver
  [C-FAQ].
- Nodes run Windows, or persistent volume node pools are not x86-64 [C-FAQ].
- Local NVMe is the only option and the application neither tolerates data loss
  nor replicates its own data [C-INTRO].
- Encryption in transit is mandatory with no exception possible, and you need
  Elastic SAN volumes.

**GR-002 decides whether you may use Elastic SAN.** GR-002 requires data in
transit to use TLS or another approved encrypted transport. Elastic SAN volumes
do not meet this [E-INTRO]. GR-002 then requires a record of the affected data
and path, compensating controls, an accountable approver and a review or expiry
date. Do not store data on Elastic SAN until that approver has recorded the
exception. Your organisation names the approver.

**Azure Disks:** Microsoft says to choose version 1 for Azure Disks [C-INTRO].
**Recommended:** do not start a new design on version 1. This document does not
cover it. Assess the Azure Disk CSI driver instead, with
[managed disks](azure-managed-disks-platform.md).

Region, targets, retention, exception authority and owners are adopter inputs.

### Inclusions

The cluster extension, StorageClasses, the two persistent volume variants,
their network, identity, encryption, snapshot, monitoring and lifecycle
dependencies.

### Exclusions

The AKS platform (see
[AKS](../containers/azure-kubernetes-service-platform.md)), application data
replication, application consistency, release process, other CSI drivers,
self-managed Kubernetes and DACS.

**Recommended:** keep DACS out of production while it is in preview. Its cached
data is ephemeral [C-FAQ]. It formats and mounts local NVMe disks on labelled
cache nodes [C-INST]. Label only nodes whose disks no other storage component
claims [C-INST]. Formatting a disk in use would lose data.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Backup method for Container Storage volumes | CS-D3, CS-OPEN-001 | Recovery and storage roles, TBD |
| Remaining Terraform profiles, upgrade policy and controls (candidate installer module exists) | CS-OPEN-002 | Engineering and security roles, TBD |
| StorageClass standard and namespace access | CS-D2, D7, CS-OPEN-003 | Cluster role, TBD |
| Threat model | CS-T1–T3, CS-OPEN-004 | Security role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | AKS workload teams use StorageClasses, claims and, for Elastic SAN, volume snapshots. No read-write-many. | Platform and consumers. Unagreed |
| Variants and prerequisites | Consumer supplies durability need, size, I/O, zone, classification and recovery needs. Offered classes TBD. | Consumer owners. Unverified |
| Service expectations | Microsoft gives no service level agreement (SLA) for the orchestrator. The backing storage has its own [C-FAQ]. Platform targets TBD. | Platform owner. Unverified |
| Ownership and boundaries | Storage platform sets classes and backing storage. Cluster owner runs Kubernetes and the extension. Consumer owns data and consistency. Recovery owner provides backup. | Split unverified |

## Requirements and traceability

The requirement IDs come from the
[shared baseline](selection-platform-common.md). The table adds Container
Storage criteria. No separate requirement register exists for it.

| Requirement ID | Container Storage need | Target or acceptance criteria | Decisions | Validation and evidence |
| --- | --- | --- | --- | --- |
| S-REQ-001 | Supported variants, nodes and region | Support matrix agreed | CS-D1 | Install and claim test missing |
| S-REQ-002 | Claim, cluster, cloud and data access separated | Allowed and denied access tested | CS-D2, D7 | Tests missing |
| S-REQ-003 | Durability, backup and recovery per class | Recovery objectives TBD. Restore tested | CS-D3, D5, D8 | Restore evidence missing |
| S-REQ-004 | Capacity, performance and cost | Workload profile and allocation TBD | CS-D4, D9 | Benchmark missing |
| S-REQ-005 | Install, upgrade and removal | Upgrade and removal runbooks agreed | CS-D6 | Candidate [operations runbook](../../runbooks/container-storage-operations.md) exists (untested). Upgrade and removal procedures unverified |
| S-REQ-006 | Implementation and control traceability | Tested revision recorded | CS-D6 | Deployment controls unverified |

| Source ID | Source | Verification status |
| --- | --- | --- |
| CS-SRC-001 | Azure Container Storage overview, [C-INTRO] | Checked 2026-12-08 |

The [scratch-storage pattern](../../patterns/data/containerstorage-standard.md) records a narrow installer and optional NVMe profile.
This document retains the wider CS decisions and threats. No adopted architecture decision record (ADR) or complete platform model is claimed. Apply the [Container Storage standard](../../standards/container-storage.md). The
[AKS standard](../../standards/aks.md) and the
[guardrails for every resource](../../standards/README.md#for-every-resource)
still apply.

## Diagrams

The first view shows the provisioning choices. Each claim selects one
backing type. The second follows the data path for an existing Elastic SAN.
These are proposed designs, version 0.3, 12 December 2026. See the
[decisions](#variants-and-key-decisions) and [ADR catalogue](../../standards/decisions/README.md).

### Context and logical view

**Container Storage platform, context and logical view.**
[Source](../../diagrams/container-storage-platform-logical.mmd).

```mermaid
flowchart TB
  subgraph cluster["Azure Kubernetes Service"]
    team["Workload deployment"]
    api["Kubernetes API"]
    driver["Container Storage CSI driver"]
    disk["Node-local NVMe"]
    team -->|"Request a volume"| api
    api -->|"Provision the claim"| driver
    driver -->|"Local class"| disk
  end
  driver -->|"SAN class · kubelet identity"| san["Elastic SAN volume"]
```

A workload requests a claim. The driver provisions either a
volume on the node's local NVMe or an Elastic SAN volume. Provisioning in Azure
uses the kubelet identity, which crosses from the cluster boundary into the
Azure management boundary.

### Deployment view

**Container Storage platform, deployment view.**
[Source](../../diagrams/container-storage-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph region["One Azure region"]
    aks["AKS with Container Storage"]
    subgraph network["Virtual network"]
      nodes["Linux worker nodes"]
      pe["Volume group private endpoint"]
    end
    subgraph storage["Separate storage resource group"]
      san["Elastic SAN volume group"]
    end
  end
  aks -->|"Run CSI driver"| nodes
  nodes -->|"iSCSI"| pe
  pe -->|"Private Link"| san
  nodes -->|"Approved outbound access"| egress["Extension dependencies"]
```

The separate resource group is a proposed boundary for storage that must
outlive AKS. Test this layout before adoption (CS-D5). Private Link provides
network connectivity. It does not add iSCSI authentication or encryption.
Verify the outbound dependencies as well as the volume mount.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| CS-D1 | S-REQ-001 | Use Elastic SAN for data that must survive node loss, subject to the [GR-002 exception](#applicability). Use local NVMe only for rebuildable or application-replicated data. Elastic SAN adds network, identity and cost design. | Recommended, [C-INTRO] | TBD |
| CS-D2 | S-REQ-002 | Publish reviewed StorageClasses with private endpoints, disable public network access on the SAN, and scope cloud role assignments to a resource group. More setup than the defaults. | Recommended, [C-ESAN], [E-NET] | TBD |
| CS-D3 | S-REQ-003 | Require a stated recovery method per workload that does not depend on AKS Backup. Pod rescheduling is not a restore. | Recommended, [C-AKSB], [C-SNAP] | TBD |
| CS-D4 | S-REQ-004 | Benchmark workload I/O, monitor capacity and unbound claims, and allocate backing costs. Shared storage can hide who spends. | Recommended | TBD |
| CS-D5 | S-REQ-003 | For durable data, use `Retain` for volumes and snapshots, and keep a pre-provisioned SAN outside the node resource group. Retained resources need manual clean-up and cost money. | Recommended. **Inference** from [C-ESAN], [C-REM], [C-SNAP] | TBD |
| CS-D6 | S-REQ-005, 006 | Treat the extension as a managed component with a test cluster and maintenance plan. Decide whether automatic upgrade is on or off (see [versions](#installation-and-versions)). Version control is limited. | Recommended, [C-INST], [C-FAQ]. Upgrade setting is an adopter input | TBD |
| CS-D7 | S-REQ-002, 003 | Do not let workloads use the default classes `azuresan-csi` and `local-csi`. Install the installer only, publish reviewed classes under other names, and deny claims that name the defaults. Adds an admission control to run. | Recommended, [C-INST]. Enforcement method unverified | TBD |
| CS-D8 | S-REQ-003 | Use ZRS for production data where the region offers it. Use LRS only where losing a zone is accepted. Redundancy is fixed when the SAN is created. ZRS costs more and adds write latency. | Recommended, [E-REL]. Zone-failure target is an adopter input | TBD |
| CS-D9 | S-REQ-004 | Decide which clusters and tenants share each SAN. Sharing saves SANs but shares performance, cost and the effect of mistakes. | Adopter input, [E-LIM], [E-PLAN], [E-MET] | TBD |

CS-D5 is not a documented walkthrough within one subscription. Microsoft's
pre-provisioned steps create the SAN in the node resource group. The portal role
steps assign the operator role on that group. The `resourceGroup` StorageClass
parameter appears only in the cross-subscription example [C-ESAN].

**Recommended** starting point: a pre-provisioned SAN and volume group in a
separate resource group, with `resourceGroup` set on the StorageClass. Follow
the [build sequence](#build-sequence). This combination is untested. If its
claim test fails, do not move durable data into the node resource group. A
static persistent volume with an explicit volume handle is the other documented
shape [C-ESAN].

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason |
| --- | --- | --- | --- |
| Local NVMe, generic ephemeral volume | CS-D1 | Caches and scratch data | Fast. Data not kept after pod deletion [C-INTRO] |
| Local NVMe, persistent claim | CS-D1 | Applications that replicate data | Still lost on node delete or pod move [C-NVME] |
| Elastic SAN, dynamic provisioning | CS-D1, D5 | Platform lets the driver create storage | Needs subscription-level assigner rights. Check where resources are created and their lifecycle |
| Elastic SAN, pre-provisioned or static volume | CS-D1, D5 | Platform controls SAN lifecycle and network | More manual setup [C-ESAN] |
| Azure Files or Blob CSI | CS-D1 | Read-write-many | Outside this design |
| Other AKS persistent volume approaches | CS-D1 | Azure Disks or other needs | Not assessed here. See [applicability](#applicability) |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Variants and limits

| Capability [C-INTRO] | Local NVMe | Elastic SAN |
| --- | --- | --- |
| Ephemeral volumes | Yes | No |
| Snapshots and replication | No | Yes |
| Volume expansion | Yes | Yes |
| Encryption listed | Not applicable | Encrypted at rest |

- A persistent claim on local NVMe needs the annotation
  `localdisk.csi.acstor.io/accept-ephemeral-storage: "true"` [C-NVME]. It was
  renamed in 2.x from `acstor.azure.com/accept-ephemeral-storage` [C-NVME].
- Local NVMe volumes are striped across all local disks, and this cannot be
  disabled. An ephemeral volume is bounded by one node's disk capacity
  [C-NVME].
- Clusters with fewer than three nodes are allowed [C-NVME].
- **Microsoft recommends** VM sizes with two or more NVMe disks and a managed OS
  disk [C-NVME].
- Only Ubuntu and Azure Linux nodes are supported. Persistent volume drivers
  support AMD64 (x86-64) node pools [C-FAQ].
- **Inference:** Elastic SAN volumes inherit
  [Elastic SAN limits](azure-elastic-san-platform.md#capacity-tiers-and-limits),
  including the lack of encryption in transit.
- The default SAN created for Elastic SAN is 1 TiB. `initialStorageTiB`
  overrides it [C-ESAN].

Three Elastic SAN limits shape the layout (CS-D9). They describe the generally
available Elastic SAN, not the Next Generation preview.

- A subscription can have 5 SANs per region. A support ticket can raise this
  [E-LIM]. This limits one SAN per cluster and SANs the driver creates.
- Volumes share the SAN's performance. When demand exceeds it, performance is
  split evenly [E-PLAN].
- Performance metrics exist only for the whole SAN, not for volume groups or
  volumes [E-MET].

### Region availability

The service is offered in a subset of regions [C-INTRO]: South Africa North,
Australia East, East Asia, Japan East, Korea Central, Southeast Asia, Central
India, France Central, Germany West Central, North Europe, West Europe, UK
South, Sweden Central, Switzerland North, UAE North, East US, East US 2, West
US, West US 2, West US 3, Central US, North Central US, South Central US, West
Central US, Canada Central, Canada East and Brazil South. The region must also
offer Elastic SAN for that variant. Recheck before use.

### Installation and versions

- Prerequisites include Azure CLI 2.83.0 or later and registering
  `Microsoft.ElasticSan`. Terraform also needs
  `Microsoft.KubernetesConfiguration` [C-INST].
- Install can add only the installer, deferring drivers, or enable
  `ephemeralDisk` or `elasticSan`. Enabling a type creates the default
  StorageClass `local-csi` or `azuresan-csi` if none exists [C-INST], [C-FAQ].
- With the installer only, the driver installs when you create a StorageClass
  [C-INST]. Whether a later update adds default classes is unverified.
- With Terraform, use `azurerm_kubernetes_cluster_extension` with
  `extension_type = "microsoft.azurecontainerstoragev2"`. The name must be
  `acstor` for Azure CLI compatibility [C-INST].
- Version control sources disagree. The CLI path allows pinning a major version
  only, not minor or patch versions. The Terraform path says the extension
  updates itself and manual version selection is not supported [C-INST]. The FAQ
  also discusses turning automatic upgrade off [C-FAQ].
- Automatic upgrade is marked recommended and may cause temporary I/O latency
  [C-FAQ].
- If automatic upgrade is on, a test cluster might not get a new version before
  production does. Testing first is unverified until you prove a way to control
  rollout.
- Do not copy the FAQ's manual update command. It uses `--version 1.1.0`
  [C-FAQ].
- No minimum AKS version was found on the install page. Compatibility is
  unverified.

### Build sequence

This sequence is assembled from separate Microsoft pages and has **not been
run**. Use a test cluster and test data. Steps 3 to 6 are for Elastic SAN. For
local NVMe, do steps 1, 2, 7 and 8.

1. Check [applicability](#applicability), region and node sizes. For Elastic
   SAN, get the GR-002 exception recorded before storing data. Register the
   providers in [installation](#installation-and-versions). It worked when each
   shows `Registered`.
2. Install the installer only [C-INST]:

   ```azurecli
   az aks update -n <cluster-name> -g <resource-group> --enable-azure-container-storage
   ```

   It worked when `kubectl get deploy -n kube-system | grep acstor` shows
   `acstor-cluster-manager` ready.
3. Create a resource group for storage, outside the node resource group. Create
   the SAN with public network access disabled [E-NET], [E-CREATE]. Always set
   the base size. The `elastic-san` CLI extension 1.3.0 and later defaults it to
   20 TiB [E-CREATE]. The commands need that extension. Install or update it
   with `az extension add --upgrade --name elastic-san` [C-ESAN].

   ```azurecli
   az elastic-san create --resource-group <storage-resource-group> --name <san-name> \
     --location <node-region> --sku "{name:Premium_ZRS,tier:Premium}" \
     --base-size-tib <base-tib> --extended-capacity-size-tib <additional-tib> \
     --public-network-access Disabled
   az elastic-san volume-group create --resource-group <storage-resource-group> \
     --elastic-san-name <san-name> --name <volume-group-name>
   ```

   Use `Premium_LRS` in `--sku` only if CS-D8 says so. For LRS in a region with
   availability zones, also add `--availability-zones <zone>` to
   `az elastic-san create`. Match the zone of the nodes [E-CREATE]. It worked
   when `az elastic-san show` reports public network access as `Disabled`.
4. Create the private endpoint for the volume group [E-PE]. Set up its name
   resolution from the Elastic SAN `volumegroup` row of the DNS zone table
   [E-DNS]. Apply the [network](#network) restrictions. It worked when the
   endpoint connection is approved.

   **Warning:** Microsoft says "The network endpoint type is determined at
   volume group creation time and can't be changed later. If a volume group is
   created using the default service endpoint configuration, it can't be used
   with a StorageClass that requests private endpoint." [C-ESAN]. Step 3 creates
   the group with no network setting, and this step adds the endpoint later. It
   is unverified whether the driver accepts a group created this way with a
   `privateEndpoint` class. If the step 8 claim fails for this reason, do not
   try to switch the group's endpoint type, and do not repeat step 3. Try a new
   group made another way:

   1. Delete the test claim and pod.
   2. In the Azure portal, create a volume group with a new name. While creating
      it, select **Networking** and create its private endpoint [E-PE].
   3. Apply the DNS and network settings from this step to the new endpoint.
   4. Delete your StorageClass, then apply it with the new group name.
   5. Repeat step 8.

   This portal method is untested with Container Storage. If the claim still
   fails, stop. Do not store durable data on this path. Record the gap in
   CS-OPEN-003.
5. Give the kubelet identity the operator role on the storage resource group
   only. Check the [role assignment permission](https://learn.microsoft.com/en-us/azure/role-based-access-control/role-assignments-steps)
   at that scope first. The person granting access needs
   `Microsoft.Authorization/roleAssignments/write`. Check any restrictions
   on which roles they can assign. Do not grant this permission to the
   kubelet to run the driver.

   ```azurecli
   export AKS_MI_OBJECT_ID=$(az aks show --name <cluster-name> --resource-group <resource-group> --query "identityProfile.kubeletidentity.objectId" -o tsv)
   az role assignment create --assignee $AKS_MI_OBJECT_ID --role "Azure Container Storage Operator" --scope "/subscriptions/<azure-subscription-id>/resourceGroups/<storage-resource-group>"
   ```

6. For private endpoints, Microsoft also requires Network Contributor on the
   node resource group [C-ESAN]. Whether an endpoint you created yourself still
   needs it is unverified. This is the corrected form of the published command:

   ```azurecli
   az role assignment create --assignee $AKS_MI_OBJECT_ID --role "Network Contributor" --scope "/subscriptions/<azure-subscription-id>/resourceGroups/<node-resource-group>"
   ```

   For steps 5 and 6, it worked when `az role assignment list` shows the role at
   that scope.
7. Apply a reviewed StorageClass from the examples below. Then add the control
   that denies claims naming `azuresan-csi` or `local-csi` (CS-D7). It worked
   when `kubectl get sc` shows your class and neither `azuresan-csi` nor
   `local-csi`, and a claim naming either is refused.
8. Create a test claim and pod. Both example classes wait for a pod before the
   claim binds. On local NVMe, a persistent claim needs the annotation
   `localdisk.csi.acstor.io/accept-ephemeral-storage: "true"`. Without it, use
   a generic ephemeral volume [C-NVME]. It worked when `kubectl get pvc` shows
   `Bound`, the pod is `Running` and the driver pods are `Running`. List the
   driver pods as follows:

   - Elastic SAN: `kubectl get pod -n kube-system | grep acstor`
   - Local NVMe: `kubectl get pod -n kube-system | grep -E "acstor|csi-local"`

   The two pages name the pods differently [C-INST], [C-FAQ]. The install
   page's sample shows `acstor` driver pods for Elastic SAN only. The FAQ names
   the local NVMe workloads `csi-local-node` and `csi-local-manager`. The real
   local pod names are unverified, so check that local driver pods are listed,
   not only installer pods.

Elastic SAN class, pre-provisioned SAN in a separate group. Each parameter is
documented, but not this combination [C-ESAN], [C-ZONE]:

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: <durable-class-name>          # not azuresan-csi
provisioner: san.csi.azure.com
reclaimPolicy: Retain                 # CS-D5
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
parameters:
  resourceGroup: <storage-resource-group>   # documented only across subscriptions
  san: <san-name>
  volumegroup: <volume-group-name>
  networkEndpointType: "privateEndpoint"    # permanent for the volume group
```

Whether a pre-provisioned ZRS SAN also needs `skuName` is unverified. For an
LRS SAN, also add `allowedTopologies` for the SAN's zone (see
[zones](#zones-and-regions)). For customer-managed keys, see
[encryption](#encryption). For snapshots that survive deletion of their
Kubernetes object, set `deletionPolicy: Retain` on the VolumeSnapshotClass
(CS-D5). The snapshot still does not survive deletion of its volume [E-SNAP].

Local NVMe class [C-NVME]:

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: <local-class-name>            # not local-csi
provisioner: localdisk.csi.acstor.io
reclaimPolicy: Delete                 # data does not outlive the node anyway
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
```

### Network

- Elastic SAN access defaults to service endpoints. Private endpoints need
  `networkEndpointType: "privateEndpoint"` [C-ESAN]. The choice is permanent for
  the volume group.
- Elastic SAN guidance prefers private endpoints
  ([Elastic SAN network](azure-elastic-san-platform.md#network)).
- **Microsoft recommends** disabling public network access on the SAN if you use
  only private endpoints [E-NET]. What the driver sets on SANs it creates is
  unverified. Check each one.
- A private endpoint grants implicit access to all traffic from its subnet
  [E-NET]. Subnet network policies are disabled by default. Enable them to apply
  network security groups [E-PE].
- **Recommended:** allow TCP 3260 [E-BP] to the endpoint only from the node
  subnets. Do not share the endpoint subnet or node subnets with untrusted
  hosts.
- Peered and on-premises networks (VPN or ExpressRoute) can have access,
  depending on configuration [E-NET]. Block those that do not need it.
- **Inference:** a subnet rule that admits nodes might also admit pods on those
  nodes. A Kubernetes network policy that denies pod traffic to the endpoint is
  untested.
- With several node pool subnets and service endpoints, include every subnet ID
  in the volume group's network rules [C-ESAN].
- The subnet example uses `Microsoft.Storage` [C-ESAN], while Elastic SAN
  guidance says new deployments use `Microsoft.Storage.Global`. Follow the
  Elastic SAN guidance and test.
- The egress list includes `mcr.microsoft.com`, `management.azure.com`,
  `login.microsoftonline.com`, `packages.microsoft.com`,
  `linuxgeneva-microsoft.azurecr.io` and others [C-FAQ]. Take the full list from
  the page. It contains East US 2 hosts. Whether it applies to other regions is
  unverified.

### Identity and access

- Dynamic Elastic SAN provisioning needs the Azure Container Storage Operator
  role on the AKS kubelet identity. [C-ESAN] names Azure Container Storage
  Owner and Azure Container Storage Contributor for the operator who grants
  access. Check the actual assignment permission in build step 5. A generic
  Contributor role alone does not grant permission to assign Azure roles.
- The CLI example scopes the role to the subscription, but it can be narrowed to
  a resource group [C-ESAN].
- Private endpoints need Network Contributor for the kubelet identity on the AKS
  managed resource group [C-ESAN].
- A SAN in another subscription is supported. The kubelet identity needs
  Contributor or Azure Container Storage Operator on the target resource group
  [C-ESAN]. **Recommended:** use the narrower operator role.
- By default, all pods can reach IMDS, which can issue managed identity tokens
  [A-IMDS]. **Inference:** a compromised pod, not only a compromised node, might
  use the kubelet identity's storage and network rights. Grant them as narrowly
  as possible.
- AKS IMDS restriction (preview) does not support the Azure Container Storage
  extension, so do not plan on it [A-IMDS].
- **Recommended:** assess another control that blocks pod access to IMDS, and
  restrict privileged and host network pods. No supported control for this
  design is verified. Test that the driver still works.
- Kubernetes role-based access for StorageClasses and claims was not checked.
  **Recommended:** only platform operators change classes. Namespaces create
  claims within quotas.

### Encryption

- Elastic SAN volumes are encrypted at rest with a platform key by default
  [C-ENC].
- Elastic SAN does not encrypt data in transit [E-INTRO]. See
  [applicability](#applicability).
- Customer-managed keys need Container Storage 2.1.0 or later, a key vault with
  soft delete and purge protection, and a user-assigned identity with get,
  `wrapKey` and `unwrapKey`. Set `encryption.keyvaulturi`, `encryption.keyname`
  and `encryption.identity` on the StorageClass [C-ENC].
- The steps create that identity in the AKS managed resource group [C-ENC].
  **Inference:** cluster deletion removes it, so a retained SAN could lose key
  access. **Recommended:** for data that must outlive the cluster, keep the key
  identity outside that group and test it.
- **Microsoft recommends** Azure role-based access control over key vault access
  policies [C-ENC]. Do not copy `--retention-days 7` without deciding retention.
- For local NVMe, the encryption entry is not applicable [C-INTRO].
  **Inference:** do not claim this service encrypts local NVMe data. Encryption
  at host for AKS nodes is unverified.

### Zones and regions

- Redundancy applies to the whole SAN and is fixed at creation [E-PLAN],
  [E-REL]. Decide it first (CS-D8). LRS does not protect against a zone failure
  [E-REL].
- With LRS in a zonal region and no zone set, volumes default to zone 1. Cross
  zone attachment is not blocked. Set `allowedTopologies` to keep pods and
  storage together [C-ZONE].
- For ZRS, set `skuName: Premium_ZRS`. If `zones` is
  set, list all three [C-ZONE].
- When ZRS is newly enabled in a region, you might need to register the
  subscription feature flag
  `Microsoft.ElasticSan/EnableElasticSANTargetDeployment` so SAN targets can be
  deployed [C-ZONE].
- In regions without zones, omit the `zones` parameter to avoid validation
  failures [C-ZONE].
- No Container Storage cross-region recovery guidance was found, and Elastic SAN
  is [single-region](azure-elastic-san-platform.md#data-loss-and-deployment-risks).

### Backup and recovery

This example uses Azure Container Storage 2.x with Elastic SAN. It shows the order of a recovery test.

![Azure Container Storage with Elastic SAN can restore a snapshot into a new claim. A test pod validates it before workloads switch.](../../diagrams/container-restore.drawio.svg)

Verify the new volume from an isolated pod before switching the workload. This test does not cover loss of the source SAN.

[Edit this design example in draw.io](../../diagrams/container-restore.drawio). Updated 12 December 2026.

- Volume snapshots work with Elastic SAN only, not local ephemeral disks. A
  restore creates a new claim [C-SNAP].
- A snapshot taken during a write can be crash-consistent only [E-SNAP].
  For a workload that spans volumes, coordinate writes across all volumes.
  Follow the application's backup procedure. Freezing a file system alone
  does not establish application consistency.
- The example snapshot class uses `deletionPolicy: Delete` [C-SNAP], and Elastic
  SAN snapshots do not survive their volume. A snapshot is not a backup.
- AKS Backup does not cover these volumes. Microsoft says you can back them up
  separately using dedicated Azure Backup solutions, but links only Blob backup
  and names none for these volumes [C-AKSB].
- Whether Azure Backup for Elastic SAN supports volumes that Container Storage
  creates is unverified (CS-OPEN-001). Do not assume it.
- To keep data after a volume is deleted, Microsoft says to export its snapshot
  to a managed disk snapshot [E-SNAP]. This is a candidate method, untested with
  Container Storage volumes. The export stays in the same region and incurs
  managed disk snapshot charges. The export of the first snapshot taken after a
  volume resize might fail [E-SNAP]. Check the destination snapshot's
  `CompletionPercentage` reaches 100. Restore into an isolated volume and
  verify the data before deleting the source. A snapshot ID alone does not
  demonstrate a usable backup.
- Restoring from that export means creating an Elastic SAN volume from it
  [E-SNAP] and surfacing it as a static volume. This path is untested, and
  [general availability is unverified](azure-elastic-san-platform.md#snapshots-backup-and-recovery).
- **Inference:** local NVMe recovery must come from application replication or
  an external backup.

**Recommended:** until a supported backup is proven, require application-level
backup for any data that matters.

**Recover after losing the cluster.** First verify the original SAN,
volume and encryption key still exist. The reclaim policy applies to claim
deletion. It cannot preserve a deleted SAN or recover local NVMe data.
If the volume is gone, use the tested backup path. Otherwise rehearse the
following steps with a retained volume before relying on them.

1. Before any loss, and after each change, save these outside the cluster: each
   volume handle, volume attributes, claim namespace and name, size and class.
   `kubectl get pv -o yaml` shows them.
2. On the new cluster, repeat the [build sequence](#build-sequence). Assign
   roles to the new kubelet identity and recreate any key identity access.
3. Create a static persistent volume with `persistentVolumeReclaimPolicy: Retain`
   and the saved handle, then a claim that names it [C-ESAN]. Quote the handle.
   `volumeHandle: "#{rg}#{san}#{vg}#{vol}"` is the published line with quotes
   added by this document. It has not been run. The same page
   also says to use the volume's Azure resource ID, so confirm the format
   against a handle you saved.
4. Confirm the claim is `Bound` to the intended volume. Use the application's
   consistency checks and compare the last recovered transaction with a
   known marker. Record elapsed time, lost writes and the recovery targets.
   Stop if either target is missed.

Whether a dynamically created volume can be reattached this way is unverified.

### Scaling and performance

- Volumes expand without downtime and cannot shrink [C-RES]. Check
  `allowVolumeExpansion` on the StorageClass first, because sources differ.
- Expanding the SAN through Container Storage is not currently supported. Resize
  it in Azure [C-ESAN].
- Local NVMe capacity grows by adding nodes [C-NVME].
- Benchmark with the intended node size, StorageClass and number of workloads.
  For a shared SAN, load the workloads together (CS-D9).

### Monitoring

- Use Azure Monitor managed Prometheus with the `acstor-metrics-exporter`
  target. It includes disk I/O, `disk_errors_total` and
  `disk_readonly_status_gauge`. There is no default Managed Grafana dashboard
  [C-MON].
- Check local NVMe free capacity with
  `kubectl get csistoragecapacities.storage.k8s.io -n kube-system` [C-NVME].
- **Inference:** alert on pending claims from Kubernetes state metrics, and on
  SAN capacity from
  [Elastic SAN metrics](azure-elastic-san-platform.md#monitoring).

### Cost drivers

- Node VMs, including sizes chosen for local NVMe.
- Elastic SAN base and additional capacity, which snapshots also consume.
  **Inference:** plan to pay for provisioned capacity from creation, including
  the 1 TiB default, whether or not it is used.
- Retained volumes and snapshots.
- Application backups and exported managed disk snapshots.
- Private endpoints.
- Prometheus metric ingestion.
- The test cluster.
- Whether Container Storage itself carries a charge is unverified. The FAQ's
  statement of no software fee applies to DACS only [C-FAQ].

Charging bases and prices for these items are unverified, except the managed
disk snapshot charge for exports [E-SNAP].

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| Supported clusters | [C-INTRO] includes self-managed Kubernetes. [C-FAQ] says AKS only | Scope to AKS |
| Version pinning | CLI and Terraform paths differ [C-INST] | Assume automatic updates |
| Service endpoint name | [C-ESAN] differs from Elastic SAN guidance | Use the global endpoint and test |
| Published samples | Broken role command and static volume manifest [C-ESAN]. Stale version [C-FAQ] | Do not copy |
| Static volume handle | [C-ESAN] says to use the Azure resource ID but shows a `#`-separated form | Confirm before use |
| Volume expansion | [C-INST] sample output shows `azuresan-csi` with `ALLOWVOLUMEEXPANSION false`. [C-ESAN] shows `true` | Check before relying on resize |
| Not checked | AKS and Kubernetes versions, AKS upgrade behaviour with persistent volumes, Network Contributor scope with your own virtual network, Azure Policy built-ins, pricing, module coverage | Verify before use |

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Cluster extension and CSI driver | Provisioning, S-REQ-001, 005 | AKS, egress, version updates | Cluster owner. Profile unverified |
| StorageClass | Offered variant and policy, S-REQ-001–003 | Kubernetes API | Storage owner. Unverified |
| Local NVMe | Node-local volumes, S-REQ-004 | Node VM size | Cluster owner. Unverified |
| Elastic SAN | Durable volumes, S-REQ-003, 004 | [Elastic SAN platform](azure-elastic-san-platform.md) | Storage owner. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Provider registration, region, resource groups, state | Enterprise supplies scope. Platform installs | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates virtual networks and peerings. It does not install Container Storage. |
| Identity | Kubelet identity roles, user-assigned key identity | Identity team assigns. Platform reviews | Untested |
| Networking | Private endpoint, DNS, node subnets, egress | Network owner supplies | Untested |
| Governance | StorageClass policy, tags, exceptions | Governance and security decide | No assignment |
| Monitoring | Prometheus, alerts, incident routing | Operations supplies. Consumers monitor applications | No alerts mapped |

## Security and threat model

Assets are volume data, snapshots, keys, StorageClasses and the kubelet
identity. Trust boundaries are namespace to cluster administration, cluster to
Azure management, and node to backing storage. Kubernetes permissions, Azure
management rights and data access are separate decisions. No formal threat model
or risk acceptance exists.

| Threat or risk ID | Requirement and guardrail | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| CS-T1: cross-namespace access, or abuse of the privileged provisioner, node identity or iSCSI data path | S-REQ-002, GR-001, GR-002 | Restricted class and cluster rights, narrow roles, private endpoints, TCP 3260 limits, an assessed IMDS block. Cluster, network and security | Denied claim, IMDS and connection tests missing | A compromised pod or node might use kubelet rights. Any allowed network source can connect over unauthenticated, unencrypted iSCSI. TBD |
| CS-T2: orphaned or lost persistent data | S-REQ-003 | Reviewed classes, `Retain`, separate resource group, external backup, saved volume handles. Storage and workload owners | Delete, cluster rebuild and restore tests missing | Backup method unproven. TBD |
| CS-T3: upgrade or egress change disrupts storage | S-REQ-005 | Test cluster, upgrade decision, egress review, health alerts. Cluster owner | Upgrade rehearsal missing | Automatic updates limit control, and test-first ordering is unverified. TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Private AKS](../../patterns/containers/private-aks.md) | Cluster hosting the extension | S-REQ-001 | Persistent storage is not designed in that pattern |
| `data-containerstorage-standard`, guidance in the [pattern catalogue](../../pattern-catalogue.md). [Candidate pattern](../../patterns/data/containerstorage-standard.md), untested | Scoped installer and optional NVMe scratch profile | S-REQ-001–006 | Candidate module, example and mock tests exist. Durable SAN profile, policy controls and Azure proof remain open |

## Well-Architected Framework and evidence

The Microsoft
[service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
lists no Container Storage guide (checked 2026-12-08). It lists an AKS guide,
which was not reviewed. This table is this repository's synthesis, not a
certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | S-REQ-003, CS-D1, D3, D5, D8 | Match variant to durability. External recovery | No orchestrator SLA. Backup unproven |
| Security | S-REQ-002, CS-D2, D7 | Private access, narrow roles, no default classes | No transport encryption or iSCSI authentication on Elastic SAN. No threat model |
| Cost Optimization | S-REQ-004, CS-D4, D9 | Allocate node and SAN cost | Pricing unchecked |
| Operational Excellence | S-REQ-005, CS-D6 | Decided upgrade setting, ordered removal | Operating checks unverified |
| Performance Efficiency | S-REQ-004, CS-D1, D4, D9 | Local NVMe for suitable workloads. Benchmark | No measurements |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Confirm region, nodes and class. Test claim and restore | State durability and recovery needs. Accept ephemeral limits | [Candidate runbook](../../runbooks/container-storage-operations.md), untested |
| Operations | Watch driver health, capacity and claims. Save volume handles | Back up and verify application data | Thresholds TBD |
| Change and transition | Test node pool changes and extension updates. Plan 1.x data migration | Drain safely. Confirm replication before node changes | Rollback of an update is unverified |
| Exceptions and deprecation | Review encryption and network exceptions | Risk owner accepts | None approved |
| Offboarding a consumer | Delete only that team's claims, snapshots and retained volumes. Do not uninstall | Data owner confirms export and retention first | [Candidate runbook](../../runbooks/container-storage-operations.md), untested |
| Decommissioning the platform | Only after every team has offboarded: back up or export, delete all claims and persistent volumes, then uninstall [C-REM]. Remove retained resources with authority | Every data owner confirms export and retention | [Candidate runbook](../../runbooks/container-storage-operations.md), untested |

No retirement notice for version 1.x was seen on its overview page [V1].

## Deployment and guardrails

The [AKS standard](../../standards/aks.md) covers the cluster. AKS-STD-005
requires automatic upgrades, so test node replacement with disposable data
and measure recovery before accepting local NVMe. The
[AKS example](../../../infra/terraform/examples/kubernetes-service/main.tf)
does not install this extension. The [coverage register](../../resource-coverage.yaml)
records no Container Storage test kit or Azure proof. A dedicated installer module, example and scratch-storage pattern exist. Their scope is described below. Azure Verified Module coverage
remains unverified.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| S-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None | Endpoint type in StorageClass and volume group, public network access on the SAN. Network and policy owners |
| S-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None | Transport gap, local NVMe encryption. Security and policy owners |
| S-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None | Tags on driver-created resources unverified. Governance owner |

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
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to disk, volume and recovery copies. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Conditional on client or appliance images. Compute owners verify image provenance, support, patching and vulnerability findings. This profile does not create a guest image. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to disk, volume and recovery copies. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Current candidate delivery scope

The current [pattern](../../patterns/data/containerstorage-standard.md), [module](../../../infra/terraform/modules/data/container-storage/README.md), [example](../../../infra/terraform/examples/container-storage/README.md) and [runbook](../../runbooks/container-storage-operations.md) are scoped candidates. They cover the installer on existing AKS, optionally a private Linux NVMe pool, and a rendered disposable workload. Kubernetes submission and external-checkpoint recovery remain separate. No durable SAN profile is supplied.

The named `ACST_STD_006_render_ephemeral_claim` assertion checks planned configuration. It does not establish effective access or recovery in Azure.

Follow the pattern requirement dispositions and numbered runbook checks. Keep unperformed client, denial, telemetry, performance and recovery checks open.

| Profile | Implementation boundary |
| --- | --- |
| Base | The linked module creates only its stated service resources. |
| Optional | Follow the example for any optional profile. Reassess its dependencies and plan separately. |
| Environment | Operators verify the full consumer path and recovery outcome. No new Azure evidence is claimed. |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Review readiness | Selection rationale, requirements and open items | Architecture owner. Open |
| Architecture approval | Variant and redundancy rules, recovery method, GR-002 exception, IMDS risk treatment and threat model | Architecture, security and operations. Open |
| Deployable | Component, controls, tests and runbooks at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised claim, node loss, cluster rebuild, delete and restore tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm region, AKS version, node size and operating system.
- [ ] Confirm the extension and driver pods are healthy and a test claim shows
  `Bound`.
- [ ] Check StorageClass reclaim policy, endpoint type, zone settings and that
  SAN public network access is disabled.
- [ ] Confirm a claim naming `azuresan-csi` or `local-csi` is refused.
- [ ] Elastic SAN: write known data, back it up, delete a test node and claim,
  then restore from the application backup. Expect the data as at the backup.
- [ ] Local NVMe: delete a test node. Expect all its local data to be lost.
  Recover from a replica or external backup, with the expected data.
- [ ] Elastic SAN: delete a test cluster, rebuild it and reattach a retained
  volume. Expect the same data.
- [ ] Test denied access from pods and other networks, and the egress rules.
- [ ] Rehearse an extension update and ordered removal.
- [x] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| CS-OPEN-001 | CS-D1, D3 | Supported variants and recovery unverified, including Azure Backup for Elastic SAN support, snapshot export and cluster-loss reattach | Cluster, storage and data owners | Open |
| CS-OPEN-002 | CS-D6, S-REQ-006 | Candidate installer component exists, but durable SAN deployment, policy control coverage and upgrade responsibilities remain unverified. Version compatibility unknown | Engineering and security owners | Open |
| CS-OPEN-003 | CS-D2, D5, D7 | Build sequence, reclaim behaviour, default class denial and Kubernetes access not tested | Cluster owner | Open |
| CS-OPEN-004 | CS-T1–T3 | No threat model, GR-002 exception, IMDS control or risk acceptance | Security owner | Open |

## Related artefacts and sources

- Reference architectures:
  [AKS](../containers/azure-kubernetes-service-platform.md),
  [Elastic SAN](azure-elastic-san-platform.md),
  [managed disks](azure-managed-disks-platform.md).
- Pattern: [private AKS](../../patterns/containers/private-aks.md).
  [Pattern catalogue](../../pattern-catalogue.md) entry
  `data-containerstorage-standard` is guidance, with the [scratch-storage pattern](../../patterns/data/containerstorage-standard.md).
- Standards: [AKS](../../standards/aks.md), [Container Storage](../../standards/container-storage.md) and [Elastic SAN](../../standards/elastic-san.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001 to GR-012 above and in the [coverage register](../../standards/all-resources/coverage.yaml).
- Service guide and ADR: none for Container Storage.

Microsoft Learn sources, checked 2026-12-08:

- C-INTRO: [Azure Container Storage overview](https://learn.microsoft.com/en-us/azure/storage/container-storage/container-storage-introduction)
- C-INST: [Install on AKS](https://learn.microsoft.com/en-us/azure/storage/container-storage/install-container-storage-aks)
- C-NVME: [Use local disks](https://learn.microsoft.com/en-us/azure/storage/container-storage/use-container-storage-with-local-disk)
- C-ESAN: [Use Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/container-storage/use-container-storage-with-elastic-san)
- C-SNAP: [Volume snapshot and restore](https://learn.microsoft.com/en-us/azure/storage/container-storage/volume-snapshot-restore)
- C-ENC: [Configure encryption for Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/container-storage/configure-encryption-for-elastic-san)
- C-ZONE: [Multi-zone redundancy](https://learn.microsoft.com/en-us/azure/storage/container-storage/enable-multi-zone-redundancy)
- C-RES: [Resize volumes](https://learn.microsoft.com/en-us/azure/storage/container-storage/resize-volume)
- C-FAQ: [Frequently asked questions](https://learn.microsoft.com/en-us/azure/storage/container-storage/container-storage-faq)
- C-REM: [Remove Container Storage](https://learn.microsoft.com/en-us/azure/storage/container-storage/remove-container-storage)
- C-MON: [Enable monitoring](https://learn.microsoft.com/en-us/azure/storage/container-storage/enable-monitoring)
- V1: [Version 1 overview](https://learn.microsoft.com/en-us/azure/storage/container-storage/container-storage-introduction-version-1)
- V1-REM: [Remove version 1](https://learn.microsoft.com/en-us/azure/storage/container-storage/remove-container-storage-version-1)
- C-AKSB: [AKS Backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix)
- C-BPN: [AKS best practices for NVMe storage](https://learn.microsoft.com/en-us/azure/aks/best-practices-storage-nvme)
- C-AKSS: [AKS storage concepts](https://learn.microsoft.com/en-us/azure/aks/concepts-storage)
- E-INTRO: [Elastic SAN introduction](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction)
- E-PLAN: [Plan an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning)
- E-NET: [Networking concepts](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-networking-concepts)
- E-PE: [Configure private endpoints](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-configure-private-endpoints)
- E-DNS: [Private endpoint DNS zone values](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
- E-LIM: [Scale targets](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-scale-targets)
- E-CREATE: [Create an Elastic SAN](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-create)
- E-BP: [Best practices](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-best-practices)
- E-SNAP: [Snapshots](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-snapshots)
- E-MET: [Metrics](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-metrics)
- E-REL: [Reliability in Elastic SAN](https://learn.microsoft.com/en-us/azure/reliability/reliability-elastic-san)
- A-IMDS: [Block pod access to IMDS (preview)](https://learn.microsoft.com/en-us/azure/aks/imds-restriction)
