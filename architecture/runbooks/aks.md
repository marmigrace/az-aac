---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private Azure Kubernetes Service operations and recovery runbook

Maturity: guidance. The [Azure component test](../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md)
covered cluster settings and drift, and the
[diagnostics proof](../../infra/tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md)
confirmed `AKSAuditAdmin` log delivery to a shared workspace. Rehearse the
remaining operating and recovery procedures outside production before relying on
them. Commands, property names, policy names and component names are
unverified, including where a nearby sentence links a Microsoft page.

## Scope

Settings checks, pod security, workload access, upgrades, common failures, node
pool size changes and removal, for a cluster built from the
[private AKS pattern](../patterns/containers/private-aks.md).

The [Terraform module](../../infra/terraform/modules/containers/kubernetes-service/main.tf)
manages the cluster, its two node pools and, if set, diagnostic settings,
Defender sensor and delete lock. It does not manage policy assignments, role
assignments, federated credentials, maintenance windows, the Defender
subscription plan, alerts, backup or anything inside the cluster. Plan before the
next apply, and stop if the plan replaces or destroys the cluster.

## Data loss and one-way choices

- **Deleting or replacing the cluster** has no restore procedure here. Assume
  workloads, cluster objects and disks that Kubernetes created are lost
  (unverified). The approver must agree to any removal.
- **Changing the user pool VM size through Terraform deletes the old pool
  first.** Follow [change the user pool VM size](#change-the-user-pool-vm-size).
- **Node upgrades and replacement** discard data on node disks (unverified). Keep
  nothing there that you need.
- **Changing the outbound type** causes downtime and changes the egress address.
- **Changing the node subnet** is a cluster rebuild.
- **A Kubernetes version upgrade cannot be reversed** (unverified). Test before
  the channel applies it.

The sources are in the
[pattern](../patterns/containers/private-aks.md#decide-before-you-create-it).

## Roles

Generic roles. No person or team is assigned.

| Role | Does | Approves |
| --- | --- | --- |
| Platform operator | Cluster configuration, checks, upgrades and recovery | Nothing |
| Application owner | Workloads, their credentials, data and validation | Workload changes |
| Network owner | Subnet, routes, firewall, DNS and management path | Network changes |
| Identity owner | Identities, role assignments and administrator groups | Access changes |
| Security owner | Policy assignments, Defender and incidents | Exclusions and risk acceptance |
| Monitoring owner | Diagnostic setting, alerts and responders | Alert changes |
| Approver | Adopter input | Removal, rebuild and disruptive changes |

## Prerequisites

- Inputs the adopting organisation supplies: recovery targets, alert thresholds,
  maintenance window, review cadence, approvers and escalation path.
- A cluster record: name, region, environment, node resource group, registry,
  workloads, their owners and approved namespace exclusions.
- A connected network that resolves the private API name. Run Command is off. Do
  not turn it on to work around a connection failure.
- Azure CLI, `kubectl` and `kubelogin`, with a cluster role. Check with
  `kubectl get nodes`.
- Control plane logs in a Log Analytics workspace
  ([build step 8](../patterns/containers/private-aks.md#build-it)).

Never put credentials, kubeconfig files or secret values in tickets, logs,
evidence or this repository.

## Signals

No alert is created for you. Thresholds are yours.

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| API calls fail | `kubectl get nodes` times out or is refused | [Cannot reach or use the API server](#cannot-reach-or-use-the-api-server) |
| Nodes not ready | `kubectl get nodes` | [Nodes not ready](#nodes-not-ready) |
| Image pull errors | `ImagePullBackOff` in `kubectl get pods` | [Image pull fails](#image-pull-fails) |
| Pods not scheduled | `Pending` in `kubectl get pods`, and `cluster-autoscaler` logs | [Pods stay pending](#pods-stay-pending) |
| Pods rejected | Admission error from `kubectl apply` or in controller events | [Enforce pod security](#enforce-pod-security) |
| Disruption during upgrade | Activity log and node events | [Upgrades and maintenance windows](#upgrades-and-maintenance-windows) |
| Threat detected | Defender for Containers alert, if on | [Not covered](#not-covered) |

## Cluster settings check

When to use this: after each apply, and on your review cadence. The platform
operator runs it.

1. Read the cluster and its node pools.

   ```sh
   az aks show --name <cluster-name> --resource-group <resource-group> --query "{id:id, private:apiServerAccessProfile.enablePrivateCluster, entra:aadProfile.managed, azureRbac:aadProfile.enableAzureRbac, localOff:disableLocalAccounts, tier:sku.tier, upgrade:autoUpgradeProfile.upgradeChannel, nodeOs:autoUpgradeProfile.nodeOsUpgradeChannel, tags:tags}" -o json
   az aks nodepool list --cluster-name <cluster-name> --resource-group <resource-group> --query "[].{name:name, mode:mode, zones:availabilityZones, count:count, min:minCount, publicIp:enableNodePublicIp, tags:tags}" -o json
   ```

2. Compare each result. If a value differs, record it, tell the security owner and
   correct it through a checked plan.
   - `private` is `true` (AKS-STD-001).
   - `entra`, `azureRbac` and `localOff` are `true` (AKS-STD-002).
   - `tier` is `Standard` or `Premium` (AKS-STD-003).
   - One pool has mode `System` with `count` and `min` of at least 3. A separate
     pool has mode `User` with at least 2. Each lists two or more availability
     zones, unless the region has none (AKS-STD-004).
   - `upgrade` is `stable` and `nodeOs` is `NodeImage` (AKS-STD-005).
   - The cluster and every pool show non-blank `cost_centre`, `owner`,
     `environment` and `data_classification` tags (AKS-STD-008).
   - No pool has `publicIp` set to `true` (AKS-STD-009).
3. Run [build step 8](../patterns/containers/private-aks.md#build-it) again, all
   three parts. Expected: the setting names the workspace, and `kube-apiserver`,
   `kube-audit-admin` and `guard` each have rows from the last hour
   (AKS-STD-006). If not, restore the diagnostic setting with a checked plan.
4. Check Defender for Containers.

   ```sh
   az security pricing show --name Containers --subscription <subscription-id> --query pricingTier
   az aks show --name <cluster-name> --resource-group <resource-group> --query securityProfile.defender.securityMonitoring.enabled
   kubectl get pods --namespace kube-system
   ```

   Expected: `Standard`, `true` and `Running` `microsoft-defender` pods
   (AKS-STD-011). A non-production cluster may differ only with a recorded risk
   acceptance from the security owner. If not, follow
   [build step 9](../patterns/containers/private-aks.md#build-it).

## Checks for other standard lines

Run these before the first workload, then on your review cadence. None has been
run. Record each result. If one differs, tell the role in the Who column.

| ID | Who | Check | Expected |
| --- | --- | --- | --- |
| AKS-STD-012 | Security owner | Confirm the API server is still private | Private. A public API server needs an approved exception, authorised IP ranges and another design |
| AKS-STD-014 | Platform operator | Read the cluster tier | `Premium` only where the workload is recorded as mission-critical |
| AKS-STD-020 | Platform operator | Compare the cluster version with the AKS support window | The version is supported |
| AKS-STD-021 | Platform operator | Look for an ingress class from the application routing add-on | No NGINX ingress class from the add-on |
| AKS-STD-023 | Monitoring owner | Read the diagnostic setting and query for rows ([build step 8](../patterns/containers/private-aks.md#build-it)) | `kube-audit-admin` goes to the workspace and has rows |
| AKS-STD-024 | Monitoring owner | The same step, for `guard` | `guard` goes to the workspace. No rows can mean no Entra sign-in activity |
| AKS-STD-026 | Application owner | Check the cluster identity and workload manifests ([workload access](#give-workloads-access-without-stored-secrets)) | No service principal credential, client secret or `imagePullSecrets` for Azure access |
| AKS-STD-027 | Identity owner | Review the kubelet identity's roles on the registry | The pull role that matches the registry permission mode, and no push or delete role |
| AKS-STD-028 | Identity owner | Look for `Container Registry Repository Catalog Lister` on the kubelet identity | Absent unless a need to list repositories is recorded |
| AKS-STD-029 | Security owner | Read the cluster's Defender profile ([cluster settings check](#cluster-settings-check), step 4) | Enabled, unless the security owner accepted the risk for a non-production cluster |
| AKS-STD-030 | Application owner and platform operator | Where state cannot be rebuilt from code, check the Azure Backup protection and the last restore test | Protection covers the cluster and data, and a restore was tested within your interval |
| AKS-STD-031 | Security owner | Read the encryption at rest decision record | It covers KMS for secrets, host-based encryption and customer-managed disk keys |
| AKS-STD-032 | Platform owner | Compare the deployed cluster with its source repository and pipeline run | The cluster and pools come from that code, deployed by a pipeline |
| AKS-STD-033 | Monitoring owner | Check control plane metrics and alert rules | Metrics arrive and rules cover API server, scheduler and controller degradation |
| AKS-STD-034 | Platform operator | Read the node resource group lockdown restriction level | `ReadOnly`, or the gap is recorded |
| AKS-STD-035 | Platform operator | List locks on the cluster and resource group | A `CanNotDelete` lock exists |
| AKS-STD-037 | Network owner | From a test pod, call a destination the firewall does not allow | Denied. Required AKS and Defender destinations are allowed |

## Enforce pod security

When to use this: before the first workload, after an exclusion request and on
your review cadence. The security owner runs the `az policy` commands with a role
that can assign Azure Policy. The platform operator runs the `kubectl` commands.
Microsoft describes
[Azure Policy for AKS](https://learn.microsoft.com/azure/aks/use-azure-policy).

1. Find the built-in baseline initiative. Expected: one name.

   ```sh
   az policy set-definition list --query "[?displayName=='Kubernetes cluster pod security baseline standards for Linux-based workloads'].name" -o tsv
   ```

2. Read its parameters. Expected: an effect parameter and an excluded namespaces
   parameter. Use the names and values shown if they differ from those below.

   ```sh
   az policy set-definition show --name <initiative-name> --query parameters
   ```

3. For a new assignment, start with the audit effect.

   ```sh
   az policy assignment create --name <assignment-name> --scope <cluster-id> \
     --policy-set-definition <initiative-name> \
     --params '{"effect":{"value":"audit"}}'
   ```

4. Wait for the add-on to receive it. Expected:
   `kubectl get constrainttemplates` lists templates, and the portal shows a
   compliance result for the assignment. If not, check the pods in the
   `gatekeeper-system` namespace.
5. Fix each non-compliant workload, or have the security owner approve a namespace
   exclusion. Record the approval. Expected: no unexplained non-compliance.
6. Change the effect to deny. Put every excluded namespace in the list, including
   the defaults from step 2, because your list replaces them. Do not set the
   `namespaces` or `labelSelector` parameters. We understand they limit which
   namespaces and resources the policies check (unverified).

   ```sh
   az policy assignment create --name <assignment-name> --scope <cluster-id> \
     --policy-set-definition <initiative-name> \
     --params '{"effect":{"value":"deny"},"excludedNamespaces":{"value":["<namespace>"]}}'
   ```

7. Check enforcement. The security owner reads the assignment and any exemptions,
   including inherited ones. The platform operator then tries a privileged pod in
   a namespace that is not excluded. The server dry run creates nothing.

   ```sh
   az policy assignment show --name <assignment-name> --scope <cluster-id> \
     --query "{mode:enforcementMode, definition:policyDefinitionId, params:parameters}"
   az policy exemption list --scope <cluster-id> --disable-scope-strict-match -o json
   kubectl run pss-test --image=<approved-image> --privileged --dry-run=server --namespace <namespace>
   ```

   In both cases below, all of these must be true:

   - `mode` is `Default` and the definition is the one from step 1.
   - `namespaces` and `labelSelector` are not set in `params` (their effect is
     unverified).
   - Each excluded namespace has a recorded approval.
   - No exemption covers this assignment without the security owner's recorded
     approval.

   Expected when enforcing: the effect is `deny` and the pod is refused by policy.
   If the pod is accepted, run no workload. Wait and retry, then check step 4.

   Expected under the audit exception, only while workloads are fixed: the effect
   is `audit` and the portal shows a compliance result for the assignment. The
   security owner's record names each non-compliant workload, who is fixing it and
   a date that has not passed. The test pod is not refused. If any of these is
   missing, change the effect to deny (step 6).

   Either expected result, with the four items above, meets the requirement
   (AKS-STD-007).

A stricter initiative is also acceptable, but no procedure for one is supplied.

## Give workloads access without stored secrets

When to use this: before a workload first runs, when it adds a dependency and on
your review cadence. The standard allows no exception. This procedure covers
credentials that a workload uses to reach Azure resources.

1. Check the cluster identity (platform operator). Expected: `identity` is
   `UserAssigned` and `servicePrincipal` is `msi`. If not, do not admit the
   workload.

   ```sh
   az aks show --name <cluster-name> --resource-group <resource-group> \
     --query "{identity:identity.type, servicePrincipal:servicePrincipalProfile.clientId, issuer:oidcIssuerProfile.issuerUrl}"
   ```

2. List every Azure resource the workload calls (application owner). Expected: each
   has a service that accepts Microsoft Entra authentication. If one does not, the
   workload cannot meet the standard.
3. Create one user-assigned identity for the workload and give it the narrowest
   role on each resource (identity owner). Expected: the role assignment list
   shows only those.
4. Trust the workload's service account.

   ```sh
   az identity federated-credential create --name <credential-name> \
     --identity-name <identity-name> --resource-group <resource-group> \
     --issuer <issuer> --audiences api://AzureADTokenExchange \
     --subject system:serviceaccount:<namespace>:<service-account>
   ```

5. Annotate the service account with `azure.workload.identity/client-id`. Label the
   pod template `azure.workload.identity/use: "true"` and set its
   `serviceAccountName` (application owner). Deploy to a test namespace.
6. Check the pod and the call.

   ```sh
   kubectl exec <pod-name> --namespace <namespace> -- printenv AZURE_CLIENT_ID AZURE_FEDERATED_TOKEN_FILE
   ```

   Expected: both have values and the workload reads each resource from step 2. If
   not, check the subject, issuer, label and role.
7. Run the step 1 command again, then look for stored credentials across the
   cluster and the workload.

   ```sh
   kubectl get secrets --all-namespaces \
     -o custom-columns=NAMESPACE:.metadata.namespace,NAME:.metadata.name,TYPE:.type
   ```

   The application owner explains each secret, environment value, mounted file,
   Key Vault secret and image or code setting the workload uses. The platform
   operator explains secrets that no workload owns. Expected, all of these
   (AKS-STD-010):

   - The cluster's `identity` is `UserAssigned` and `servicePrincipal` is `msi`,
     so it uses a managed identity.
   - No item is a service principal secret or certificate, access key, connection
     string or token for an Azure resource.
   - Every workload that calls Azure uses its workload identity from steps 3 to 6.

   If the cluster identity differs, admit no workload and tell the security owner.
   If a credential is found, move to workload identity, revoke it and do not
   release.

Secret values never leave the cluster or vault during this review.

## Upgrades and maintenance windows

The cluster upgrades itself, including minor versions.
[Microsoft highly recommends a maintenance window of four hours or more](https://learn.microsoft.com/azure/aks/auto-upgrade-cluster).

1. Set one window for cluster upgrades and one for node images, using your agreed
   day and time.

   ```sh
   for name in aksManagedAutoUpgradeSchedule aksManagedNodeOSUpgradeSchedule; do
     az aks maintenanceconfiguration add --name "$name" \
       --cluster-name <cluster-name> --resource-group <resource-group> \
       --schedule-type Weekly --day-of-week <day> --interval-weeks 1 \
       --start-time <hh:mm> --duration 4
   done
   az aks maintenanceconfiguration list --cluster-name <cluster-name> \
     --resource-group <resource-group> -o table
   ```

   Expected: both names are listed. Check the time zone of the start time.
2. Before a channel moves to a new version, test workloads on it outside
   production. Expected: they pass, with no deprecated API in use.
3. Name an owner who keeps the cluster on a supported version. From 1 June 2027,
   [AKS upgrades clusters left on unsupported versions](https://learn.microsoft.com/azure/aks/auto-upgrade-cluster)
   outside your window.

If an upgrade fails, record the error, check pod disruption budgets, subnet space
and quota, then raise a support request.

## Cannot reach or use the API server

1. Resolve the private API name from the client. Expected: a private address. If
   not, check the private DNS zone in the node resource group and its virtual
   network links.
2. Check the network path on TCP 443. If the private endpoint was deleted or
   changed, [the cluster stops functioning](https://learn.microsoft.com/en-us/azure/aks/private-clusters).
   Raise a support request.
3. If the call is refused, check group membership and cluster role assignments.
   Run `kubelogin convert-kubeconfig -l azurecli` again.
4. Do not make the cluster public, turn on local accounts or turn on Run Command.

## Nodes not ready

1. Run `kubectl describe node <node-name>` and record the conditions.
2. Check recent route, firewall, network security group and DNS changes against
   the
   [required outbound rules](https://learn.microsoft.com/azure/aks/outbound-rules-control-egress).
   Expected: required destinations are allowed. Reverse a change that blocks one.
3. Check the activity log for an upgrade or a platform event.
4. If the nodes do not return to `Ready`, raise a support request.

## Image pull fails

1. Run `kubectl describe pod <pod-name> --namespace <namespace>` and read the
   error.
2. Run `az aks check-acr` as in
   [build step 10](../patterns/containers/private-aks.md#build-it). Expected: it
   reports that the cluster can pull.
3. If not, follow Microsoft's
   [image pull troubleshooting](https://learn.microsoft.com/troubleshoot/azure/azure-kubernetes/connectivity/cannot-pull-image-from-acr-to-aks-cluster).
   Do not make the registry public or add registry passwords.

## Pods stay pending

1. Run `kubectl describe pod <pod-name> --namespace <namespace>` and read the
   scheduling reason.
2. Check the user pool count against its maximum, VM quota and free subnet
   addresses.
3. If the pool is at its maximum, raise `user_node_pool.max_count` through a
   checked plan. Expected: the pod is scheduled. Do not move workloads to the
   system pool.

## Change the user pool VM size

This avoids deleting the only user pool first. It is the module's
[recorded approach](../../infra/terraform/modules/containers/kubernetes-service/README.md#changes-that-cause-an-outage)
and has not been tried. Get approval.

1. Check quota and subnet space for a second pool.
2. Add a temporary user pool with `az aks nodepool add`, using the same subnet,
   zones, tags, no node public IP and enough capacity. Expected: its nodes are
   `Ready`.
3. Cordon and drain the old pool's nodes. Expected: workloads run on the temporary
   pool and meet their checks. If not, uncordon the old nodes and stop.
4. Change `vm_size`, plan and check that only the user pool is replaced. Apply.
   Expected: the new pool is `Ready`.
5. Drain the temporary pool, check workloads, then delete it.

## Zone or region failure

Both pools default to three zones. Zone behaviour is untested. There is no
regional design or restore procedure. Application owners follow their own
recovery plans.

## Turn off Defender (non-production only)

Get the security owner's recorded acceptance first. Setting
`defender_workspace_id` to `null` might not turn the sensor off.

1. Run `az aks update --disable-defender --name <cluster-name> --resource-group <resource-group>`.
2. Set `defender_workspace_id = null` and check the next plan. Expected: the
   cluster setting check shows the sensor off.
3. Follow
   [remove Defender for Containers](https://learn.microsoft.com/azure/defender-for-cloud/defender-for-containers-remove?tabs=aks).
   The subscription plan affects other clusters, so check with their owners.

## Remove a cluster

1. Confirm with each application owner that workloads and data have moved. Get
   approval.
2. Delete the policy assignment at the cluster scope. Remove the federated
   credentials and role assignments made for this cluster.
3. Apply with `lock = null` after reviewing the plan.
4. Review a destroy plan, then destroy. Expected: `az aks show` reports that the
   cluster is not found. Check the node resource group is gone.

## Rollback

- Policy effect: assign again with the audit effect, with the security owner's
  record.
- Role assignment, federated credential, maintenance window or lock: create or
  apply it again.
- Temporary node pool: uncordon the old nodes while the old pool still exists.
- Deleted cluster and version upgrades: no rollback.

## Not covered

Backup and restore, regional recovery, security incident response for a cluster or
container, ingress, network policies, secret provider classes, alert creation,
system pool migration and cluster rebuild. These are gaps. The adopting
organisation owns writing them.

## Evidence to keep

Keep outside source control, with restricted access: approvals, times, settings
check results, namespace exclusions, workload access reviews and incident notes.
Do not store secrets, credentials, identifiers or addresses in this repository.
