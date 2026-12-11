# Single-service ACR root

This is a runnable root for the registry module only, not a landing zone or
cross-domain composition. It creates no private endpoint, DNS, roles or policy
assignments. See the [module](../../modules/containers/container-registry/README.md)
and [partial guardrail controls](../../../policy-as-code/ACR.md).

**This registry cannot be removed with `terraform destroy`** (`prevent_destroy`).
Read [deleting or replacing the registry](../../modules/containers/container-registry/README.md#deleting-or-replacing-the-registry)
first, and add a delete lock.

**This root no longer defaults to local state.** It declares an empty
`backend "azurerm" {}` block, so `terraform init` needs `-backend-config`
settings (see [Remote state](#remote-state-in-existing-azure-storage)).
Earlier versions had no backend block and used local state. If you applied
that version, do not run `terraform init` with the new block until you have
read [Existing state and migration](#existing-state-and-migration). The
offline checks use `terraform init -backend=false` and are not affected.

## Before use

Use Terraform 1.7+ and the locked `azurerm` 4.x provider. Supply the five
required inputs in `variables.tf` using your organisation's approved secure
input mechanism. Choose a globally unique name, an existing resource group
and region, and approved, non-sensitive tag values. The subscription ID is
an input, not a credential. Configure Azure authentication outside this
repository with a least-privilege identity; do not commit credentials.

State and plan files can contain sensitive data: protect them and never
commit them. Do not rely on `.gitignore` as an access control.

## Remote state in existing Azure Storage

The root declares a partial AzureRM backend. You supply the coordinates at
init from these non-blank environment variables:

| Variable | Operator-supplied value |
| --- | --- |
| `ACR_BACKEND_RESOURCE_GROUP` | Existing storage account's resource group |
| `ACR_BACKEND_STORAGE_ACCOUNT` | Existing storage account name |
| `ACR_BACKEND_CONTAINER` | Existing blob container name |
| `ACR_BACKEND_KEY` | Unique state blob key for this root and environment |

Values must not have leading or trailing whitespace. No values, credentials
or subscription IDs are supplied by the repository. Terraform does not
create the resource group, storage account or container. Bootstrap them
separately before use. Configure encryption, network access, restricted
access, versioning and recovery, and operational monitoring according to your
organisation's requirements. The AzureRM backend uses blob leases for
locking; do not disable locking or force-unlock without an approved incident
procedure. Protect state, backups and plans as sensitive data.

Authenticate outside git using an approved identity, preferably workload
identity or another supported Entra method. For the backend, grant the identity
the least privilege required, normally **Storage Blob Data Contributor** at
the container scope. Extra management-plane access can be needed for
non-default endpoint discovery. Separately grant the provider identity only
the Azure resource permissions needed for the ACR. Verify access, network
reachability and recovery before use. See the
[AzureRM backend authentication and role guidance](https://developer.hashicorp.com/terraform/language/backend/azurerm)
and [Microsoft storage authorisation guidance](https://learn.microsoft.com/azure/storage/blobs/authorize-access-azure-active-directory).

`TF_VAR_subscription_id` selects the ACR provider subscription, not the
backend state location. If backend endpoint discovery or the chosen
authentication method needs a subscription, configure the appropriate
backend subscription through the supported Azure authentication environment
or CLI session; it may differ from the ACR subscription. Verify both
independently. Do not put credentials in backend configuration: Terraform
persists backend configuration in working data and saved plans.

### Backend guard

[`scripts/check_backend.py`](../../../../scripts/check_backend.py) stops a
run that would use the wrong or an unsafe backend. Python 3 must be on
`PATH`. Run it from this directory, by its path, because it reads this
directory's `.terraform` working data.

- Before `terraform init`, run `python3 ../../../../scripts/check_backend.py --pre-init <init arguments>`.
  It rejects non-empty `ARM_ACCESS_KEY` and `ARM_SAS_TOKEN`, and any non-empty
  `TF_CLI_ARGS` or `TF_CLI_ARGS_init`. It accepts `-backend-config` only as
  `key=value` for the four coordinates and `use_azuread_auth=true`, so a
  backend file or a key or SAS setting is rejected. If working data from an
  earlier init exists, it rejects an `access_key` or `sas_token` there and
  fails on unreadable or malformed metadata. Missing metadata is allowed for
  a fresh or offline directory.
- Before `terraform plan` and `apply`, run `python3 ../../../../scripts/check_backend.py`.
  It checks Terraform's initialised backend metadata against all four
  variables and requires AzureRM with Entra data-plane authentication. It
  stops if the backend was not initialised, including after
  `init -backend=false`, or the coordinates differ.

The guard is a safeguard, not an authorisation boundary. It does not prevent
direct Terraform use, modified configuration or other bypasses, and does not
validate workspaces or Azure permissions. It checks the current working
backend metadata, not the backend configuration embedded in a saved plan. A
saved plan from a different backend is not validated by it. Use only a
protected plan you just created, independently verify its provenance and
target backend, and do not apply an untrusted or stale plan. A fail-closed
saved-plan provenance check would require a separately designed workflow.
The guard's unit tests run in `python scripts/check.py`.

### Recommended controlled workflow (not implemented)

The owner-selected proposed community direction is to recommend a separate
private deployment repository. This does not establish that one exists or
approve implementation. Microsoft does not mandate a private repository or
a particular approval service. All prerequisites and technical and security
reviews remain open. The proposal is not a control provided by this
repository; retain the manual process below unless the owner approves a
replacement.

The trusted producer would use an isolated runner, protected workflow and
source revision, verified toolchain and controlled inputs. It must not
execute untrusted PR code or consume untrusted artifacts or caches. In a
fresh working directory it would initialise the approved backend, check its
observed backend configuration, workspace and provider subscription against
an owner-controlled target mapping, and create and scan one plan. An
independently controlled complete expected ACR inventory must be supplied to
the [partial ACR scanner](../../../policy-as-code/ACR.md#mandatory-plan-scan).
Separate review and enforcement must reject unexpected resources and actions;
the scanner alone does not cover all resources or guardrails.

The producer would generate authenticated attestations binding the exact
binary plan digest to its workflow and revision, run identity and attempt,
observed backend, workspace, provider subscription, expected inventory and
policy result. These are **producer observations**, not independent inspection
of the embedded backend or proof of the actual Azure target. Terraform uses
the saved plan's embedded backend; neither the backend guard nor plan JSON
proves its identity or provenance. See
[Terraform backend configuration](https://developer.hashicorp.com/terraform/language/backend)
and [JSON output format](https://developer.hashicorp.com/terraform/internals/json-format).
Compromised trusted code, tools, runners or administrators could make false
claims or bypass the proposed controls.

An authorised reviewer would inspect the protected plan and policy findings.
A separate authenticated approval must bind the plan digest, target, policy
result, immutable workflow and revision, run identity and attempt, and
expiry. Before apply, a protected verifier would fail closed on missing,
invalid, ambiguous, expired or mismatched attestations, approval, target
evidence or policy results; verify the signer and source against approved
identities and revisions; and apply only the verified bytes from isolated
staging. It must atomically consume a protected one-use approval and
serialise operations per target across all participating runs. An uncertain
or failed outcome remains consumed and requires investigation and a new plan.
Keep Terraform locking enabled. These measures do not detect every
out-of-band Azure change.

Protect plaintext plans, state, review output, temporary files, logs and
runner disks with restricted access and appropriate encryption and recovery.
In particular, Terraform may write state locally if remote persistence fails;
do not discard that recovery evidence as routine cleanup. Repository readers
can download GitHub workflow artifacts, and public repository attestations
enter a public transparency log. Private storage and limited access improve
confidentiality but add availability, cost and recovery responsibilities.

Separate least-privilege Entra identities for planning and applying require
independently managed federation and Azure RBAC. Restrict trust to the
intended workflow and environment, and test actual OIDC claims and token
exchange: an environment subject alone does not identify a workflow. Any
code in a job with token access may request a token. Audit and constrain
alternative identities, role assignments and their administrators, storage
access keys and SAS, including break-glass paths; otherwise they can bypass
workflow approval. A planning identity may need backend write permissions for
locking and state handling. These controls require GitHub, Entra and Azure
owner configuration beyond this repository.

**Owner decisions and gates:** choose the approval mechanism and reviewer
separation, target mapping and allowed resources/actions, artifact store,
retention and permissions, availability and recovery, expiry and atomic
replay ledger, and break-glass authority. Standard GitHub environment
approval authorises a job rather than a digest, and only one required reviewer
must approve. GitHub Free, Pro and Team offer required reviewers only for
public repositories; private-repository attestations require GitHub
Enterprise Cloud. Custom deployment protection rules are in public preview.
Verify entitlements, bypass settings and the proposed approval mechanism
before relying on them.

Before any production use, complete design and security review, implement
the controls and obtain authorisation for non-production live testing.
Acceptance tests must include a valid approved plan and rejection of changed
plan bytes, wrong backend/workspace/subscription evidence or inventory,
unexpected resources/actions, invalid signer/revision/run, policy failure,
missing, substituted or expired approval, replay, concurrent consumption and
overlapping operations for one target. Test uncertain outcomes, protected
recovery, actual OIDC claims and alternative identity bypasses. Offline tests
alone cannot establish GitHub or Azure enforcement; none of these proposed
acceptance tests has been run here.

**Sources checked 2026-12-08:** [Microsoft OIDC guidance](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)
describes federation and `id-token` permission;
[Microsoft RBAC guidance](https://learn.microsoft.com/en-us/azure/role-based-access-control/best-practices#only-grant-the-access-users-need)
recommends narrow least privilege; and
[Microsoft state guidance](https://learn.microsoft.com/en-us/azure/developer/terraform/store-state-in-azure-storage#4-understand-state-locking)
describes Azure Storage state locking. Its stronger statement that state is
never written locally conflicts with [HashiCorp's persistence-failure exception](https://developer.hashicorp.com/terraform/language/state/backends#state-storage);
protect runner disks accordingly. [GitHub environment rules](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments#required-reviewers)
describe reviewer and plan limitations and the custom-rule preview.
[GitHub attestation prerequisites](https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds)
describe private-repository entitlement.
[GitHub attestation verification](https://cli.github.com/manual/gh_attestation_verify)
supports identity and digest verification, not proof of Terraform backend
contents. [GitHub artifact access](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts)
and [attestation security](https://docs.github.com/en/actions/concepts/security/artifact-attestations)
describe download access and transparency-log exposure.

### Offline checks

From this directory, run the checks below. The backend variables are not
needed. Initialisation downloads the locked provider from the Terraform
Registry but does not initialise the Azure backend. The test uses a mock
provider and does not create resources.

```sh
cd infra/terraform/examples/container-registry
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

All three commands should finish without errors, and `terraform test` should
report `1 passed, 0 failed`. The validate workflow runs the same commands for
this root. The backend guard's tests run from the repository root:

```sh
python -m pytest -q scripts/tests/test_check_backend.py
```

These checks do not execute a real backend init or prove Azure-side
permissions, backend availability, workspace, saved-plan backend or
provenance.

### Existing state and migration

**Stop before initialising the remote backend if this root has been used.**
An empty remote key would make existing resources appear unmanaged. Never run
two independent states against the same resources. Inventory all workspaces
and back up state securely; arrange an authorised migration and verify
resource addresses, lineage and serial, and remote state before planning or
deploying.

For this root's earlier default local backend, one possible controlled
migration is to work in this directory, keep its existing Terraform working
data and state, set the four backend variables and authentication, and run
interactively:

```sh
python3 ../../../../scripts/check_backend.py --pre-init init -migrate-state \
  -backend-config="use_azuread_auth=true" \
  -backend-config="resource_group_name=$ACR_BACKEND_RESOURCE_GROUP" \
  -backend-config="storage_account_name=$ACR_BACKEND_STORAGE_ACCOUNT" \
  -backend-config="container_name=$ACR_BACKEND_CONTAINER" \
  -backend-config="key=$ACR_BACKEND_KEY"
terraform init -migrate-state -lockfile=readonly \
  -backend-config="use_azuread_auth=true" \
  -backend-config="resource_group_name=$ACR_BACKEND_RESOURCE_GROUP" \
  -backend-config="storage_account_name=$ACR_BACKEND_STORAGE_ACCOUNT" \
  -backend-config="container_name=$ACR_BACKEND_CONTAINER" \
  -backend-config="key=$ACR_BACKEND_KEY"
```

The first command checks the arguments and prints nothing when they pass. Review
Terraform's migration prompts; do not overwrite existing remote state. For
existing remote backends or non-default workspaces, design and test a
separate migration appropriate to that source. Do not assume the command
above migrates them. See [Terraform backend migration](https://developer.hashicorp.com/terraform/language/backend#initialize-the-backend).

### Approved deployment

After migration or confirming this is a genuinely new, unique state key,
set the four backend variables to operator-provided values outside git.
Supply the five root inputs at runtime using the `TF_VAR_` names, with
approved values, and authenticate externally. Use a protected working
directory and, from this directory, run:

```sh
ARGS=(-lockfile=readonly -backend-config="use_azuread_auth=true"
  -backend-config="resource_group_name=$ACR_BACKEND_RESOURCE_GROUP"
  -backend-config="storage_account_name=$ACR_BACKEND_STORAGE_ACCOUNT"
  -backend-config="container_name=$ACR_BACKEND_CONTAINER"
  -backend-config="key=$ACR_BACKEND_KEY")
python3 ../../../../scripts/check_backend.py --pre-init init "${ARGS[@]}"
terraform init "${ARGS[@]}"
python3 ../../../../scripts/check_backend.py
terraform validate
terraform plan -out="$PWD/acr.tfplan"
```

Each guard command should print nothing and exit 0. `terraform init` should
report that it initialised the `azurerm` backend. Review the plan, target
subscription, backend and policy findings, and obtain the required approval.
Then run the guard again and, only then, an authorised operator may run:

```sh
python3 ../../../../scripts/check_backend.py
terraform apply "$PWD/acr.tfplan"
```

No deployment is automatic. Do not reuse a stale plan after changing inputs,
backend, identity or configuration. Changing backend coordinates is a state
migration decision, not a way to create a fresh state; stop and migrate
deliberately.

Provision and test the private endpoint, DNS, routes and registry permissions
separately before relying on data-plane access. This example does not validate
actual Azure availability, connectivity, quota, identity, or policy aliases.
