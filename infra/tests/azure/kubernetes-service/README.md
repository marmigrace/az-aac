# Kubernetes Service test

This test builds the
[Kubernetes Service example](../../../terraform/examples/kubernetes-service/README.md),
reads it back, asks for a local administrator credential, turns automatic
upgrades off by hand, fixes it, and removes it. It passed against Azure on 11 December 2026 in East US. See the
[evidence](evidence-2026-12-11.md).

## What this deletes

- The run deletes the cluster, its node pools and the virtual network. The
  cluster runs no workload and holds no data.
- Azure makes a second group for the nodes,
  `MC_rg-aacaks-test-<code>-<suffix>_aks-aac-test-<code>-<suffix>_<location>`,
  and removes it with the cluster.
- The test never deletes that group itself. It refuses to start if the group
  exists, and fails if the group remains.
- Without `--keep-group`, it also deletes `rg-aacaks-test-<code>-<suffix>`.
- A run does not start while that group holds a resource.

## Before the first run

1. Run `setup-groups.sh` as the
   [Azure tests README](../README.md#one-time-setup) says, even if you ran it
   before. It makes the AKS test group, the cluster's identity
   `CLUSTER_IDENTITY` from [config.sh](../config.sh) and the role
   [`AAC test group reader`](../README.md#what-the-identity-can-see).
2. Check you have 10 spare regional vCPUs and 10 spare Standard DASv4 family
   vCPUs in the region, and that `Standard_D2as_v4` is offered in zones 1, 2
   and 3. The test does not check either. The passing run did, by hand.
3. Run it as an identity that can read resource groups across the subscription.
   Without that, it refuses to start, because it could not confirm that the node
   group has gone.

The GitHub workflow identity meets step 3 once `setup-groups.sh` has given it
that role. Until then its AKS job stops before it builds anything.

## Command

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh kubernetes-service "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory> --keep-group
```

The fixed values are in
[kubernetes-service.tfvars.json](kubernetes-service.tfvars.json). The names are
too long for some regions. The script stops if the node group name would pass
80 characters.

It worked when it ends `RESULT: PASS`, with `STEP 8d empty-group: PASS` and
`STEP 8e node-group: PASS`. If the run fails, read the step lines and then
[clear what is left](../README.md#a-run-was-cancelled). That deletes the
cluster. Confirm the node group has gone:

```sh
az group exists --name <node group name>
```

It prints `false`.

The work directory holds Terraform state with cluster details. Delete it when
you have finished.

## What it builds and costs

| Resource | Size or tier | Number |
| --- | --- | --- |
| AKS cluster, private | Standard tier | 1 |
| System pool nodes | `Standard_D2as_v4` (2 vCPU, 8 GiB) | 3 |
| User pool nodes | `Standard_D2as_v4` | 2 |
| Node OS disks | Azure's default for that size | 5 |
| Load balancer and public IP for outbound traffic | Standard | 1 of each |
| Private endpoint and private DNS zone for the API server | Made by AKS | 1 of each |
| Virtual network | | 1 |

Check current prices. A run takes about the time to create, change and delete a
cluster. The passing run took 32 minutes 50 seconds.

## Choices made for the test only

- **Outbound through a load balancer**, not through a firewall. This is the
  cheapest path. It is not the egress design the pattern describes.
- **No node can be added.** Five nodes use all 10 vCPUs, so an upgrade has no
  room for its extra node. If Azure starts an automatic upgrade during a run,
  expect that upgrade to fail.
- **The administrator group is a placeholder ID**, so no person can
  administer the cluster. Azure accepted it in the passing run.

## Diagnostics step

Step 5b proves the cluster's admin audit log reaches the shared workspace
(AKS-STD-006). The example calls the diagnostic-setting module with
`log_categories = ["kube-audit-admin"]` and `log_analytics_destination_type = "Dedicated"`,
so rows go to the `AKSAuditAdmin` table. The step then queries the workspace for
rows for this cluster.

- The kit makes no event. The cluster is private and local accounts are off, so
  nothing from the test machine reaches the API server. `kube-audit-admin` leaves
  out `get` and `list` requests, and the cluster's own controllers write to the API
  server, so the step waits for any row. It waits up to 15 minutes
  (`DIAG_WAIT_SECONDS`, default 900), polling every 30 seconds (`DIAG_POLL_SECONDS`),
  and fails the run if no row arrives. The step line says how long the first row
  took.
- The kit needs the shared workspace from
  [setup-groups.sh](../README.md#shared-observability-sink). Step 1 fails if it
  cannot read it.
- The cluster costs about US$0.60 an hour while it exists, so the wait adds to the
  cost of a run.
- See the [diagnostics evidence](evidence-2026-12-12-diagnostics.md).

## What is not checked

[as-built.yaml](as-built.yaml) checks AKS-STD-001, 002, 003, 004, 005, 008 and
009. Step 5b covers diagnostic logs (006). It does not check Pod Security Standards (007),
workload identity in use (010) or Defender for Containers (011). Nothing reaches
the API server or runs a pod.
