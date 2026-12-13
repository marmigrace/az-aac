# Private Azure Bastion example

Prepare native client administration over a private path.

**Replacing a host interrupts sessions. Agree a tested alternate access path before any cutover.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the committed AzureRM 4.81.0 lock.
Confirm the required Azure providers are registered and the owner has approved the cost, scope and rollback.
Arrange scoped deployment rights and separate state access. The example grants no permissions.

Use a new host and an existing dedicated subnet in the deployment region. Grant subnet read and join permissions separately.
Stop until the network owner confirms the private host security rules, route compatibility, audit destination, capacity and zone support.

## Usage

Supply `subscription_id` and the [module inputs](../../modules/networking/bastion/README.md#prerequisites) privately.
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
For authorised testing, follow the [pattern](../../../../architecture/patterns/networking/bastion-standard.md). Stop on any unrelated change, deletion or unapproved replacement.

Expect a Premium host with no public address. From a private Azure client, check a permitted native session by target resource ID.
Prove an unapproved identity cannot connect and the audit record arrives.

Exclude on-premises clients, IP-based access, shareable links and recording. Clipboard and transfer settings alone cannot prevent native client data movement.
