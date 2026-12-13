# DDoS Network Protection example

Prepare one protection plan and an attack-status alert for each supplied public address.

**Removing a plan or alert can leave addresses exposed or silence incident notifications. Obtain owner approval and verify replacement coverage first.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the committed AzureRM 4.81.0 lock.
Confirm the required Azure providers are registered and the owner has approved the cost, scope and rollback.
Arrange scoped deployment rights and separate state access. The example grants no permissions.

Approve recurring plan and alert charges. Verify every address is eligible and inventory all exclusions.
Confirm the action group has a tested responder. Allow reads of the monitored addresses and the receiver, plus writes to plan and alerts.

## Usage

Supply `subscription_id` and the [module inputs](../../modules/networking/ddos-protection/README.md#prerequisites) privately.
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
For authorised testing, follow the [pattern](../../../../architecture/patterns/networking/ddos-standard.md). Stop on any unrelated change, deletion or unapproved replacement.

Expect one plan and one enabled rule per address. Pass the plan ID to the virtual network owner for association in the owning configuration.
Verify effective protection and notification separately. Use approved test procedures only.

Creating the plan does not associate any network. The operator must reconcile the inventory, configure mitigation logs and review unsupported ingress paths.
