# Plan scope draft for the Azure test kits

Status: DRAFT. Nothing here is approved. `approved_by` is empty and must be set by the owner.

The Azure test kits run through `infra/tests/azure/run.sh`. Before each step, `scripts/plan_guard.py` reads a private scope file and holds the run unless it matches. This folder holds a starting point for that file. It does not clear the guard, and it cannot.

## Why the committed file cannot work as it is

The guard refuses the draft on purpose. Four things in it are only known at run time:

- It must be outside the repository (`AAC_PLAN_SCOPE` is a private absolute path).
- `revision` must equal `git rev-parse HEAD` of a clean checkout.
- `expires` must be a Unix time less than 24 hours ahead.
- Every target ID holds the real subscription ID.

The draft also has an extra `_owner_todo` key, and the guard refuses any scope with a key it does not know. So the draft stays held until you remove that key.

The SHA-256 of `scope-draft.json` is `4bc65f5d97946fd58815b7aaac534306549fef3da7602ff47d4c0f2049f46f1b`. It lets you check you read the committed draft. It is not `AAC_PLAN_SCOPE_SHA256`. The digest you set must be the digest of your finished private file.

## What to read

1. `scripts/plan_guard.py`, the top docstring and `authority()`.
2. `docs/architecture/dependency-inventory.md`, "To prepare a scope file". It explains accepted gaps. Accepting a gap lets unverified code run on your machine. That choice is yours.
3. `scope-draft.json` here, for the field names and the lifecycle each kit needs.

## What the draft pins

The guard has no field for region, tags or budget. Read this table as a checklist, not as enforcement.

| Rule | How it is set |
| --- | --- |
| Test subscription only | `subscription_sha256` (a digest, never the ID). The guard also checks `az account show`. |
| East US | A default, not a lock. `config.sh` has `TEST_LOCATION=${TEST_LOCATION:-eastus}`, so an environment variable overrides it. The scope carries the region only as the `eus` code in the group and workspace names, which every target ID must match. Run `echo $TEST_LOCATION` before the run. |
| Group name `rg-aactest-<x>-<short>-eus-001` | `group`, and every target ID must sit inside that group. |
| Fixed workspace name | Export `AAC_WORKSPACE_NAME=log-aactest-lawkit-test-eus-001` ([PR 421](https://github.com/marmigrace/az-aac/pull/421)) and use the same name in the scope. Use a new name for each run, because a deleted workspace keeps its name for 14 days. The draft uses the example name. |
| Tags `cost_centre`, `owner`, `environment`, `data_classification` | The kit's tfvars file and the policy checks. |
| Budget | Not enforced. Issue 41 says each kit's run stays within US$20. The draft `change` uses that per-run limit. If you want US$20 for all runs together, edit `change` and add up the per-run prices in `infra/tests/azure/PRICING.md`. Your choice, and it is the text you sign. |
| Destroy and verify | `operations` holds `destroy`, `group-cleanup` and `delete-group`. The kit checks the group is empty and deletes it. |

## Kits for the three issues

| Issue | Kit | Group | Extra `operations` |
| --- | --- | --- | --- |
| 43, 59 | `log-analytics-workspace` | `rg-aactest-lawkit-test-eus-001` | `unlock`, `delete-probe` (draft is for this kit) |
| 41 | `virtual-network` | `rg-aactest-network-test-eus-001` | none |
| 41 | `container-registry` | `rg-aactest-acr-test-eus-001` | `delete-registry` in place of `destroy`; `acr-private-endpoint` only with `AAC_ACR_PRIVATE_ENDPOINT=1` |
| 41 | `key-vault` | `rg-aactest-kv-test-eus-001` | `unlock`, `delete-probe` |
| 41 | `postgresql-flexible-server` | `rg-aactest-postgresql-test-eus-001` | `unlock`, `delete-probe`. The kit now sets the delete lock and the guard lists PostgreSQL in `LOCKED`. The lock must protect the server (`azurerm_postgresql_flexible_server`), and `drift_address` stays the `require_secure_transport` configuration. Export `AAC_PG_SERVER_NAME` and use the same name in the scope. **Do not run it yet:** see the [known faults](../../infra/tests/azure/postgresql-flexible-server/README.md#known-faults). No real unlock plan has been tested ([details](../../infra/tests/azure/postgresql-flexible-server/README.md#diagnostics)) |

Each kit needs its own scope file. Copy the draft, change `service`, `group`, `operations`, `targets`, `temporary_ids` and `drift_address`. Take the addresses and IDs from the kit's own saved plan. Issue 42 is closed. Its diagnostics proof runs in the existing `key-vault` kit, so issue 59 needs no extra kit beyond issue 43's.

## How to approve

1. Review the draft and the open points below.
2. Set the evidence variables the run will use, or the digest differs. `AAC_PLAN_EVIDENCE` is the absolute path of your dependency review file. Add `AAC_PLAN_ARCHIVES` if you supply module archives. Both must be outside the repository.
3. For the Log Analytics kit, export `AAC_WORKSPACE_NAME=log-aactest-lawkit-test-eus-001` (after PR 421 merges) and keep `TEST_LOCATION` at `eastus`.
4. Make the template from a clean checkout:
   `python3 scripts/plan_scope_template.py <kit> > /private/path/scope.json`
   Exit 2 means the kit's providers still hold it. Read what it prints.
5. Read each group under `review_these`. For each group you accept, run `python3 scripts/plan_scope_template.py <kit> --accept <group> ...`, naming every group in one run. Paste the list it prints into `accepted_gaps`. The guard needs `accepted_gaps` to equal the report's gaps, name for name. If you accept none and gaps remain, the run stays held.
6. Copy the values you accept from the draft into that file. Fill the blanks, including `revision` (the clean HEAD), `subscription_sha256` and `inventory_sha256` (the template sets it). Type `approved_by` yourself. Set `expires` to a Unix time within 24 hours. Delete `review_these` and `_owner_todo`.
7. `export AAC_PLAN_SCOPE=/private/path/scope.json` and `export AAC_PLAN_SCOPE_SHA256=$(shasum -a 256 "$AAC_PLAN_SCOPE" | cut -d' ' -f1)`
8. Run the kit. After any change to the checkout or the evidence files, make a new template and a new digest.

Never commit the finished file. It holds the subscription ID.

## Open points

- PostgreSQL: `infra/tests/azure/PRICING.md` says provisioning is restricted in East US for the test subscription, so the PostgreSQL kit needs a different region. It cannot run under an East US scope. You must choose another region for that kit and change the region code in its group and names.
- Nothing enforces the budget. See the table above.
