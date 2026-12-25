# Key Vault test

This test builds the
[Key Vault example](../../../terraform/examples/key-vault/README.md), sends the
vault's audit log to the shared Log Analytics workspace and waits for rows,
reads it back, tries to delete the locked vault, changes the firewall bypass by
hand, fixes it, and removes it. Its last diagnostics run passed on 11 December
2026: see [the evidence](evidence-2026-12-11-diagnostics.md).

## What this deletes, and what stays

**Purge protection is on and cannot be turned off.** Each run leaves one
soft-deleted vault for 7 days. Nobody can purge it sooner, and its name stays
taken. Azure then removes it.

- The run deletes the vault, its private endpoint, the DNS zone and the virtual
  network. The test stores no secret, key or certificate.
- Without `--keep-group`, it also deletes the group
  `rg-aactest-kv-test-<code>-<suffix>`.
- The test never purges or recovers a vault.
- The diagnostic setting goes with the vault, because it is part of the same
  Terraform state. The kit only reads the shared workspace. It never changes or
  deletes it, and the setting is the only thing sent there.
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

## Diagnostics step

Step 5b proves the audit log reaches the shared workspace (KV-STD-011). The
example calls the diagnostic-setting module with `log_categories = ["AuditEvent"]`
and `log_analytics_destination_type = "Dedicated"`. The step then queries the
workspace for `AZKVAuditLogs` rows for this vault.

- The kit needs the shared workspace from
  [setup-groups.sh](../README.md#shared-observability-sink). Step 1 fails if it
  cannot read it.
- The identity that runs the kit needs rights to read the workspace and its
  data, and to write a diagnostic setting on the vault. The first run used the
  signed-in owner of the test subscription. Whether the test managed identity's
  roles are enough is not checked yet.
- The audit event is a management-plane update that sets the bypass to the value
  it already has. The kit has no data role, and the firewall blocks a data call
  from outside the network before the vault logs it.
- It waits up to 15 minutes (`DIAG_WAIT_SECONDS`, default 900), polling every 30
  seconds (`DIAG_POLL_SECONDS`) and sending the event again every 5 minutes
  (`DIAG_RESEND_SECONDS`). It fails the run if no row arrives. The step line says
  how long the first row took.
- The query goes through `az rest` to the Log Analytics API, so no Azure CLI
  extension is needed.

It worked when the step line reads `STEP 5b diagnostics: PASS` and says how many
rows it saw.

## Certificate rotation test

[rotation.py](rotation.py) rehearses a certificate rotation (KV-REQ-009). It passed
in Azure on 25 December 2026: see [the evidence](evidence-2026-12-25-rotation.md).

`run.sh` does not call it. That test's vault takes no traffic from outside its
network, so nothing on your machine could read a certificate from it. This one
makes a separate group and vault, and leaves the first vault's settings alone.

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
python3 infra/tests/azure/key-vault/rotation.py "<subscription name or ID>"
```

Sign in as yourself, as Owner of the test subscription. The script gives you two
data roles, on its own vault only.

1. It creates a self-signed certificate with an owner and a rotation interval, and
   serves TLS with it from your machine.
2. It creates a second version and checks that the consumer still works.
3. It reloads the consumer and checks that clients get the new version.
4. It disables the old version and checks that the vault refuses it, and that the
   consumer still works.
5. It deletes the group. The vault stays soft-deleted for 7 days, at no cost.

It worked when it prints six `PASS` lines and `RESULT: PASS`. If it prints a
warning that the group may still exist, delete `rg-aactest-kvrot-test-<code>-<suffix>`
by hand.

**Cost:** about 3 US dollars, or 6 if Azure bills both versions. Azure
[charges 3 US dollars for each certificate renewal](https://azure.microsoft.com/en-us/pricing/details/key-vault/)
(read 26 December 2026). The page does not say whether a second version made on
request counts as one. If it does not, the run costs less than one US cent.

**Limits.** The vault accepts traffic from any network while the test runs, and
only its data roles protect it. It holds nothing but the test certificate. The
consumer is a small local server, so this does not show how an Azure service picks
up a new version. It does not test automatic renewal, a certificate authority, or
rotating a secret or a key.

## What is not checked

[as-built.yaml](as-built.yaml) checks KV-STD-002, 003, 004, 005, 007, 008 and
009, and gives a reason for each requirement it does not check. The main gaps
are alerts (KV-STD-006), Defender for Key Vault (010) and DNS
resolution from a client.
