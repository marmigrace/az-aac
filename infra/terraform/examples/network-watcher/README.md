# Virtual network flow log example

Send a single virtual network flow log through an existing regional Network Watcher.

**The provider warns that creating the log can overwrite storage lifecycle rules. Stop unless the account is empty, dedicated and has no existing rules.**

## Prerequisites

Use Terraform 1.11 or later within 1.x and the committed AzureRM 4.81.0 lock.
Confirm the required Azure providers are registered and the owner has approved the cost, scope and rollback.
Arrange scoped deployment rights and separate state access. The example grants no permissions.

Check registration of Microsoft.Insights and Microsoft.Network. Use the watcher group for the deployment and the same region and subscription for every dependency.
Verify encryption, restricted network access and storage writes. Keep the onboarding confirmation tied to the account and review its rules on later changes.

## Usage

Supply `subscription_id` and the [module inputs](../../modules/management/network-watcher/README.md#prerequisites) privately.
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
For authorised testing, follow the [pattern](../../../../architecture/patterns/management/networkwatcher-standard.md). Stop on any unrelated change, deletion or unapproved replacement.

Expect one enabled flow log. Inspect effective retention and verify fresh allowed and denied test records after provisioning or a storage key change.
Preserve evidence before reducing retention or stopping the log.

The confirmation records an operator decision. Terraform does not read the account policies or check region alignment. Connection monitoring, packet capture and traffic analytics are separate.
