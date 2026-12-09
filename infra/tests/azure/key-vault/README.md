# Key Vault test

This test builds the
[Key Vault example](../../../terraform/examples/key-vault/README.md), reads it
back, tries to delete the locked vault, changes the firewall bypass by hand,
fixes it, and removes it. **It has not been run against Azure.**

## What this deletes, and what stays

**Purge protection is on and cannot be turned off.** Each run leaves one
soft-deleted vault for 7 days. Nobody can purge it sooner, and its name stays
taken. Azure then removes it.

- The run deletes the vault, its private endpoint, the DNS zone and the virtual
  network. The test stores no secret, key or certificate.
- Without `--keep-group`, it also deletes the group
  `rg-aactest-kv-test-<code>-<suffix>`.
- The test never purges or recovers a vault.
- A run does not start while the group holds a resource.

The module's own default retention is 90 days. The test chooses 7, the shortest,
and retention cannot be changed after creation.

## Inputs and command

Set up once as the [Azure tests README](../README.md#one-time-setup) says. Run
`setup-groups.sh` again if you ran it before this kit existed: it makes the Key
Vault group and gives the identity the lock role on it. The fixed values are in
[key-vault.tfvars.json](key-vault.tfvars.json). The script reads the tenant ID
from your Azure CLI sign-in.

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh key-vault "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory> --keep-group
```

Each run makes a new vault name, for example `kv-aac1a2b3c4d-test-001`, so a
repeat run within 7 days does not meet a soft-deleted vault.

It worked when it ends `RESULT: PASS` and step 8d shows the group is empty. If
the run fails, read the step lines and then
[clear what is left](../README.md#a-run-was-cancelled). That also soft-deletes
any vault in the group.

## What it builds and costs

One vault, **Standard** tier, with public network access off, a private
endpoint, a `CanNotDelete` lock, and a virtual network and private DNS zone for
the endpoint. Check current prices and that teardown passed.

The test creates no role assignment, so nothing can read or write data.

## What is not checked

[as-built.yaml](as-built.yaml) checks KV-STD-002, 003, 004, 005, 007, 008 and
009, and gives a reason for each requirement it does not check. The main gaps
are audit logs and alerts (KV-STD-006), Defender for Key Vault (010) and DNS
resolution from a client.
