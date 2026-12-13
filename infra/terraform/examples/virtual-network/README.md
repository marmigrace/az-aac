# Single-service VNet root

This root calls only the [VNet module](../../modules/networking/virtual-network/README.md).
Supply `subscription_id`, `name`, `resource_group_name`, `location`,
`address_space`, `tags` and optionally `subnets` and `flow_log` at runtime via
approved input mechanisms. `subnets` defaults to `{}` and `flow_log` defaults to
`null`. Select an existing resource group and approved reserved
addresses and tags. `subscription_id` selects the provider subscription;
it is not a credential. Configure authentication externally using an
approved least-privilege identity.

The root creates one network security group with Azure's default rules and
attaches it to every subnet that can take one.
Derived name: `nsg-<name without a leading vnet->` for the security group.

Limits of this root:

- It rejects `AzureBastionSubnet`. Azure Bastion needs
  [specific security group rules](https://learn.microsoft.com/azure/bastion/bastion-nsg),
  which the shared group does not have. Call the module with your own group.
- Default outbound access is off, and this root cannot attach a NAT gateway or
  route table. Workloads in these subnets get **no outbound internet path**
  from this root. Call the module with `nat_gateway_id` or `route_table_id`, or
  provide another
  [explicit outbound method](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access).

Supply `flow_log` to record traffic with a
[virtual network flow log](https://learn.microsoft.com/azure/network-watcher/vnet-flow-logs-overview).
It needs an existing Network Watcher and storage account, and a Log Analytics
workspace if you want traffic analytics. Both have charges.

Terraform 1.9+, AzAPI 2.x and AzureRM 4.11 or later 4.x are required; the root lockfile records the
tested provider selection. Initialising without backend configuration uses
local state. **Do not deploy with that default**: first configure an approved
remote backend with restricted access, encryption, locking and recovery,
without embedded credentials. Protect state, plans and downstream outputs;
never commit them, real addresses or secrets. Never let multiple states
manage the same resource. Before any migration, inventory and back up state,
then verify lineage and resource ownership with the platform owner.
See [Terraform backend guidance](https://developer.hashicorp.com/terraform/language/backend).

For local, offline mock tests, from this directory:

```sh
terraform init -backend=false -lockfile=readonly
terraform validate
terraform test
```

Initialisation downloads the provider; tests do not contact Azure. Test CIDRs
are RFC 5737 documentation-only values and must not be used for deployment.
No Azure provisioning or end-to-end testing is performed here. The root
does not create policies or network controls; see
[VNet policy gaps](../../../policy-as-code/VNet.md).

This root has no backend block. Coordinate its backend with the repository
owner; do not assume the ACR backend pattern applies here.
