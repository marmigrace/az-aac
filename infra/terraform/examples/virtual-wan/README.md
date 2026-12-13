# Virtual WAN hub example

Prepare one Standard WAN and an unconnected regional hub.

**Changing hub addressing can force replacement. Export routing and all dependencies before approving a replacement or removing a hub.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the committed AzureRM 4.81.0 lock.
Confirm the required Azure providers are registered and the owner has approved the cost, scope and rollback.
Arrange scoped deployment rights and separate state access. The example grants no permissions.

Confirm the /23 fits the gateway and inspection plan. Compare it with all current and planned hub, branch and spoke networks.
Approve hub charges before starting, including charges while no connections exist.

## Usage

Supply `subscription_id` and the [module inputs](../../modules/networking/virtual-wan/README.md#prerequisites) privately.
Use a dedicated Azure Storage backend with federated authentication.
Provide `storage_account_name`, `container_name` and a unique `key` outside the checkout.
Keep all input files, state, plans and raw evidence outside Git.

Run the following offline before requesting a live plan.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

The [synthetic fixtures](tests/baseline.tftest.hcl) must pass without Azure access. Never deploy them.
For authorised testing, follow the [pattern](../../../../architecture/patterns/networking/vwan-standard.md). Stop on any unrelated change, deletion or unapproved replacement.

Expect one WAN and one unconnected hub. Check provisioning state and export routes before choosing routing intent or custom tables.
Test forwarding and isolation in both directions before allowing consumer traffic.

Branch settings alone cannot guarantee isolation. Gateways, routing policies, connections, inspection and failover are external.
