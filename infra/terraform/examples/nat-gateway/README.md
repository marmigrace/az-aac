# StandardV2 NAT Gateway example

Reserve an explicit outbound address for a regional network.

**Replacing the gateway or address can end existing connections and invalidate external allow lists. Stage a separate cutover.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the committed AzureRM 4.81.0 lock.
Confirm the required Azure providers are registered and the owner has approved the cost, scope and rollback.
Arrange scoped deployment rights and separate state access. The example grants no permissions.

Check StandardV2 availability, known restrictions and quotas for this region and workload. Approve the public address and verify peak connection demand fits one address.
Budget for the gateway, processing and public address.

## Usage

Supply `subscription_id` and the [module inputs](../../modules/networking/nat-gateway/README.md#prerequisites) privately.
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
For authorised testing, follow the [pattern](../../../../architecture/patterns/networking/natgateway-standard.md). Stop on any unrelated change, deletion or unapproved replacement.

Expect one gateway, one public address and their association. Before attaching a test subnet separately, review effective routes and filtering.
Check the observed source address, blocked destinations, failed connections and client recovery.

This module changes no subnet association. It does not provide filtering, transport encryption or proof of the effective route.
