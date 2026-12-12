# Live test plan: Azure Foundation, hub-spoke network slice

Status: **NOT RUN**. Running it needs the repository owner's authorisation and
budget. Nothing in this repository runs it automatically.

This test checks the composed design with the overlay's values, which the
capability test kit does not. It reuses the
[hub-spoke platform kit](../../infra/tests/azure/hub-spoke-platform/README.md).
Read that kit first. This plan lists only what differs.

## What would change from the kit run

- The kit's fixed values are replaced by the overlay's
  `generated/terraform.tfvars.json`. For `overlay/synthetic` that means the
  three `/24` documentation ranges, the overlay's names and the overlay's tags.

- The resource group comes from `setup-groups.sh`, as for the kit. The overlay's
  `resource_group` values must name that group, so a real run uses an overlay
  copy with the test group's name. That copy is not committed.

**The kit cannot do this yet.** Its `service.sh` passes the hub and spokes as
fixed `-var` values, its checks use its own network names, and its plan check
expects subnets, which the synthetic inputs do not define. A kit change under
`infra/tests/azure/hub-spoke-platform/` comes first. It needs its own issue and
the owner's approval, because it changes `infra/`.

## Region, resources and cost

- Region: the operator's `TEST_LOCATION`. The 11 December 2026 kit run used
  East US.
- Resources: the networks and peerings in the generated inputs, plus the kit's
  network security group. For `overlay/synthetic` that is three virtual
  networks and four peerings. None has a SKU or an hourly charge.
- Expected cost: the kit's estimate is AUD 0.00, because Azure charges a peering
  for data that crosses it and the test sends none. The estimate is from
  resource types, not a bill. Check current prices before the run.

## Permissions

The test identity's existing roles from the
[Azure tests README](../../infra/tests/azure/README.md#one-time-setup):
Contributor on the kit's test group, and the custom group reader role, which
can read resource group names and tags across the subscription. This plan adds
no role.

## Steps and how to tell each worked

1. Run `python3 scripts/check_overlay.py overlay/<copy> --write`. It prints VALID.
2. After the kit change, run `run.sh hub-spoke-platform` with the generated
   variables file. It worked when the run ends `RESULT: PASS` and
   `az group exists` prints `false`.
3. Run `python3 scripts/release_manifest.py architecture/releases/azure-foundation.yaml --write`
   and record the run as new evidence under the kit folder.

## Abort and rollback

- Stop at step 2's plan if it adds anything other than the virtual networks,
  subnets and peerings in the generated inputs (for `overlay/synthetic`, three
  networks and four peerings, with no subnets), or changes or destroys
  anything. The kit refuses to apply if OPA or Checkov reports a problem.
- Rollback is the kit's own destroy and group delete (steps 8c and 8d). Check
  with `az group exists`, which must print `false`.
- Nothing here holds data, so a failed run loses nothing.

## Approval needed

- Owner authorisation for one run, with the subscription and budget named
  outside this repository.
- The test subscription and tenant IDs are never recorded here.
