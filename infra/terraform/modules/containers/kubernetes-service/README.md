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

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Node OS | Ubuntu | [AKS default](https://learn.microsoft.com/azure/aks/node-images#default-node-images) |
| Pricing tier | Standard | [Recommendation table](../../../../../architecture/recommendations/aks.md): use a tier with an uptime SLA |
| Availability zones | 1, 2, 3 | Recommendation table; use an empty list in a region without zones |
| Minimum system nodes | 3 | [Microsoft recommends three](https://learn.microsoft.com/azure/aks/use-system-pools) |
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

Tests use mock providers. An offline plan on 2026-12-08 showed the settings
above in the planned resources. Nothing has been deployed to Azure.
[Policy checks](../../../../policy-as-code/AKS.md) cover part of the guardrails
and have not been run against a real plan.
