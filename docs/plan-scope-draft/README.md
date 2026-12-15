# Plan scope draft for the Azure test kits

Status: DRAFT. Nothing here is approved. `approved_by` is empty and must be set by the owner.

The Azure test kits run through `infra/tests/azure/run.sh`. Before each step, `scripts/plan_guard.py` reads a private scope file and holds the run unless it matches. This folder holds a starting point for that file. It does not clear the guard, and it cannot.

## Why the committed file cannot work as it is

The guard refuses the draft on purpose. Four things in it are only known at run time:

- It must be outside the repository (`AAC_PLAN_SCOPE` is a private absolute path).
- `revision` must equal `git rev-parse HEAD` of a clean checkout.
- `expires` must be a Unix time less than 24 hours ahead.
- Every target ID holds the real subscription ID, and the workspace name is made new on each run.

The draft also has an extra `_owner_todo` key, and the guard refuses any scope with a key it does not know. So the draft stays held until you remove that key.

The SHA-256 of `scope-draft.json` is `1e44c96bbd638e001ecc0f1c1e738fb3f1b1eff616530812f085b656d4f3e8e9`. It lets you check you read the committed draft. It is not `AAC_PLAN_SCOPE_SHA256`. The digest you set must be the digest of your finished private file.

## What to read

1. `scripts/plan_guard.py`, the top docstring and `authority()`.
2. `docs/architecture/dependency-inventory.md`, "To prepare a scope file". It explains accepted gaps. Accepting a gap lets unverified code run on your machine. That choice is yours.
3. `scope-draft.json` here, for the field names and the lifecycle each kit needs.

## What the draft pins

| Rule | Where it is pinned |
| --- | --- |
| Test subscription only | `subscription_sha256` (a digest, never the ID). The guard also checks `az account show`. |
| East US only | `TEST_LOCATION` in `infra/tests/azure/config.sh`. The guard has no region field. |
| Group name `rg-aactest-<x>-<short>-eus-001` | `group`, and every target ID must sit inside that group. |
| Tags `cost_centre`, `owner`, `environment`, `data_classification` | The kit's tfvars file and the policy checks. The guard has no tag field. |
| US$20 total | Written in `change`. Nothing enforces it. Check `PRICING.md` and your bill. |
| Destroy and verify | `operations` holds `destroy`, `group-cleanup` and `delete-group`. The kit checks the group is empty and deletes it. |

## Kits for the three issues

| Issue | Kit | Group | Extra `operations` |
| --- | --- | --- | --- |
| 43, 59 | `log-analytics-workspace` | `rg-aactest-lawkit-test-eus-001` | `unlock`, `delete-probe` (draft is for this kit) |
| 41 | `virtual-network` | `rg-aactest-network-test-eus-001` | none |
| 41 | `container-registry` | `rg-aactest-acr-test-eus-001` | `delete-registry` in place of `destroy`; `acr-private-endpoint` only with `AAC_ACR_PRIVATE_ENDPOINT=1` |
| 41 | `key-vault` | `rg-aactest-kv-test-eus-001` | `unlock`, `delete-probe` |
| 41 | `postgresql-flexible-server` | `rg-aactest-postgresql-test-eus-001` | none |

Each kit needs its own scope file. Copy the draft, change `service`, `group`, `operations`, `targets`, `temporary_ids` and `drift_address`. Take the addresses and IDs from the kit's own saved plan. Issue 59 also needs the run for issue 42, which has no kit in this folder yet.

## How to approve

1. Review the draft and the points under "Open points" below.
2. Make the template from a clean checkout:
   `python3 scripts/plan_scope_template.py <kit> > /private/path/scope.json`
3. Copy the field values you accept from the draft into that file. Fill the blanks. Type `approved_by` yourself. Set `expires`. Delete `review_these` and `_owner_todo`.
4. `export AAC_PLAN_SCOPE=/private/path/scope.json` and `export AAC_PLAN_SCOPE_SHA256=$(shasum -a 256 "$AAC_PLAN_SCOPE" | cut -d' ' -f1)`
5. Run the kit. The guard allows only what the file names.

Never commit the finished file. It holds the subscription ID.

## Open points

- The Log Analytics kit makes a new workspace name each run (`law_new_name` in its `service.sh`), but the guard compares the plan with the exact name in the scope. A scope written before the run cannot match, as far as the code shows. The kit needs a way to fix the name for a reviewed run. That change is not in this draft.
- `PRICING.md` says PostgreSQL provisioning is restricted in East US for the test subscription. "East US only" may make that kit impossible. Your call.
- Nothing enforces the US$20 limit. Total the five kits' per-run prices in `PRICING.md` before you approve.
