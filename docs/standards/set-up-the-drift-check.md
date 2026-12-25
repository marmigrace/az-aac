# Set up the scheduled drift check

The `drift` workflow reads one deployed resource each Monday at 06:00 UTC and
records pass or fail per requirement. It changes nothing in Azure. It stays off
until you complete these steps. Only the repository owner does them.

The commands below have not been run for this repository. Replace every
`<PLACEHOLDER>`. Do not paste real IDs into an issue, a pull request or a file.

## Before you start

- You can create an identity and a role assignment in the subscription, and you
  are signed in to the Azure CLI and the GitHub CLI.
- `main` is protected. Anyone who can change `main` can use this identity.
- The resource to check is deployed and stays deployed. Keep it, and the
  identity, outside the resource groups that the Azure test kits use. A test
  run can delete what is in those groups.
- The check compares the resource with
  `infra/tests/azure/<service>/as-built.yaml`. That file holds the values of the
  test deployment, such as the `owner` tag `test` and the names of the federated
  credentials. A resource with other values reports drift. For your own
  deployment, put your values in that file in your copy of the repository.

```sh
az account set --subscription <SUBSCRIPTION_NAME>
```

## 1. Create the identity and its federated credential

Use a new identity. Do not reuse the test identity, which can change resources.

```sh
az identity create -g <IDENTITY_RG> -n <DRIFT_IDENTITY_NAME> -l <REGION>

# The start of the OIDC subject for this repository. It may hold numeric IDs,
# so read it from GitHub instead of typing it.
SUB_PREFIX=$(gh api repos/<OWNER>/<REPO>/actions/oidc/customization/sub -q .sub_claim_prefix)

az identity federated-credential create \
  --name aac-drift \
  --identity-name <DRIFT_IDENTITY_NAME> -g <IDENTITY_RG> \
  --issuer https://token.actions.githubusercontent.com \
  --subject "${SUB_PREFIX}:environment:azure-drift" \
  --audiences api://AzureADTokenExchange
```

Microsoft describes the
[federated credential](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)
fields. An empty `SUB_PREFIX` means GitHub returned no prefix. Stop, and check
the subject format for your repository before you go on.

## 2. Give it Reader on one resource

```sh
PRINCIPAL_ID=$(az identity show -g <IDENTITY_RG> -n <DRIFT_IDENTITY_NAME> --query principalId -o tsv)

az role assignment create \
  --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal \
  --role Reader \
  --scope "<RESOURCE_ID>"
```

`<RESOURCE_ID>` is the full ID of the one resource. Give the identity no other
role. If sign-in later reports that it found no subscriptions, use the resource
group of that resource as the scope. Do not use the subscription.

## 3. Create the GitHub environment

Do this before step 4. A run that names a missing environment creates it with no
branch limit.

```sh
gh api -X PUT repos/<OWNER>/<REPO>/environments/azure-drift \
  -F 'deployment_branch_policy[protected_branches]=false' \
  -F 'deployment_branch_policy[custom_branch_policies]=true'
gh api -X POST repos/<OWNER>/<REPO>/environments/azure-drift/deployment-branch-policies -f name=main
```

## 4. Add the secrets, then turn the job on

Each `gh secret set` command prompts for the value, so it does not reach your
shell history.

```sh
# The identity's client ID:
az identity show -g <IDENTITY_RG> -n <DRIFT_IDENTITY_NAME> --query clientId -o tsv

gh secret set AAC_DRIFT_CLIENT_ID       --env azure-drift --repo <OWNER>/<REPO>
gh secret set AAC_DRIFT_TENANT_ID       --env azure-drift --repo <OWNER>/<REPO>
gh secret set AAC_DRIFT_SUBSCRIPTION_ID --env azure-drift --repo <OWNER>/<REPO>
gh secret set AAC_DRIFT_RESOURCE_ID     --env azure-drift --repo <OWNER>/<REPO>

# The kit to check against, for example managed-identity:
gh variable set AAC_DRIFT_SERVICE --repo <OWNER>/<REPO> --body managed-identity
```

## 5. Check that it works and finds drift

Wait a few minutes for the role assignment to take effect. Then start a run.

```sh
gh workflow run drift.yml --repo <OWNER>/<REPO> --ref main
gh run watch --repo <OWNER>/<REPO>
```

Expect a green run with a pass for each requirement in the run summary, and no
drift issue. Then change one setting on a test resource. For a managed identity:

```sh
az tag update --resource-id "<RESOURCE_ID>" --operation merge --tags owner=drifted
```

Start the run again. Expect `MI-STD-019` to fail, the run to fail and an issue
called "Drift detected on a deployed resource". Put the value back, start a
third run and expect it to pass. Close the issue yourself.

```sh
az tag update --resource-id "<RESOURCE_ID>" --operation merge --tags owner=test
```

## What a run tells you

| Result | Meaning | Issue opened |
| --- | --- | --- |
| Skipped job | `AAC_DRIFT_SERVICE` is not set, or the run is not on `main` | No |
| Green with a warning | None of the four secrets is set. Nothing was checked | No |
| Failed at the secrets step | Some secrets are set and others are missing | No |
| Failed at sign-in | Check the federated credential subject and the role | No |
| Failed, exit code 1 | A requirement failed. This is drift | Yes |
| Failed, exit code 2 | The resource could not be read, or the input was not valid | No |

A green run proves a check only when the summary lists the requirements. Logs of
a public repository are public. The workflow prints no resource ID, but read the
first run's log to confirm that nothing in it should be private.

## Turn it off

```sh
gh variable delete AAC_DRIFT_SERVICE --repo <OWNER>/<REPO>
```
