# Azure tests

These tests build an example in a real test subscription and then remove it.
Five services have a test kit: Event Hubs, Virtual Network, Container Registry,
Key Vault and Kubernetes Service.

## What a run deletes

- Everything it built: the namespace and its events, the virtual network and its
  security group, the registry and its images, the key vault, or the cluster.
- Azure removes a cluster's node group with the cluster. No kit deletes that
  group itself.
- A deleted key vault stays soft-deleted for 7 days. Purge protection stops
  anyone removing it sooner.
- Without `--keep-group`, the whole test resource group.
- A run deletes only inside a group that carries the kit's `created-by` tag, holds
  only the resource types the kit creates, and is in the subscription you named.
- Use a test subscription only.

## One-time setup

Names follow the [naming convention](../../../architecture/naming-convention.md).

1. Create `rg-aactest-platform-test-001` with a user-assigned managed identity,
   `id-aactest-github-test-australiaeast-001`.
2. Create the custom role `AAC test lock operator`, which lets the identity make
   and remove delete locks. `setup-groups.sh` does not create it.
3. Sign in as yourself, with rights to create roles and assign them on the
   subscription, and run:

   ```sh
   infra/tests/azure/setup-groups.sh "<subscription name>"
   ```

   It creates and tags the six test groups, gives the identity **Contributor**
   on each, and gives it the lock role on the Event Hubs and Key Vault groups.
   For AKS it makes a second identity for the cluster, gives that identity
   **Network Contributor** on the AKS group, and gives the test identity
   **Managed Identity Operator** on it. It also makes the custom role
   `AAC test group reader` and gives it to the test identity on the
   [whole subscription](#what-the-identity-can-see). It checks all six groups
   first. If one has no tag but holds resources, or that role already exists and
   allows more, it changes nothing and says so. It worked when seven lines start
   with `OK`. You can run it again safely.
4. Register any resource provider it names. Give the identity nothing else at
   subscription scope.
5. For the workflow, create a GitHub environment named `azure-test`, limited to
   the `main` branch. Add a
   [federated credential](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)
   for that environment, and the repository secrets `AZURE_CLIENT_ID`,
   `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`.

Anyone who can change `main` can use the identity. Protect that branch.

### What the identity can see

`AAC test group reader` allows one action on the whole subscription,
`Microsoft.Resources/subscriptions/resourceGroups/read`. The AKS test needs it
to confirm that the cluster's node group has gone.

| With this role, the identity | |
| --- | --- |
| Can see | Every resource group in the subscription: whether it exists, its name, region, tags and the resource that manages it |
| Cannot see | The resources inside those groups, their data, keys or role assignments |
| Cannot do | Create, change or delete anything |

Group names and tags can say things about other work in the subscription. Use a
test subscription that holds nothing else. The identity's rights inside the six
test groups come from the other roles above.

| Service | Resource group | Kit notes |
| --- | --- | --- |
| `event-hubs` | `rg-aactest-evh-test-australiaeast-001` | [Event Hubs](event-hubs/README.md) |
| `virtual-network` | `rg-aactest-network-test-australiaeast-001` | [Virtual Network](virtual-network/README.md) |
| `container-registry` | `rg-aactest-acr-test-australiaeast-001` | [Container Registry](container-registry/README.md) |
| `key-vault` | `rg-aactest-kv-test-australiaeast-001` | [Key Vault](key-vault/README.md) |
| `kubernetes-service` | `rg-aacaks-test-australiaeast-001` | [Kubernetes Service](kubernetes-service/README.md) |
| `postgresql-flexible-server` | `rg-aactest-postgresql-test-australiaeast-001` | [PostgreSQL](postgresql-flexible-server/README.md) |

## Run from your machine

You need Terraform, `az`, `jq`, `opa`, `rsync`, `git` and the repository's `.venv`
with Checkov. Run from the repository root, one service at a time:

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
WORK=<a directory outside the repository that does not exist yet>
for service in event-hubs virtual-network container-registry key-vault kubernetes-service postgresql-flexible-server; do
  infra/tests/azure/run.sh "$service" australiaeast 001 "<subscription name or ID>" "$WORK/$service" --keep-group
done
```

The command is
`run.sh <service> <location> <suffix> <subscription> <work-dir> [--keep-group]`.
Each run tears itself down before the next one starts. The loop carries on after a
failed run, so read each result. `--keep-group` keeps the groups that
`setup-groups.sh` made, with their role assignments.

It refuses to start, and changes nothing, if the service is unknown,
`AZURE_CONFIG_DIR` is unset, the work directory is inside the repository, the
signed-in subscription does not match, or the resource group already holds a
resource. AKS also refuses if its node group exists or cannot be read. After a
refusal nothing is torn down. Clear leftovers as in
[A run was cancelled](#a-run-was-cancelled).

Each step prints one line.

| Line | Meaning |
| --- | --- |
| `PASS` | The step showed what it set out to show |
| `FAIL` | The test could not show it. Read the log named in the work directory |
| `FINDING` | The test ran and found a defect in the design |
| `SKIP` | The step does not apply to this service. The reason follows |

Exit codes: 0 all passed, 1 a step failed or something remains, 2 refused to start,
3 a finding and nothing else.

It worked when each run ends `RESULT: PASS` after `STEP 8d empty-group: PASS` (or
`delete-group` without `--keep-group`), and each work directory has `evidence.md`.
Delete the work directories when you have what you need. They hold state, plans
and logs with real resource IDs. Do not copy them into this repository.

## Steps

| Step | Name | What it proves |
| --- | --- | --- |
| 1 | prerequisites | The tagged group exists, with anything the example needs first |
| 2 | plan | The example plans with nothing changed or destroyed |
| 3 | policy-checks | The expected resource types are in the plan, OPA denies nothing and Checkov passes. Otherwise nothing is applied |
| 4 | apply | The saved plan applies as planned |
| 5 | as-built | Azure's settings match the requirements in `<service>/as-built.yaml` |
| 6 | per service | A delete is refused (Event Hubs, Container Registry, Key Vault), a local administrator credential is refused (AKS), or public network access reads Disabled and no firewall rule is listed (PostgreSQL) |
| 7 | drift | A hand change is caught by plan and as-built, then fixed |
| 8 | destroy and clean up | Nothing is left behind. For AKS, 8e shows the node group has gone |

Teardown runs on a normal finish, a failure, Ctrl-C, TERM or HUP, and ignores a
second signal while it runs. For Event Hubs it first removes the delete lock with
`lock=null`, because Azure refuses to delete child resources that inherit it.

## A run was cancelled

After a `kill -9` or a lost machine, the next run refuses to start because the
group is not empty. This command deletes every resource of the kit's types in the
group, including any you added by hand, so list the group first
(`az resource list -g <group> -o table`). Then delete what is left:

```sh
infra/tests/azure/teardown.sh <service> australiaeast 001 "<subscription name or ID>" --keep-group --remove-leftovers
```

It worked when it ends `is empty and kept.` and exits 0. It refuses, before it
deletes anything, if the tag is wrong, the group holds a type the kit does not
create, or someone else's lock is there.

## Run from GitHub

The [Azure test workflow](../../../.github/workflows/azure-test.yml) signs in as
the managed identity, so no secret or personal sign-in is used.

1. Run setup above once. A run does not create its resource group.
2. Open **Actions**, **Azure test**, **Run workflow** on `main`.
3. Choose one pattern, or `all` to run them one at a time.

It worked when every job is green. Each job uploads its `evidence.md`. A job
stops without changing anything if its group already holds resources.

Do not run a kit from your machine while the workflow is running.

## Tests of the scripts

`python -m pytest -q infra/policy-as-code` runs the scripts against stub `az`,
`terraform`, `opa` and `checkov` commands. The stubs prove the scripts' logic, not
Azure's behaviour. Only a real run does that.

## Results

| Date | Example | Result | Not covered |
| --- | --- | --- | --- |
| 8 December 2026 | `virtual-network`, `australiaeast`, one subnet | Plan, apply and destroy succeeded. Subnet had the security group and default outbound access off; all four tags present; Azure's activity log showed the managed identity as the caller | Flow logs, peering, reserved subnets, DDoS, encryption, diagnostics, lock, policy checks on the real plan, runbook steps |

One successful run does not make a pattern `verified`.
