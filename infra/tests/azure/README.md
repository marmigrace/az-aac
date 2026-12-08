# Azure tests

The [Azure test workflow](../../../.github/workflows/azure-test.yml) deploys an
example to a test subscription with a managed identity, so no secret or
personal sign-in is used.

## One-time setup

Names follow the [naming convention](../../../architecture/naming-convention.md).

1. Create `rg-aactest-platform-test-001` with a user-assigned managed identity
   and a storage account with a `tfstate` container, shared key and anonymous
   access off.
2. Create one empty resource group for each service under test, for example
   `rg-aactest-network-test-001`.
3. Give the identity **Storage Blob Data Contributor** on the storage account and
   **Contributor** on each test resource group. Give it nothing at subscription
   scope. Register the resource providers yourself.
   The Event Hubs test also needs:
   - the group `rg-aactest-evh-test-ci`, tagged `created-by=aac-event-hubs-test`
     plus the standard tags, made in advance because the identity cannot
     create groups
   - a custom role with `Microsoft.Authorization/locks/read`, `write` and
     `delete`, assigned to the identity on that group only. Contributor cannot
     create or remove the delete lock the pattern requires.
4. Add a
   [federated credential](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)
   for your repository's `main` branch.
5. Add the repository secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`,
   `AZURE_SUBSCRIPTION_ID` and `TFSTATE_ACCOUNT`.

Anyone who can change `main` can use the identity. Protect that branch.

## Run

In **Actions**, run **Azure test** with `plan`, then `apply`. Check the
resources, then run `destroy` the same day and confirm the resource group is
empty.

## Results

| Date | Example | Result | Not covered |
| --- | --- | --- | --- |
| 8 December 2026 | `virtual-network`, `australiaeast`, one subnet | Plan, apply and destroy succeeded. Subnet had the security group and default outbound access off; all four tags present; Azure's activity log showed the managed identity as the caller | Flow logs, peering, reserved subnets, DDoS, encryption, diagnostics, lock, policy checks on the real plan, runbook steps |

One successful run does not make a pattern `verified`.
