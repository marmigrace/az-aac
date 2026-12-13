# Internal TCP Load Balancer example

Prepare a private TCP listener and a backend pool for a regional service.

**Replacement can change the private address and drop connections. Drain clients and retain the old pool until checks pass.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the committed AzureRM 4.81.0 lock.
Confirm the required Azure providers are registered and the owner has approved the cost, scope and rollback.
Arrange scoped deployment rights and separate state access. The example grants no permissions.

Confirm the subnet is in the same subscription and region with three supported zones. Reserve capacity for failover.
Check frontend access, probe rules and separate backend encryption before attaching any interface.

## Usage

Supply `subscription_id` and the [module inputs](../../modules/networking/regional-traffic-management/README.md#prerequisites) privately.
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
For authorised testing, follow the [pattern](../../../../architecture/patterns/networking/loadbalancing-regional.md). Stop on any unrelated change, deletion or unapproved replacement.

Expect one private listener on port 443 and an empty pool. Attach test backends separately before checking permitted and denied client paths.
Verify healthy traffic during loss of one backend, then restore it.

A successful TCP probe does not verify a certificate or application health. This component creates no Web Application Firewall or outbound path.
