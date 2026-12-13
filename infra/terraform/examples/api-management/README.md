# Internal API Management example

Create a new Developer gateway on a dedicated test subnet.

## Overview

**Never point creation at a populated service.** During initial provisioning the provider removes sample APIs, products and subscriptions.
Freeze imports until the new service is ready. Replacing the service can break identity grants and DNS records.

Use the [pattern](../../../../architecture/patterns/integration/apim-standard.md) and [runbook](../../../../architecture/runbooks/api-management.md) together.
Azure tests are **NOT RUN**. Complete the foundation proof, cost review and authorisation first.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the locked AzureRM 4.81.0.
Pre-register Microsoft.ApiManagement, Microsoft.Network and Microsoft.Insights.
Limit deployer access to service lifecycle, sample entity cleanup, tenant access read and secret listing, subnet join and diagnostics.
The example rejects a subnet outside the selected subscription. The network owner must also confirm the region, DNS, routing and security rules. Give the system identity only the backend permissions its policy needs.
Confirm the backup destination, exception decisions, restore budget and absence of other writers before the trial.

## Install

Run in this directory with a verified provider package. These checks use no Azure backend.

```sh
terraform init -backend=false -input=false
terraform validate
```

## Usage

In a separate authorised checkout, supply a protected `BACKEND_FILE` with `storage_account_name`, `container_name` and a unique `key`.
Use Microsoft Entra authentication and scoped state blob access.
Set `INPUT_FILE` to a private file containing `subscription_id` and the [workload inputs](variables.tf).

```sh
terraform init -input=false -backend-config="$BACKEND_FILE"
terraform validate
```

Follow the pattern to review the saved plan and perform an approved deployment.
Expect one internal Developer unit, a system identity and gateway log export.
Verify the exact gateway host from a private client and test external denial.
Disable the unused portal, then exercise a separately approved test API with allowed and rejected caller and backend identities.
Compare the current API revision and effective policy after a rollback and a same-tier restore.
Remove only trial records and permissions, leave purge disabled and check residual costs.

## Repository Structure

[Root](main.tf) calls one [module](../../modules/integration/api-management/README.md).
Review the [provider switches](providers.tf) and [outputs](outputs.tf).

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Use only the supplied plan tests with the mock provider. Run them in both directories.
A pass cannot establish live connectivity, effective access, recovery or cost.

## Contributing

Open a draft pull request linked to the implementation issue. A second reviewer checks the standard before merge.

## Security

Keep raw state and plans private. Use a separate state key per trial.
Never turn a mock fixture into deployment inputs. Follow the runbook for rollback and evidence retention.

## Licence

See the [repository licence](../../../../LICENSE).
