# Container Registry test

This test builds the
[Container Registry example](../../../terraform/examples/container-registry/README.md),
reads it back, checks that Terraform refuses to destroy it, turns anonymous pull on
by hand, fixes it, and removes it.

## What this deletes

- The registry and any image in it. The test pushes none.
- Without `--keep-group`, the whole group `rg-aactest-acr-test-<code>-<suffix>`.

The module sets `prevent_destroy`, and the test does not switch it off. At the end,
`teardown.sh` deletes the registry with the Azure CLI. It does so only when this
run's Terraform state holds the registry, and it deletes only that ID. If the
group holds anything else, it deletes nothing and the run fails. A run does not
start while the group holds a resource.

The registry example declares an empty remote `backend "azurerm"` block. The test
has no storage account for state, so its copy of the example drops that block and
keeps the state in the work directory. The file in the repository is not changed.
Without this, step 2 stopped at `terraform init` asking for backend settings.

## Inputs and command

Set up once as the [Azure tests README](../README.md#one-time-setup) says. The
variables are in [container-registry.tfvars.json](container-registry.tfvars.json).

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh container-registry "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory> --keep-group
```

The registry is named `craactesttest<code><suffix>`. The name is global. If
Azure says it is taken, run `setup-groups.sh "<subscription name>" "$TEST_LOCATION" 002`
and use suffix `002`.

It worked when it ends `RESULT: PASS`. Step 8c prints `SKIP` for the reason above,
and step 8d shows the group is empty.

## What it builds and costs

One registry, **Premium** tier. The module fixes Premium and ACR-STD-001 requires
it, because private endpoints need it. There is no cheaper choice. Premium is
charged by the day, so check the current price and that teardown passed.

Public network access is off. The kit makes a virtual network, a subnet and the
`privatelink.azurecr.io` private DNS zone, and adds a private endpoint with a DNS
zone group to its copy of the example (`private-endpoint.tf`). The test creates no
role assignment and has no client, so nothing can push or pull. The as-built step
reads the registry's A record back and compares it with the endpoint's address.

## Diagnostics

This kit has no diagnostics step. A refused sign-in to the private registry is not
logged, and the kit has no way to make a sign-in that is accepted. See the
[diagnostics evidence](evidence-2026-12-12-diagnostics.md).

## What is not checked

[as-built.yaml](as-built.yaml) checks ACR-STD-001, 002, 003, 004, 005 and 008, and gives
a reason for each requirement it does not check. The main gaps are resource logs (006), the delete lock (007) and image
scanning (009). The module creates none of them.
