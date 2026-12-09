# Virtual Network test

This test builds the
[Virtual Network example](../../../terraform/examples/virtual-network/README.md),
reads it back, turns default outbound access on by hand, fixes it, and removes it.

## What this deletes

- The virtual network, its one subnet and its network security group.
- Without `--keep-group`, the whole group `rg-aactest-network-test-<code>-<suffix>`.

## Inputs and command

Set up once as the [Azure tests README](../README.md#one-time-setup) says. The
variables are in [virtual-network.tfvars.json](../virtual-network.tfvars.json),
which the workflow also reads: one `/24` documentation address space and one `/27`
subnet.

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh virtual-network "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory> --keep-group
```

It worked when it ends `RESULT: PASS`. Step 6 prints `SKIP`, because the example
creates no lock. Step 7 changes the subnet to default outbound access on. If Azure
refuses or keeps the old value, step 7 fails and says the change did not take.

## What it builds and costs

A virtual network, a subnet and a network security group. None has a SKU. The test
deploys no flow log, NAT gateway, firewall or DDoS plan. Check current prices
before you rely on the cost being nil.

## What is not checked

Steps 5 and 7 also read every subnet, because the as-built check can only ask
whether one subnet has a security group and default outbound access off.

[as-built.yaml](as-built.yaml) checks VNET-STD-002, 003 and 005, and gives a reason
for each requirement it does not check. The main gaps are address overlap, flow
logs, routes through a firewall and every path test. No hand change to the security
group or tags is tried.
