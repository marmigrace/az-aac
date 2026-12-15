# Event Hubs test in a real subscription

This test builds the [Event Hubs example](../../../terraform/examples/event-hubs/README.md)
in a test subscription, reads it back, breaks one setting by hand, tries to
delete the locked namespace, and then deletes everything. One command does all of
it and checks each result: the [shared runner](../run.sh) with the service
`event-hubs`. The Azure test workflow runs it through [`run.sh`](../run.sh).

## What this deletes

- The test destroys the namespace, its delete lock, its one event hub and its
  private endpoint. Any event you sent is lost.
- Unless you use `--keep-group`, it then deletes the whole test resource group,
  including the network and DNS zone it made.
- Use a test subscription only. The scripts refuse to delete a group that lacks
  the tag `created-by=aac-event-hubs-test`.

## Run it all

You need Terraform, `az`, `jq`, `opa`, `rsync`, and the repository's `.venv` with
Checkov. `az` must be signed in, and the providers `Microsoft.EventHub`,
`Microsoft.Network` and `Microsoft.Authorization` must be registered.

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh event-hubs "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory outside the repository>
```

Run it from the repository root, with `bash` or directly. The arguments are the
region, a three-digit instance suffix such as `001`, the subscription you
expect to be signed in to, and the work directory. The suffix changes the
namespace name, which is global, so use another such as `002` if Azure says it is
taken. The subscription is never written to a file.

It refuses to start, and changes nothing, if `AZURE_CONFIG_DIR` is unset (your
default profile may be another subscription), the work directory is inside the
repository, the signed-in subscription does not match, or the resource group
already holds a resource. Clear leftovers as in
[A run was cancelled](#a-run-was-cancelled).

To use a pre-made resource group that you must keep, add `--keep-group` at the
end. The group must be called `rg-aactest-evh-test-<code>-<suffix>` and carry the tag
`created-by=aac-event-hubs-test`. The test then empties the group and leaves it.

### How to read the result

Each step prints one line, for example `STEP 6 lock-refuses-delete: PASS - ...`.

| Line | Meaning |
| --- | --- |
| `PASS` | The step did what the reference below says |
| `FAIL` | The test could not show it. The reason follows. Read the log named in the work directory |
| `FINDING` | The test ran and found a defect in the design, such as a lock that does not block what we say it blocks |

The exit code tells the same story: 0 all passed, 1 a step failed or the group
remains, 2 refused to start, 3 a finding and nothing else.

It worked when the last lines read `STEP 8d delete-group: PASS` (or
`empty-group` with `--keep-group`) and `RESULT: PASS`, and `evidence.md` is in the
work directory. `evidence.md` holds the date, the commit, each step's result and
the as-built output. It never holds a subscription ID or any GUID. If it would,
the script deletes it and fails.

### Teardown always runs

Once step 1 has made anything, teardown runs on a normal finish, on a failure,
and on Ctrl-C (INT), TERM or HUP. A second Ctrl-C is ignored while teardown runs,
so you cannot cut it short by accident. After a failure it skips the OPA proof
and just destroys. Teardown cannot run after a `kill -9` or a lost machine. See
[A run was cancelled](#a-run-was-cancelled). If the group is still there at the end,
the script prints a loud warning with the command to delete it, and exits 1.
Check the next day that Cost Management shows nothing left running (see
[Cost](#cost)).

Delete the work directory yourself when you have what you need. It holds the
state file, plans and logs, which contain real resource IDs. Do not copy them
into this repository.

## A run was cancelled

A cancelled or timed-out job, a `kill -9` or a lost machine can leave the
namespace, its private endpoint and its delete lock behind. Plain `teardown.sh`
refuses while a namespace or lock exists. Run the same arguments with
`--remove-leftovers`. It deletes each lock on an Event Hubs namespace, then each
namespace (and the events in it), then the private endpoints, links, zones and
networks. It prints each thing it removes. The subscription, tag and
allowed-type checks still apply, and the allowed types now include the Event
Hubs namespace.

A lock on the group itself, or on any resource that is not a namespace, is not
the kit's. If one exists, `teardown.sh` stops before it deletes anything and
names the lock. Ask the owner of the lock to remove it, then run it again.

Locally, for a group the kit created:

```sh
infra/tests/azure/teardown.sh event-hubs <location> <suffix> "<subscription name or ID>" --remove-leftovers
az group exists --name rg-aactest-evh-test-<code>-<suffix>
```

It worked when the second command prints `false`.

For the pre-made CI group, add `--keep-group`. The CI workflow runs this as a
backstop after the test, even when the job is cancelled. It worked when the
script ends `is empty and kept.` and exits 0. If anything is left, it prints
`az resource list -g <group>` to check by hand and exits 1.

The Terraform state of a lost run is gone with its work directory. Do not
destroy through Terraform after that. Use `--remove-leftovers`.

## What each step proves

| Step | Name | What it proves | It worked when |
| --- | --- | --- | --- |
| 1 | prerequisites | The network, subnet and private DNS zone exist, in a group the kit made and tagged | `prerequisites.sh` ends with `Prerequisites are ready.` and the subnet and zone IDs end as expected |
| 2 | plan | The example plans with nothing changed or destroyed | `init` succeeds and the plan reads `Plan: N to add, 0 to change, 0 to destroy.` |
| 3 | policy-checks | The real plan passes the policies. If it does not, nothing is applied | All four resource types are in the plan, OPA denies nothing, and Checkov fails 0 and passes more than 0 |
| 4 | apply | The saved plan applies as planned | `Apply complete!` has the same N, and the outputs show `id`, `name` and `event_hub_ids` |
| 5 | as-built | The built namespace matches the requirements, read back from Azure | `scripts/check_as_built.py` exits 0 |
| 6 | lock-refuses-delete | EH-STD-009 on real Azure: the lock refuses a delete by the CLI | The delete fails with `ScopeLocked`, the namespace remains and the lock is `CanNotDelete`. A successful delete is a FINDING |
| 7 | drift | A hand change (SAS keys on) is caught by plan and by the as-built check, then fixed | The plan exits 2, as-built fails EH-STD-004, the fix plan shows `1 to change, 0 to destroy`, then plan exits 0 and as-built exits 0 |
| 8a | destroy-plan-denied | EH-STD-011 stops a destroy plan | OPA exits 1 with exactly two `EH-STD-011` denials |
| 8b | approved-removal | The approval file lets it through | `approved.json` has two entries, each with `address`, `approved_by` (`test run`) and `change` (`disposable test`), and OPA exits 0 |
| 8c | destroy | Everything can be removed. Child resources inherit the namespace lock, and Terraform does not delete them after the lock, so the runner removes the lock first | `lock=null` applies, the saved destroy plan applies and `terraform state list` is empty |
| 8d | delete-group | Nothing is left behind | `teardown.sh` succeeds and `az group exists` prints `false`. With `--keep-group`, the group holds no resources |

In CI (`CI=true`) the scripts do not print the subscription name. Every log
tail they print has subscription paths and GUIDs replaced. `teardown.sh` also
replaces them in everything it prints itself, so a workflow can run it directly.
The replacement function is in [`../lib.sh`](../lib.sh). What differs for Event
Hubs is in [`service.sh`](service.sh).

`teardown.sh` refuses to delete anything unless the subscription matches, the
group has the tag `created-by=aac-event-hubs-test`, no namespace or lock remains,
and the group holds only a virtual network, private DNS zone, its link, private
endpoint and its network interface. It prints what it found.

A real run showed that Azure refuses `terraform destroy` with `ScopeLocked` while
the lock is there. That is expected, so the runner applies `lock=null` before it
destroys. A FINDING at 6 means the documents are wrong and the owner should correct
them.

If step 8c fails, `teardown.sh` still runs. It refuses while the namespace or its
lock remains and tells you. Clear them as in [A run was cancelled](#a-run-was-cancelled).

## Choices you make

| Choice | Value used here | Notes |
| --- | --- | --- |
| Test subscription | Your own | Both scripts take its name or ID and stop if the signed-in subscription differs |
| Azure profile | `AZURE_CONFIG_DIR`, set by you | Required. The scripts and Terraform use whichever profile your shell has signed in |
| Region | `TEST_LOCATION` in [config.sh](../config.sh) | Change it there only |
| Suffix | `001` | The namespace name is global. If Azure says it is taken, pick another suffix |
| Work directory | Outside this repository | Holds the copy of the code, the state file, the plans, the logs and `evidence.md` |

The test uses Event Hubs Standard, 1 throughput unit, and one event hub with 1
partition and 1 day of retention. Local Terraform state is a file in the work
directory, so keep it until the run has finished.

## Tests of the script

`infra/policy-as-code/opa/tests/test_event_hubs_run_script.py` runs the kit
against stub `az`, `terraform`, `opa`, `checkov` and `jq` commands. No Azure call
is made. Run it with `python -m pytest -q infra/policy-as-code`. It covers the
happy path, a policy denial, a failure after apply, Ctrl-C, the three refusals,
the lock removal before destroy, `--keep-group`, a TERM and HUP, `--remove-leftovers`
(including a lock on the group and a foreign resource type), a Ctrl-C while
`prerequisites.sh` runs, a failed resource list, a rerun after `kill -9`, and the
hiding of GUIDs. The stubs prove the script's logic,
not Azure's behaviour. Only a real run does that.

## Cost

Prices for `australiaeast` were read on 9 December 2026 from the Azure retail
prices API, the region used then. Prices differ by region, so read them again for
the region in [config.sh](../config.sh) before you rely on them.

| Item | Price (US$) |
| --- | --- |
| Event Hubs Standard throughput unit | 0.03 per hour |
| Private endpoint | 0.01 per hour |
| Private DNS zone | Up to 0.50 per month |
| Ingress | 0.028 per million events |

For three hours at 1 throughput unit, that is about US$0.12 for the namespace and
endpoint, plus a fraction of the DNS zone charge. The test sends no events. Expect
well under US$1. It is worth checking Cost Management the next day to confirm
nothing is left running.

## Diagnostics

This kit has no diagnostics step. Runtime audit logs need a Premium or Dedicated
namespace and a client that sends or receives data, which this kit does not have.
See the [diagnostics evidence](evidence-2026-12-12-diagnostics.md).

## Record the result

When the run is done, add a row to the Results table in the
[Azure tests README](../README.md#results). Say what was covered, and list what was
not, including the event hub's data path, diagnostic settings and alerts.
