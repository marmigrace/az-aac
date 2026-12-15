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
run's Terraform state holds the registry. The default run deletes only that ID
and refuses a group with other resources. A run starts with an empty group.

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

Public network access is off. The default kit creates a registry and has no
client or role assignment. It leaves private endpoint verification open.

### Private endpoint mode

Set `AAC_ACR_PRIVATE_ENDPOINT=1` for a local run with a separately approved
Azure plan scope. The scope must include the `acr-private-endpoint` operation,
the registry and `azurerm_private_endpoint.registry` targets, and the exact test
VNet, subnet, private DNS zone and zone link as prerequisites. Include the
Azure-created NIC in `temporary_ids` alongside those IDs. Its name is the
registry name prefixed by `nic` and a hyphen.
The guard checks the mode and scope before creating the group or its resources.
Reserve the disposable group for one run and keep other writers out of it.
Azure virtual network creation is a create-or-update operation. The kit checks
the group again immediately before creating its network.
After apply, the kit polls for the registry owner's
[manual approval](../../../../architecture/patterns/networking/privatelink-standard.md)
up to 30 times with ten seconds between pending responses.

The as-built step matches the registry and home-region data A records to their
separate NIC addresses. Cleanup verifies the same saved plan and owned targets
before each deletion. It deletes the endpoint first, then the registry, zone
link, zone and VNet. Azure removes the NIC and subnet with their parents.
Foreign resources, locks, partial state or an orphan NIC stop cleanup.

## Diagnostics

This kit has no diagnostics step. A refused sign-in to the private registry is not
logged, and the kit has no way to make a sign-in that is accepted. See the
[diagnostics evidence](evidence-2026-12-12-diagnostics.md).

## What is not checked

[as-built.yaml](as-built.yaml) checks ACR-STD-001, 003, 004, 005 and 008 in
both modes. Private endpoint mode also reads back ACR-STD-002.
Resource logs (006), the delete lock (007), image scanning (009) and DNS
resolution from a client remain open.
