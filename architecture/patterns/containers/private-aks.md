---
type: pattern
maturity: buildable
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private Azure Kubernetes Service cluster baseline

Buildable, version 0.3, 2026-12-09. Owner role: platform owner (recommended, not
appointed). The test kit passed one Azure test run on 2026-12-11 ([evidence](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md)). Buildable means the Terraform, an
entrypoint, partial policy controls and a runbook exist. It does not mean proven
in Azure.

## Use this pattern?

You get **one** private Azure Kubernetes Service (AKS) cluster in an existing
subnet, with its own system and user node pools. It uses AKS Standard mode: SKU
`Base`, pricing tier `Standard`. The
[Terraform module](../../../infra/terraform/modules/containers/kubernetes-service/README.md)
wraps the Azure Verified Module `avm-res-containerservice-managedcluster` 0.9.0,
which is before version 1.0 and manages node pools through a preview API version.
It fixes these settings:

- Private API server, no public fully qualified domain name (FQDN) and Run
  Command off
  ([GR-001](../../standards/all-resources/GR-001-network-isolation.md)).
- Microsoft Entra ID with Azure role-based access control (RBAC), and local
  accounts off.
- A user-assigned cluster identity, an OpenID Connect (OIDC) issuer and Microsoft
  Entra Workload ID.
- Azure CNI Overlay with Cilium, and Ubuntu nodes with no public IP address.
- `stable` cluster upgrades and `NodeImage` node operating system upgrades.
- Azure Policy add-on, Key Vault secrets provider with rotation and image
  cleaner.
- Four required tags on the cluster and node pools
  ([GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md)).

You do not get a registry, firewall, route table, private DNS zone of your own,
workspace, role assignment, policy assignment, backup, ingress, network policy,
alert, maintenance window or workload design. Logs, Defender for Containers and
the delete lock are off until you set them.

Use it for Linux workloads that need Kubernetes, need a private API server and
have a platform team to own node pools, upgrades and policy. Check the need for
Kubernetes against the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).
Platform context is in the
[AKS platform reference architecture](../../reference-architectures/containers/azure-kubernetes-service-platform.md).
`AKS-STD` numbers are requirements in the
[AKS resource standard](../../standards/aks.md). An example use, not tested, is a
private Kubernetes runtime for internal services.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| The team wants Azure to manage nodes and safeguards | This pattern leaves them to the operator | AKS Automatic, separately designed |
| You need Windows node pools | The module builds Linux pools only | AKS Standard mode, separately designed |
| You need long-term support, your own CNI or more than one user pool | The module has no input for them | A separate design |
| You need API server virtual network integration or your own private DNS zone | The module has no input for either | A separate design |
| You do not need Kubernetes interfaces | Unnecessary operating effort | [Azure Container Apps](../../reference-architectures/containers/azure-container-apps-platform.md) |

Do not make the API server public to work around a connection or DNS failure.

The main costs are nodes, the cluster tier, the firewall or egress service, the
registry, resource logs, Defender for Containers and operating effort. No
estimate or budget exists.

### AKS Automatic and why this pattern does not use it

Microsoft recommends AKS Automatic for most new production workloads, unless the
workload needs specialised customisation or more control
([AKS Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service)).
**This pattern deviates from that recommendation.** The repository's module
builds an AKS Standard mode cluster, and no Automatic module exists here. This is
not a finding that Automatic is unsuitable. Assess Automatic first if you do not
need the extra control. The adopting organisation decides whether to accept the
deviation.

The Automatic behaviour below comes from
[What is AKS Automatic?](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)
and the
[private custom network quickstart](https://learn.microsoft.com/en-us/azure/aks/automatic/quick-automatic-private-custom-network).

| Area | AKS Automatic would give | This pattern | What you own as a result |
| --- | --- | --- | --- |
| Nodes | Managed system node pools and node auto-provisioning | Two pools with the cluster autoscaler | VM sizes, node counts, capacity and zone support |
| API access | API server virtual network integration, preconfigured | Not set | Private name resolution and testing of the management path |
| Safeguards | Deployment safeguards and baseline Pod Security Standards enforced | Azure Policy add-on on, nothing assigned | Policy assignments, pod security and exceptions |
| Pod scaling | Horizontal Pod Autoscaler (HPA), KEDA and Vertical Pod Autoscaler (VPA) available by default | KEDA and VPA add-ons not turned on | Turning on and configuring pod scaling |
| Upgrades | Cluster and node images upgraded for you | `stable` and `NodeImage` channels | Maintenance windows and compatibility tests, including minor version changes |
| Service levels | Uptime and pod readiness service level agreements (SLAs) | `Standard` tier uptime SLA, no pod readiness SLA claimed | Availability targets |
| Ingress | On AKS 1.36 and later, new clusters default to Gateway API through application routing | None | The whole ingress design |

Automatic also limits control. It does not support Windows node pools or the Dapr
and Azure Machine Learning cluster extensions. Do not plan on changing mode
later. Microsoft lists
[Standard to Automatic with managed system node pools as preview](https://learn.microsoft.com/azure/aks/automatic/aks-automatic-sku-migration),
and previews are not meant for production.

Two more recommended deviations need the same decision:

- The Well-Architected guide advises node auto-provisioning. This pattern uses two
  fixed pools with the cluster autoscaler, so you size the pools.
- AKS offers
  [several outbound types](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype).
  This pattern recommends a user-defined route to a firewall for central control
  under GR-001. A missing rule can break the cluster or workloads.

### What you supply

These are the variables of the
[single-service root](../../../infra/terraform/examples/kubernetes-service/README.md),
plus two things it needs. The module's
[variables.tf](../../../infra/terraform/modules/containers/kubernetes-service/variables.tf)
holds the validation rules. The role names are generic, and no one is appointed.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location` | Target subscription, existing resource group and region | Platform operator |
| `name` | 2 to 63 letters, numbers, underscores or hyphens | Platform operator |
| `tags` | Non-blank `cost_centre`, `owner`, `environment` and `data_classification` | Governance owner |
| `node_subnet_id` | One existing subnet for both pools | Network owner |
| `outbound_type` | `userDefinedRouting` for this baseline. `userAssignedNATGateway` and `loadBalancer` are also accepted | Network owner |
| `identity_id` | A user-assigned managed identity with rights on the subnet and route table | Identity owner |
| `admin_group_object_ids` | At least one Microsoft Entra group object ID | Identity owner |
| `system_node_pool`, `user_node_pool` | VM size. Counts default to 3 to 5 and 2 to 5, with minimums of three and two | Platform operator |
| `availability_zones` | Default 1, 2 and 3. Empty only in a region without zones | Platform operator |
| `sku_tier` | `Standard` (default) or `Premium` | Platform operator |
| `diagnostic_settings` | Default empty, which collects no logs (step 4) | Monitoring owner |
| `defender_workspace_id` | Default null, which leaves the Defender sensor off (step 4). Has a charge | Security owner |
| `lock` | Default null, which creates no lock. Set `{}` (step 4) | Platform operator |
| `enable_telemetry` | Default false. Azure Verified Module usage telemetry | Platform operator |
| Deployer identity | Rights to create the resources. They are not defined here | Identity owner |
| State backend | An approved remote backend, with separate state for each cluster. State can hold cluster credentials | Platform operator |

Also supply recovery time and point objectives, a maintenance window, alert
thresholds, approvers and an escalation path.

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| `name`, `location`, `resource_group_name` | We infer a change replaces the cluster (untested). Workloads and cluster state go with it | Reject plans that replace or destroy the cluster. Build a second cluster and move workloads |
| Deleting the cluster | This repository has no restore or backup design. Assume workloads, cluster objects and disks that Kubernetes created are lost (unverified) | Set the lock. Agree a backup decision before you store data |
| `node_subnet_id` | Treat a change as a cluster rebuild | Size the subnet for scaling and upgrades before the first apply |
| `outbound_type` | [Changing it disrupts connectivity, changes the egress IP address and causes downtime](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype) | Build and approve the outbound path first |
| `user_node_pool.vm_size` | **The old pool is deleted first.** Workloads have nowhere to run, and data on node disks is lost | Follow [change the user pool VM size](../../runbooks/aks.md#change-the-user-pool-vm-size) |
| `system_node_pool.vm_size` | Azure might refuse the in-place update | Plan a [system pool migration](https://learn.microsoft.com/azure/aks/use-system-pools) |
| AKS mode | A later move to Automatic is not a production path today (preview, see above) | Decide the mode before you create the cluster |
| `diagnostic_settings` categories | Logs not collected are not available later. An existing entry that relied on the earlier `allLogs` default stops collecting `kube-audit` at the next apply | Read the plan |

Read
[changes that cause an outage](../../../infra/terraform/modules/containers/kubernetes-service/README.md#changes-that-cause-an-outage)
before you change a running cluster.

Microsoft says to use
[`managedNATGateway` for AKS-managed virtual networks and `userAssignedNATGateway` for your own](https://learn.microsoft.com/en-us/azure/aks/egress-outboundtype).
This module always uses your subnet, so it rejects `managedNATGateway`.

## Logical diagram

**Private AKS cluster, logical view.** The [cluster test](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md) deployed the AKS component. The operator connection, external registry pull and egress paths in this view still need end-to-end tests.
[Source](../../diagrams/private-aks-logical.mmd). Related:
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
and
[ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md)
(recommended, not accepted).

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
expected when the module sets nothing, not verified in Azure. "External" marks
what others supply. Boxes with a boundary label are trust boundaries. In words,
operators resolve the private API name and manage the cluster through a private
endpoint. Both node pools share one subnet, pull images privately and send
outbound traffic through a firewall. Ingress is not shown because it is not
designed.

## Assumptions, dependencies and constraints

This pattern assumes one region, Linux workloads and operators on a connected
private network.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Terraform 1.9 or later (below 2.0) and AzAPI 2.12 | Platform operator | The local checks in step 3 pass |
| Resource group, resource provider registration, VM size availability and quota | Subscription owner | Step 2 |
| Subnet with room for scaling and upgrades, and network security group rules (not designed) | Network owner | Steps 2 and 7 |
| For `userDefinedRouting`, a route and firewall that allow the AKS [required outbound rules](https://learn.microsoft.com/azure/aks/outbound-rules-control-egress), ready before creation | Network owner | Nodes reach `Ready` in step 7 |
| Private DNS. AKS is expected to [create a zone in the node resource group](https://learn.microsoft.com/en-us/azure/aks/private-clusters) | DNS and network owners | The API name resolves from every management network (step 7) |
| Pod and service address ranges. The module sets none | Network owner | The defaults do not clash with connected networks |
| Management network and pipelines. Run Command is off, and Azure DevOps Microsoft-hosted agents are not supported with private clusters | Platform and release owners | Step 7 |
| A Log Analytics workspace | Monitoring owner | Step 8 |
| A private registry reachable from the nodes. See the [private ACR pattern](private-acr.md) (standalone registry tested in Azure, private pulls and end-to-end release not verified) | Registry and network owners | Step 10 |

## Build it

These steps are untested. Commands other than `terraform` and the policy checks,
property names, log table names and Defender component names are unverified. They
have not been run and have no recorded source check.

1. **Decide and record.** The platform operator records the name, region,
   outbound type, subnet, VM sizes, zones and tier. The approver reads "Decide
   before you create it" and agrees them. It worked if the record is approved.
2. **Prepare what the code does not create.** The subscription, network and
   identity owners create the resource group, subnet, route, firewall rules,
   workspace, administrator group and cluster identity. Check VM quota and free
   subnet addresses. The exact roles the cluster identity needs are unverified.
   Assign the narrowest role on the subnet and route table. It worked if each
   input in "What you supply" has a value.
3. **Run the local checks** in `infra/terraform/examples/kubernetes-service/`. It
   worked if all pass. They use mock providers.

   ```sh
   terraform init -backend=false
   terraform validate
   terraform test
   ```

4. **Plan and check.** Put the values in a `terraform.tfvars` file that is kept
   out of git. Include these, which are off by default:

   ```hcl
   lock                  = {}
   defender_workspace_id = "<log-analytics-workspace-id>"
   diagnostic_settings = {
     control_plane = {
       workspace_resource_id = "<log-analytics-workspace-id>"
     }
   }
   ```

   The default log categories are the module's selection, not `allLogs`. They
   include `kube-audit-admin`, which leaves out `get` and `list` events. Add
   `kube-audit` if you need those, and keep the other categories you need.
   [AKS logs, particularly `kube-audit`, can cost a lot](https://learn.microsoft.com/azure/aks/monitor-aks).

   Configure the backend, initialise, and save the plan.

   ```sh
   terraform plan -var-file=terraform.tfvars -out=<file>
   terraform show <file>
   terraform show -json <file> > plan.json
   ```

   - It worked if the plan creates the cluster, user node pool, diagnostic setting
     and lock.
   - Reject a plan that replaces or destroys the cluster or a node pool. No policy
     rule checks this, so a person reads the plan.
   - Run the [policy checks](../../../infra/policy-as-code/AKS.md) from the
     repository root. It worked if both report no failure. An empty plan also
     passes, so confirm the cluster and pools are in it.

     ```sh
     opa eval --input <path-to>/plan.json --data infra/policy-as-code/opa/aks \
       --fail-defined 'data.aks.guardrails.deny[_]'
     checkov -f <path-to>/plan.json --framework terraform_plan \
       --external-checks-dir infra/policy-as-code/checkov/aks/checks \
       --check CKV_AAC_AKS_001,CKV_AAC_AKS_003 --skip-download
     ```

   - In a region without availability zones, the OPA run fails. The standard
     allows such a region, but `AKS_STD_004.rego` denies pools with fewer than
     two zones and has no exception route. Record the exception, accept only those
     zone denials and check the node counts yourself.
   - Both files are sensitive. Never commit them, state or real IDs.

5. **Apply that file** once your change approval allows it. It worked if the apply
   finishes without errors.

   ```sh
   terraform apply <file>
   ```

6. **Confirm what Azure holds.** Run the
   [cluster settings check](../../runbooks/aks.md#cluster-settings-check). It
   worked if every expected value matches.
7. **Connect from a management network.** You need a cluster user role and
   `kubelogin`. Members of an administrator group get administrator access.

   ```sh
   az aks get-credentials --resource-group <resource-group> --name <cluster-name>
   kubelogin convert-kubeconfig -l azurecli
   kubectl get nodes
   ```

   It worked if the `private_fqdn` output resolves to a private address and every
   node is `Ready`.
8. **Prove the control plane logs arrive** (AKS-STD-006). The monitoring owner
   does this.
   1. Read the diagnostic setting.

      ```sh
      az monitor diagnostic-settings list --resource <cluster-id> -o json
      ```

      It worked if it names your Log Analytics workspace and enables
      `kube-apiserver`, `kube-audit-admin` and `guard`, or the `allLogs` group.
   2. Create activity for the logs to record.

      ```sh
      kubectl create namespace log-test
      kubectl delete namespace log-test
      ```

   3. Allow for ingestion delay, then query the workspace.

      ```kusto
      union isfuzzy=true
        (AzureDiagnostics | project TimeGenerated, Category, _ResourceId),
        (AKSControlPlane | project TimeGenerated, Category, _ResourceId),
        (AKSAuditAdmin | extend Category = "kube-audit-admin" | project TimeGenerated, Category, _ResourceId)
      | where TimeGenerated > ago(1h)
      | where _ResourceId =~ "<cluster-id>"
      | where Category in ("kube-apiserver", "kube-audit-admin", "guard")
      | summarize count() by Category
      ```

      It worked if all three categories have rows from the last hour. If not, fix
      the setting before any workload runs.
9. **Turn on Microsoft Defender for Containers** (AKS-STD-011). The security owner
   does this. It has a charge, and the first command changes the plan for the
   whole subscription. Get approval first. A non-production environment may skip
   this step only when the security owner records acceptance of the risk. Leave
   `defender_workspace_id` unset there.
   1. Allow the
      [outbound access Defender needs](https://learn.microsoft.com/azure/defender-for-cloud/defender-for-containers-network-access)
      through your firewall.
   2. Turn on the plan, then check the plan and the cluster sensor.

      ```sh
      az security pricing create --name Containers --tier standard \
        --subscription <subscription-id>
      az security pricing show --name Containers \
        --subscription <subscription-id> --query pricingTier
      az aks show --name <cluster-name> --resource-group <resource-group> \
        --query securityProfile.defender.securityMonitoring.enabled
      kubectl get pods --namespace kube-system
      ```

   It worked if the tier is `Standard`, the sensor setting is `true` and the
   `microsoft-defender` pods are `Running`.
10. **Let the nodes pull images.** The registry owner grants the kubelet identity
    pull access. Check the registry permission mode first. For registry RBAC,
    grant `AcrPull`. For RBAC Registry + ABAC Repository Permissions, manually
    assign `Container Registry Repository Reader` instead, with an appropriate
    repository condition if limiting access. Do not use `--attach-acr` for
    ABAC-enabled registries. See [AKS–ACR authentication](https://learn.microsoft.com/en-us/azure/aks/cluster-container-registry-integration).
    The example below is for registry RBAC only.

    ```sh
    az aks show --name <cluster-name> --resource-group <resource-group> \
      --query identityProfile.kubeletidentity.objectId -o tsv
    az role assignment create --assignee-object-id <kubelet-object-id> \
      --assignee-principal-type ServicePrincipal --role AcrPull --scope <registry-id>
    az aks check-acr --name <cluster-name> --resource-group <resource-group> \
      --acr <registry-login-server>
    ```

    Use the same kubelet identity and registry for both pull tests. Use published
    digests, set `imagePullPolicy: Always` and omit image pull secrets so the
    kubelet uses its own credentials. Confirm the allowed image starts.
    For repository-scoped access, try an uncached digest in a repository
    outside the condition. Record the pod events showing the registry denied
    access. A DNS failure, timeout or missing digest leaves that test inconclusive.
11. **Enforce pod security** before any workload runs. Follow
    [enforce pod security](../../runbooks/aks.md#enforce-pod-security). It worked
    if a privileged test pod is refused. While workloads are being fixed, the
    standard also allows the audit effect. It then worked if the runbook's audit
    result is met.
12. **Set the maintenance windows.** Follow
    [upgrades and maintenance windows](../../runbooks/aks.md#upgrades-and-maintenance-windows).
    It worked if both configurations are listed.
13. **Admit each workload.** Follow
    [give workloads access without stored secrets](../../runbooks/aks.md#give-workloads-access-without-stored-secrets).
    Workload teams also set replicas, probes, resource requests and limits, pod
    disruption budgets, network policies and pod scaling, then load test. No
    values or tests are supplied.
14. **Test refused access.** It worked if every result matches.

    | Test | Expected result |
    | --- | --- |
    | Resolve and call the API name from a network with no private path | Fails |
    | Run `kubectl get nodes` as an identity with no cluster role | Refused |
    | Run `az aks get-credentials` with `--admin` | Refused, because local accounts are off |
    | From a test pod, call a destination the firewall does not allow | Denied and logged |

## Requirement inheritance

"Inherited" means the module or this pattern carries the requirement, not that it
is met. All are recommended, not accepted.

Inherited with no further note: AKS-STD-005, AKS-STD-009.

| ID | Disposition | Reason |
| --- | --- | --- |
| AKS-STD-001 | Inherited | The module fixes a private cluster. An approved public API exception needs another design. |
| AKS-STD-002 | Inherited | The module fixes Microsoft Entra ID with Azure RBAC and turns local accounts off. Role assignments are yours. |
| AKS-STD-003 | Inherited | The module defaults to `Standard` and rejects `Free`. |
| AKS-STD-004 | Inherited | The module builds both pools with the minimum counts and zones 1, 2 and 3. You keep zones set where the region has them. |
| AKS-STD-006 | Inherited | You do it (steps 4 and 8). The module creates no diagnostic setting by default. |
| AKS-STD-007 | Inherited | You do it (step 11). The module turns on the add-on and assigns no policy. |
| AKS-STD-008 | Inherited | The module rejects blank required tags and sets them on the cluster and both pools. |
| AKS-STD-010 | Inherited | The module requires a managed identity and turns on workload identity. You admit each workload (step 13). |
| AKS-STD-011 | Inherited | You do it (steps 4 and 9). The module leaves Defender off by default. |
| AKS-STD-012 | Not applicable | The module fixes a private cluster, so there is no public API server to limit. |
| AKS-STD-013 | Inherited | The module sets `disable_local_accounts` to `true`. You test that administrator credentials are refused (step 14). |
| AKS-STD-014 | Inherited | The module defaults to `Standard` and also accepts `Premium` for any workload. The platform operator records why `Premium` is used ([Checks for other standard lines](../../runbooks/aks.md#checks-for-other-standard-lines)). |
| AKS-STD-015 | Inherited | The module requires a system pool minimum of at least three nodes and defaults to three. |
| AKS-STD-016 | Inherited | The module requires a user pool minimum of at least two nodes and defaults to two. |
| AKS-STD-017 | Inherited | The module sets `CriticalAddonsOnly=true:NoSchedule` on the system pool. |
| AKS-STD-018 | Inherited | Both pools default to zones 1, 2 and 3. The module also accepts one zone or none, so the platform operator keeps at least two where the region has them. |
| AKS-STD-019 | Inherited | The module sets the node operating system upgrade channel to `NodeImage`. |
| AKS-STD-020 | Inherited | The module sets the `stable` channel and takes no version input. The platform operator checks the running version ([Checks for other standard lines](../../runbooks/aks.md#checks-for-other-standard-lines)). |
| AKS-STD-021 | Not applicable | The module configures no ingress, and this pattern says not to use the add-on's NGINX ingress. |
| AKS-STD-022 | Inherited | The module sets Azure CNI Overlay, so a cluster it builds does not use kubenet. |
| AKS-STD-023 | Inherited | You do it (steps 4 and 8). The module creates no diagnostic setting by default. |
| AKS-STD-024 | Inherited | You do it (steps 4 and 8). The module creates no diagnostic setting by default. |
| AKS-STD-025 | Inherited | The module turns on the OIDC issuer and workload identity. Application and identity owners set up each workload (step 13). |
| AKS-STD-026 | Inherited | The module takes a user-assigned identity and no service principal. Application owners keep secrets for Azure access out of workloads (step 13). |
| AKS-STD-027 | Inherited | You do it (step 10). The module assigns no registry role. |
| AKS-STD-028 | Inherited | The identity owner grants catalog listing only where needed. Step 10 grants none, though `AcrPull` includes listing in registry RBAC mode ([Checks for other standard lines](../../runbooks/aks.md#checks-for-other-standard-lines)). |
| AKS-STD-029 | Inherited | You do it (steps 4 and 9). The profile is off while `defender_workspace_id` is null. |
| AKS-STD-030 | Not followed | This pattern designs no backup or restore. Where state cannot be rebuilt from code, the application owner and platform operator design and test it ([Checks for other standard lines](../../runbooks/aks.md#checks-for-other-standard-lines)). |
| AKS-STD-031 | Inherited | The security owner records the decision. The module sets no key or host encryption setting, and no record exists ([Checks for other standard lines](../../runbooks/aks.md#checks-for-other-standard-lines)). |
| AKS-STD-032 | Inherited | The cluster is Terraform code. No pipeline is supplied and the build steps apply by hand, so the platform owner adds source control and a pipeline. |
| AKS-STD-033 | Not followed | This pattern configures no managed Prometheus metrics or alert. The monitoring owner designs them. |
| AKS-STD-034 | Not followed | The module sets no node resource group lockdown level. The platform operator has no input for it in this pattern. |
| AKS-STD-035 | Inherited | You do it (step 4, `lock = {}`). The default is no lock. The standard notes that a lock might block a platform-initiated upgrade. |
| AKS-STD-036 | Inherited | The module sets the Cilium network policy engine. No NetworkPolicy resource is supplied, so workload teams write them (step 13). |
| AKS-STD-037 | Inherited | The network owner supplies the firewall, route and rules (steps 2 and 14). The module accepts load balancer egress, which does not meet this line. |

The [coverage register](../../standards/all-resources/coverage.yaml), entry
`containers/kubernetes-service`, records partial GR-001 and GR-003 controls and
none for
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md). The
[policy page](../../../infra/policy-as-code/AKS.md) says what each checks:

- GR-001: the cluster is private and node public IPs are disabled.
- GR-003: the four tags are on the cluster and each node pool.

Four OPA controls check requirements on a plan. They have no Checkov check or
Azure Policy definition:

- `AKS_STD_002.rego`: Microsoft Entra ID, Azure RBAC and the local account block
  are on.
- `AKS_STD_003.rego`: the tier is `Standard` or `Premium`. It also denies a `Free`
  test cluster.
- `AKS_STD_004.rego`: a system pool of at least three nodes and a user pool of at
  least two, each in two or more zones. It has no exception route.
- `AKS_STD_005.rego`: the cluster channel is `patch`, `stable` or `rapid`, and the
  node operating system channel is set and not `None`.

The module's input validation and mock tests are not guardrail controls. Controls
for a registry or virtual network do not cover AKS.

## Run it

The platform operator owns configuration, upgrades, capacity and recovery.
Application owners own workloads, their data and recovery. Operators must also
configure monitoring, alerting, maintenance windows, backup and policy
assignments. Review cadence, thresholds and recipients are your inputs.

No alert is created or designed. Choose alerts for these
[signals](../../runbooks/aks.md#signals) and name a responder.

Make every cluster change through a saved, checked plan (step 4). Portal or
command line changes can differ from state.

| Change | How to do it safely |
| --- | --- |
| Check settings | Run the [cluster settings check](../../runbooks/aks.md#cluster-settings-check) on your review cadence |
| Add a workload | Follow [workload access](../../runbooks/aks.md#give-workloads-access-without-stored-secrets). Use a separate cluster for unrelated workloads that need strong isolation |
| Change user pool VM size | [Change the user pool VM size](../../runbooks/aks.md#change-the-user-pool-vm-size) |
| Upgrades | [Upgrades and maintenance windows](../../runbooks/aks.md#upgrades-and-maintenance-windows). Test workload compatibility ahead of channel upgrades |
| Network or DNS change | Repeat steps 7 and 14 |
| Turn Defender off | [Turn off Defender](../../runbooks/aks.md#turn-off-defender-non-production-only) |
| Remove the cluster | [Remove a cluster](../../runbooks/aks.md#remove-a-cluster) |

For failures, use the [runbook](../../runbooks/aks.md). It is untested.

## Gaps and limits

- **Azure component and diagnostics tests have passed.** The module has
  mock-provider tests and an offline plan. The
  [test kit](../../../infra/tests/azure/kubernetes-service/README.md) passed one
  run on 2026-12-11 ([evidence](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md)),
  and the [diagnostics run](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md)
  on 2026-12-12 recorded 908 `AKSAuditAdmin` rows in a shared workspace. The kit
  does not check `kube-audit`, other log categories, metrics, pod security,
  workload identity in use or Defender, and it uses load balancer egress.
- **Backup and recovery are not designed.** Persistent storage, encryption key
  choice and data recovery are not designed either.
- **No regional design.** Microsoft advises multiple regions for critical
  workloads. Zone behaviour is untested. The cluster uptime SLA is not a workload
  target.
- **Private ingress is not designed**, and nor is a web application firewall. Do
  not use the application routing add-on's NGINX Ingress. Microsoft's
  [support for its critical security patches ran through November 2026](https://learn.microsoft.com/en-us/azure/aks/app-routing).
  No replacement has been assessed for this pattern.
- **Controls are partial.** No rule checks the public FQDN, DNS, egress, network
  policies, reachability, encryption, TLS, logs, pod security or Defender.
  Clusters declared with `azurerm` or other tools are not matched. No Azure Policy
  definition from this repository is assigned.
- **No alerts, health model or cost estimate.** Capacity and demand are not
  decided.
- **No network policies.** Cilium is on, but pod traffic is not restricted.
- **The lock is not a destroy guard.** We infer `terraform destroy` removes the
  lock before the cluster (untested). Read destroy plans.
- **Maintenance windows are outside the code**, so drift is not detected.
- **Variants not built:** AKS Automatic and network isolated clusters. NAT
  gateway or load balancer egress is accepted by the module but needs review under
  GR-001.
- The diagram has not been visually reviewed against the diagram standard.

## Sources

Microsoft statements link to their Microsoft Learn pages. They were recorded as
checked on the front matter date and were not opened again for later edits. No
independent evidence check is claimed. Our answers to other Microsoft
recommendations are in the
[resource standard](../../standards/aks.md#also-advised-by-microsoft). The
upgrade channel choice follows
[AKS upgrade practices](https://learn.microsoft.com/azure/architecture/operator-guides/aks/aks-upgrade-practices),
and Ubuntu is the
[AKS default node image](https://learn.microsoft.com/azure/aks/node-images#default-node-images).
