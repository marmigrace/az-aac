# Managed identity test

This test builds the
[managed identity example](../../../terraform/examples/managed-identity/README.md),
reads it back, tries to delete the locked identity, changes the owner tag by
hand, fixes it, and removes it. On 11 December 2026 the kit passed steps 1 to 8
([evidence](evidence-2026-12-11.md)), verifying the step 6 lock
refusal, step 7 tag drift detection and [as-built.yaml](as-built.yaml) reads.
A separate CLI check on 15 December 2026 showed the lock refuses a single
federated credential delete with `ScopeLocked`
([evidence](evidence-2026-12-15.md)). Workload token exchange remains untested.

## What this deletes, and what stays

**Deleting an identity cannot be undone.** A new identity with the same name has
a new principal ID. The test identity holds no role assignment and no host uses
it, so nothing depends on it.

- The run deletes the identity, its lock and its two federated credentials. The
  test creates no role assignment, host or secret.
- Without `--keep-group`, it also deletes the group
  `rg-aactest-mi-test-<code>-<suffix>`.
- Microsoft says the service principal of a deleted identity is soft deleted for
  30 days and cannot be restored. The identity name is free again at once.
- A run does not start while the group holds a resource.

## Inputs and command

Set up once as the [Azure tests README](../README.md#one-time-setup) says. Run
`setup-groups.sh` again if you ran it before this kit existed: it gives the
identity the lock role on the managed identity group. The fixed values are in
[managed-identity.tfvars.json](managed-identity.tfvars.json). The identity name
is `id-aactest-mi-test-<code>-<suffix>`, built from `config.sh`.

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh managed-identity "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory> --keep-group
```

It worked when it ends `RESULT: PASS` and step 8d shows the group is empty. If
the run fails, read the step lines and then
[clear what is left](../README.md#a-run-was-cancelled).

## What it builds and costs

One user-assigned identity with four tags, a `CanNotDelete` lock and two
federated credentials. It costs nothing: Microsoft Learn says a managed identity
has [no extra cost](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview).
Check that teardown passed.

## What the steps prove

| Step | What it shows when it passes |
| --- | --- |
| 5 | The identity has the four tags, the lock is `CanNotDelete` on the identity itself, and each credential has the issuer, audience and subject in the tfvars file. The identity is in the region asked for |
| 6 | `az identity delete` is refused with `ScopeLocked`, and the identity is still readable |
| 7 | A hand change to the owner tag shows in `terraform plan` and fails MI-STD-019. The fix and a clean plan follow |

## What is not checked

[as-built.yaml](as-built.yaml) gives a reason for each requirement it does not
check. The main gaps are:

- The test cannot exchange a token from an outside issuer, so it proves no
  refusal of another subject (MI-STD-006).
- The test assigns no role and no host, so it proves nothing about role scope,
  the assign right or secrets (MI-STD-002, 003, 004).
- It deploys no alert and no sign-in log setting (MI-STD-011 to 013).
- Step 6 does not try a credential delete. A separate CLI check showed the lock
  refuses one (see the evidence of 15 December 2026).
- The credentials are created in order by the module. The test shows they exist,
  not that Azure would have refused concurrent creates.
