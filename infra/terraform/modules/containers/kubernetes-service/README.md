# Kubernetes Service module

Creates one private AKS cluster with the Azure Verified Module
[`Azure/avm-res-containerservice-managedcluster/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-containerservice-managedcluster/azurerm/0.9.0)
0.9.0 (AzAPI, Terraform 1.9+). The module is before version 1.0. It manages node
pools through a preview API version.

**Always on:** private API server without a public name, Run Command off,
Microsoft Entra with Azure RBAC, local accounts off, workload identity, Azure
Policy add-on, Key Vault secrets provider with rotation, image cleaner, Azure
CNI overlay with Cilium, patch and node image upgrades, separate system and
user pools without node public IPs. Telemetry is off.

**You supply:** an existing resource group, node subnet, outbound path,
user-assigned identity with rights on that network, administrator groups, VM
sizes and tags. It creates no registry, firewall, private DNS zone, workspace,
role assignment, backup or policy assignment.

`defender_workspace_id`, `diagnostic_settings` and `lock` are optional and off.

Terraform state can hold cluster credentials. Protect it.

Tests use mock providers. An offline plan on 2026-12-08 showed the settings
above in the planned resources. Nothing has been deployed to Azure. Automated
policy checks for this module are not written yet.
