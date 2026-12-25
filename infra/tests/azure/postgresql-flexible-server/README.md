# PostgreSQL test

This test builds the
[PostgreSQL example](../../../terraform/examples/postgresql-flexible-server/README.md),
reads it back, changes one server setting by hand, fixes it, and removes it.

**Run status.** On 11 December 2026 the kit passed steps 1 to 8 in `australiaeast`
under the current region-code names ([11 December evidence](evidence-2026-12-11.md)),
after earlier failed runs (including two East US attempts where PostgreSQL
provisioning was restricted on the test subscription). On 12 December 2026 a
separate [diagnostics run](evidence-2026-12-12-diagnostics.md) applied a
diagnostic setting, with no database log row observed during
the 923-second check. On 25 December 2026 Azure refused to delete a locked server
in a [test run by hand](evidence-2026-12-25-lock.md) (PG-STD-007). The kit now sets
that lock too, and wires the diagnostic setting with a restart event and a log
query (step 5b). That kit code has not yet run on real Azure. The kit makes no high availability,
and it does not exercise Defender, DNS resolution or a client connection. The
restore procedure was not run.

**Do not run this kit yet.** See the known faults.

## Known faults

An offline check on 26 December 2026 used the plan guard's own code and simulated
Azure answers. It found that a run cannot finish:

1. The guard refuses at its `prepare` check, before the server exists. The scope must
   hold the subnet, but the Azure resource list the guard compares it with leaves
   subnets out. The network and DNS zone stay behind.
2. If that is fixed and steps 5 and 5b pass, the guard refuses at its `before-proof`
   check, after the server exists. Azure names the private endpoint's network interface, so the scope cannot
   hold it. Automatic teardown stops, and **the server stays up, locked and billed**.

The kit also needs the shared Log Analytics workspace in the test region.

## What this deletes, and what stays

**Deleting a server also deletes all its backups, and Microsoft says they
cannot be recovered**
([backup and restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)).
The test server holds no data you need, but do not point this kit at a group
that holds a server you want to keep.

- The run deletes the server, its private endpoint, the DNS zone and the virtual
  network. The test creates no database and stores no data.
- Without `--keep-group`, it also deletes the group
  `rg-aactest-postgresql-test-<code>-<suffix>`.
- The kit sets a `CanNotDelete` lock on the server (PG-STD-007). Before the
  destroy, run.sh removes it with its own reviewed plan (`unlock.tfplan`), because a
  locked server cannot be destroyed. If a run is lost with the lock in place,
  `teardown.sh --remove-leftovers` removes the kit's lock first, then the server.
- A run does not start while the group holds a resource.

## Inputs and command

Set up once as the [Azure tests README](../README.md#one-time-setup) says. Run
`setup-groups.sh` again if you ran it before this kit existed: it makes the
PostgreSQL group. The fixed values are in
[postgresql-flexible-server.tfvars.json](postgresql-flexible-server.tfvars.json).

The server is Microsoft Entra only, so the kit makes no password. It makes the
signed-in identity the server's Microsoft Entra administrator:

- For a person, it reads your user from `az ad signed-in-user show`.
- For a service principal, it reads the principal from `az ad sp show`, which
  needs permission to read the directory.
- If the identity cannot read the directory, set `PG_ENTRA_ADMIN_OBJECT_ID` and
  `PG_ENTRA_ADMIN_NAME` before the run. Set `PG_ENTRA_ADMIN_TYPE` to `User` or
  `ServicePrincipal` unless it is a group. Keep these values out of the
  repository.
- The administrator name must be 63 characters or fewer. A guest user's sign-in
  name (with `#EXT#`) is often longer. In one real run, Azure stored a longer
  name cut short, so Terraform planned to replace the administrator and the drift
  step failed. The 63 figure is the length of the stored name seen in that plan.
  It is not checked against Microsoft Learn. The kit stops in step 1 and
  prints the variables to set when the name is longer. Set
  `PG_ENTRA_ADMIN_NAME`, `PG_ENTRA_ADMIN_OBJECT_ID` and `PG_ENTRA_ADMIN_TYPE` to
  a short managed identity or a group. It worked if step 1 passes.

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
infra/tests/azure/run.sh postgresql-flexible-server "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory> --keep-group
```

Each run makes a new server name, for example `pg-aac1a2b3c4d-test-001`,
because server names are unique across Azure.

It worked when it ends `RESULT: PASS` and step 8d shows the group is empty. If
the run fails, read the step lines and then
[clear what is left](../README.md#a-run-was-cancelled).

## What it builds and costs

One server on `GP_Standard_D2ds_v5` with 32 GiB of storage, no high
availability, public network access off, a private endpoint, and a virtual
network and private DNS zone for the endpoint. The test uses the address space
`198.51.100.0/24`.

**The test does not use Burstable.** The module accepts only General Purpose and
Memory Optimized sizes, because the standard (PG-STD-005) asks for zone-redundant
high availability, which Burstable lacks. `GP_Standard_D2ds_v5` is the smallest
General Purpose size the author knows of. Whether it is the smallest, and whether
the region offers it, is unverified. Check current prices, and that teardown
passed.

The kit sets no database role, so nothing can read or write data. It does not
connect to the server.

## What it checks

- Step 3 runs the repository's Checkov checks and OPA policy on the plan and
  refuses to apply if either reports a problem.
- Step 5 reads the server back with [as-built.yaml](as-built.yaml).
- Step 6 (`public-access-disabled`) reads the server's public network access
  with the CLI. It must read `Disabled`, or the step reports a finding for
  PG-STD-001. It then tries to list the firewall rules. Azure refuses that list
  on a server without public access ("Firewall rule operations are not
  supported for a server without public access enabled"), as a compliant server
  has. The step accepts that exact refusal only after it read `Disabled`, and
  then says the list was not proven empty. A list that works must be empty. Any
  other error fails the step. Step 5 reads the firewall rules through the REST
  API, so no rules is still checked there.
- Step 7 turns `require_secure_transport` off by hand. The plan and the as-built
  check must both notice (PG-STD-003). The run then applies the plan to put it
  back.

## Diagnostics

Step 5b sends `PostgreSQLLogs` to the shared workspace (resource-specific table
`PGSQLServerLogs`), waits for Ready, then restarts the server and waits for Ready
again. It polls `PGSQLServerLogs`, and `AzureDiagnostics` where `Category` is
`PostgreSQLLogs`, for rows from this server logged after the first restart was asked
for. The wait is `DIAG_WAIT_SECONDS` (default 1200 here). One more restart follows
after `DIAG_RESEND_SECONDS` (default 600): at most two, and none after the wait ends.
Each `az` restart or state read is cut off after `PG_AZ_TIMEOUT` seconds (default 600). The kit adds no client, no
database role and no firewall rule. Earlier idle runs wrote no row
([12 December](evidence-2026-12-12-diagnostics.md),
[15 December](evidence-2026-12-15-diagnostics.md)), so a FAIL here is a
possible result, not a kit fault. No evidence of a passing run exists yet.

A reviewed run needs a server name the plan scope can hold. Set `AAC_PG_SERVER_NAME`,
for example `pg-aactest-review1-test-001`, before you write the scope. Server names are
unique across Azure, so use a new word each time. Without it the kit makes a random
name and the plan guard refuses the plan.

The guard accepts a create plan where the only unknown input is the server's ID, on a
resource that refers straight to the server created in the same plan. A plan captured
from the test subscription on 26 December 2026 passes. It was never applied. A refused
plan stops the automatic teardown, so the group, network and DNS zone stay until you
run `teardown.sh`.

The scope's `temporary_ids` must hold the subnet and the private DNS zone. The guard
refuses an endpoint that uses any other.

Azure chooses the server's availability zone, so the guard ignores it when the create plan
left it empty. This applies to the repair and unlock plans, because the kit repairs its
hand change before it unlocks. No real repair or unlock plan has been tested. If the guard refuses one,
the server stays up, locked and billed. Remove it with `teardown.sh --remove-leftovers`.

If step 7 fails before it repairs the hand change, the unlock plan also holds that
change and the guard refuses it. The server then stays up, locked and billed. Remove
it with `teardown.sh --remove-leftovers`.

## What is not checked

[as-built.yaml](as-built.yaml) checks PG-STD-001, 002, 003, 004, 007, 008 and 010,
and gives a reason for each requirement it does not check. The gaps are
zone-redundant high availability (PG-STD-005), audit logs (006, because step 5b covers
server logs only and has not yet run), the major version's support window (009) and Defender (011).
It also does not check DNS resolution or a connection from a client.

The CLI commands, API paths and `as-built.yaml` reads ran in the
[11 December 2026 run](evidence-2026-12-11.md) in `australiaeast` under the
current names. They are the first thing to check if a new run fails.
