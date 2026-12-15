# Hub-spoke platform test

By default this test builds the
[reference landing zone](../../../terraform/environments/reference-landing-zone/README.md):
one hub network, two spoke networks, and a peering in each direction for each
spoke. It reads the peerings back, changes one by hand, fixes it, and removes
everything.

## What this deletes

- All test networks, subnets and peerings. The default creates three networks, three subnets and four peerings.
- The network security group that `prerequisites.sh` makes for the subnets.
- Without `--keep-group`, the whole group
  `rg-aactest-hubspoke-test-<code>-<suffix>`. Deleting the group also removes the
  role assignments on it, so run `setup-groups.sh` again before the next run.

## Inputs and command

Set up once as the [Azure tests README](../README.md#one-time-setup) says. Run
`setup-groups.sh` again if you ran it before this kit existed: it makes the kit's
group. The fixed values are in
[hub-spoke-platform.tfvars.json](hub-spoke-platform.tfvars.json) (the four
required tags). The kit sets the rest:

- `location`: `TEST_LOCATION` in `config.sh`.
- One hub and two spokes in the one group. The ranges are `192.0.2.0/26`,
  `192.0.2.64/26` and `192.0.2.128/26`, from the documentation range
  `192.0.2.0/24`. Each network has one `/27` subnet with the shared security group.

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh hub-spoke-platform "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory>
```

Add `--keep-group` to empty the group but keep it.

It worked when it ends `RESULT: PASS` and step 8d shows the group is gone. Check
with `az group exists --name rg-aactest-hubspoke-test-<code>-<suffix>`, which
must print `false`. Step 6 prints `SKIP`, because the root creates no lock. Step 7
allows forwarded traffic on one hub peering by hand. If Azure refuses or keeps
the old value, step 7 fails and says the change did not take.

## Check generated inputs offline

Run this from the repository root with Bash, jq and pytest installed.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider infra/tests/azure/hub-spoke-platform/test_inputs.py
```

The tests use the generated synthetic overlay and simulated plan JSON. They
do not run Terraform or contact Azure. After sourcing `service.sh`, call
`svc_vars "$file"` with an absolute `*.tfvars.json` path for the selected region.
Then `svc_check_overlay_plan "$plan"` checks the names and types in Terraform
plan JSON. It expects only creates, including subnets only when supplied.
The first spoke in key order supplies the drift target.

For an authorised run, `HUB_SPOKE_TFVARS` selects the file before setup.
The shared guards require the kit group, at least one subnet, only the kit network security group on each subnet, no route table and
`spoke1` as the first spoke key. The synthetic example spans groups and
has no subnets. Keep it offline.

## What it builds and costs

Three virtual networks, three subnets, one network security group and four
peerings. None has a SKU or an hourly charge. Azure charges for data that crosses a
peering, and the test sends none. The test deploys no firewall, gateway, DDoS plan,
virtual machine, route table or flow log. Check current prices before you rely on
the cost being nil. The recorded cost of each run is in
[evidence](#evidence-from-runs).

## What it checks

- Step 3 runs the repository's Checkov checks (`CKV_AAC_*`) and OPA policy on the
  plan, and refuses to apply if either reports a problem.
- Step 5 reads the hub's peerings back with [as-built.yaml](as-built.yaml)
  (HUB-STD-002, 007 and 008). It also reads every peering on the hub and on each
  spoke, because the as-built check reads the hub only.
- Step 7 is the drift check. It allows forwarded traffic on one hub peering. The
  plan and the as-built check must both notice (HUB-STD-007). The run then applies
  the plan to put it back and checks the plan is clean.

## What is not checked

[as-built.yaml](as-built.yaml) gives a reason for each requirement it does not
check. The main gaps are address plans, deny rules, routes, DNS, a firewall or
gateway, alerts, diagnostics and any traffic test. The test builds one hub in one
region, so one hub per region (HUB-STD-013) is not tested.

## Evidence from runs

Each run that earns a proof record keeps its evidence beside this file:
[11 December 2026](evidence-2026-12-11.md), which holds the drift check and the cost.
