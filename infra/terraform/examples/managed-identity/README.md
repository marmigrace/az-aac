# Single-service managed identity root

Calls only the
[managed identity module](../../modules/security/managed-identity/README.md).
Supply every required variable at runtime. Configure an approved remote backend
before any deployment, and never commit state, plans or real IDs.

> **Warning: some changes lose access.** Changing `name`, `resource_group_name`
> or `location` replaces the identity. The new identity has a new principal ID
> and gets none of the old role assignments or federated credentials back.
> Deleting an identity cannot be undone. Read the
> [module README](../../modules/security/managed-identity/README.md#changes-that-lose-data)
> before you change an identity that a workload uses.

Outputs: `id`, `name`, `principal_id`, `client_id` and `tenant_id`.

## Before you run it

These must already exist:

- a resource group, in the subscription you name;
- your values for the name, the region and the four required tags
  (`cost_centre`, `owner`, `environment` and `data_classification`).

The region is your input. There is no default.

## Defaults to check

| Variable | Default | Check |
| --- | --- | --- |
| `federated_credentials` | None | Each needs a name, an issuer and an exact subject. At most 20. They are created one at a time |
| `lock` | `CanNotDelete` | `null` only for a throwaway test identity |

This root creates no role assignments, hosts, alerts, budgets or policy
assignments. Whoever owns the identity assigns roles at the narrowest scope
(MI-STD-002).

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure. They worked when every run
passes. The [Azure test kit](../../../tests/azure/managed-identity/README.md)
passed for this root on 11 December 2026
([evidence](../../../tests/azure/managed-identity/evidence-2026-12-11.md)).
