# Kubernetes Service module

Creates one private AKS cluster with the Azure Verified Module
[`Azure/avm-res-containerservice-managedcluster/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-containerservice-managedcluster/azurerm/0.9.0)
0.9.0 (AzAPI, Terraform 1.9+). The module is before version 1.0. It manages node
pools through a preview API version.

**Always on:** private API server without a public name, Run Command off,
Microsoft Entra with Azure RBAC, local accounts off, workload identity, Azure
Policy add-on, Key Vault secrets provider with rotation, image cleaner, Azure
CNI overlay with Cilium, stable channel and node image upgrades, separate system and
user pools without node public IPs. Telemetry is off.

**You supply:** an existing resource group, node subnet, outbound path,
user-assigned identity with rights on that network, administrator groups, VM
sizes and tags. It creates no registry, firewall, private DNS zone, workspace,
role assignment, backup or policy assignment.

`defender_workspace_id`, `diagnostic_settings` and `lock` are optional and off.

## Changes that cause an outage

Read every plan. These follow from the pinned module and AzAPI 2.14.0 source and
from Microsoft guidance. None has been tried against Azure.

- **`user_node_pool.vm_size`** replaces the user pool, and the old pool is
  **deleted first**. Workloads have nowhere to run until the new pool is ready.
  To avoid that, add a temporary user pool outside Terraform
  (`az aks nodepool add`) with the same subnet, zones and enough capacity, move
  the workloads to it (cordon and drain the old pool), apply the change, move
  them back, then delete the temporary pool. Check quota and subnet space first.
  The Microsoft module's `create_agentpools_before_destroy` option is not
  offered here.
- **`system_node_pool.vm_size`** is sent as an update to the existing system
  pool. Do not expect Azure to accept it: plan a
  [system pool migration](https://learn.microsoft.com/azure/aks/use-system-pools).
- **`node_subnet_id`**: treat a change as a cluster rebuild and do not apply it
  to a running cluster. The Microsoft module lists the system pool subnet as a
  replacement trigger but also ignores that pool list after creation, so expect
  in-place updates that Azure may reject, not a clean replacement.
- **`outbound_type`**: Microsoft states that changing it
  [disrupts connectivity, changes the egress IP address and causes downtime](https://learn.microsoft.com/azure/aks/egress-outboundtype).
  `managedNATGateway` is rejected because it is for AKS-managed virtual
  networks and this module always uses your subnet.

## Diagnostic logs and cost

Resource logs have a charge. Microsoft warns that
[AKS logs, particularly `kube-audit`, can cost a lot](https://learn.microsoft.com/azure/aks/monitor-aks).
A `diagnostic_settings` entry therefore selects these categories by default:
`cloud-controller-manager`, `cluster-autoscaler`, `csi-azuredisk-controller`,
`csi-azurefile-controller`, `csi-snapshot-controller`, `guard`,
`kube-apiserver`, `kube-audit-admin`, `kube-controller-manager` and
`kube-scheduler`. The selection is this module's choice.

`kube-audit-admin` leaves out `get` and `list` events. If you need them, add
`kube-audit` to `log_categories`. To collect everything, set
`log_categories = []` and `log_groups = ["allLogs"]`.

**Upgrading:** earlier versions defaulted to `allLogs`. The next apply of an
existing entry that relied on that default stops collecting `kube-audit`.

## Turning Defender off

Setting `defender_workspace_id` back to `null` might not turn Defender off,
because the Microsoft module leaves null properties out of the request, and
charges could continue (not tested). Turn it off yourself with
`az aks update --disable-defender`, then check the cluster. Follow
[Remove Defender for Containers](https://learn.microsoft.com/azure/defender-for-cloud/defender-for-containers-remove?tabs=aks),
including the subscription plan setting.

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Node OS | Ubuntu | [AKS default](https://learn.microsoft.com/azure/aks/node-images#default-node-images) |
| Pricing tier | Standard | [Microsoft advice](../../../../../architecture/standards/aks.md#also-advised-by-microsoft): use a tier with an uptime SLA |
| Availability zones | 1, 2, 3 | Microsoft advice; use an empty list in a region without zones |
| Minimum system nodes | 3, and no lower value is accepted | [Microsoft recommends three](https://learn.microsoft.com/azure/aks/use-system-pools) |
| Minimum user nodes | 2 | Value used by the [AKS baseline architecture](https://learn.microsoft.com/azure/architecture/reference-architectures/containers/aks/baseline-aks#node-and-pod-scalability) |
| Maximum nodes | 5 per pool | No Microsoft default. A starting value: set your own |
| Cluster upgrade channel | `stable` | [Microsoft recommends stable or regular for production](https://learn.microsoft.com/azure/architecture/operator-guides/aks/aks-upgrade-practices#enroll-clusters-in-automatic-upgrade-release-channels). Set a maintenance window |
| Node OS upgrade channel | `NodeImage` | [AKS default](https://learn.microsoft.com/azure/aks/auto-upgrade-node-os-image#channels-for-node-os-image-upgrades) |
| Image cleaner interval | 168 hours | Value chosen here; check it suits your registry |
| Defender, diagnostics, lock | Off | Turn on when you supply a workspace or want the lock |

Terraform state can hold cluster credentials. Protect it.

`scripts/tests/test_secure_module_settings.py` pins the arguments passed to the
Microsoft module; update it only after a security review. The module has no
maintenance window input, so set the window outside this module.

Tests use mock providers. `terraform test` checks which inputs are rejected.
The Microsoft module does not output the cluster settings, so
[test_aks_planned_cluster.py](../../../../policy-as-code/opa/tests/test_aks_planned_cluster.py)
asserts them on the planned resources:

```sh
terraform test
python -m pytest -q ../../../../policy-as-code/opa/tests/test_aks_planned_cluster.py
```

It worked when both report no failure and no skip.

The [Azure test](../../../../tests/azure/kubernetes-service/README.md) recorded
a `PASS` on 11 December 2026 ([evidence](../../../../tests/azure/kubernetes-service/evidence-2026-12-11.md)),
running step 3 [policy checks](../../../../policy-as-code/AKS.md) on a real
plan, and a [12 December 2026 diagnostics run](../../../../tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md)
verified `kube-audit-admin` delivery to `AKSAuditAdmin`. Note that the module
changed on 12 December 2026 (`check_stale_proof.py`) and has not been re-run
since that change. Policy checks remain partial.
