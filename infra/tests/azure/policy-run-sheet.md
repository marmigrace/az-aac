# Run sheet: Azure Policy on Key Vault and Event Hubs

Issue #108. The owner runs this by hand, with the Azure CLI only. It builds a right and a wrong resource for
each service, lets Azure evaluate the eight definitions on them, then removes everything. It takes about
30 to 45 minutes. Expected cost is under US$0.10 (Event Hubs Standard is billed per throughput unit hour).

No command here has been run as written. The same method worked for Key Vault on
[15 December 2026](key-vault/evidence-2026-12-15-policy.md), so Event Hubs is the part with no result yet.

## Why this does not use `run.sh`

`run.sh` needs a reviewed private plan scope before it creates anything
([how to prepare one](../../../docs/plan-scope-draft/README.md)). Read from the code, not tried in Azure:

- Key Vault: the kit makes a random vault name, so a scope written beforehand cannot match it.
- Event Hubs: the guard rejects values that are unknown at plan time, such as the ID of a new namespace.

So this sheet does not show that the kits' step 5c works. That stays open on #108, as do Container Registry,
Kubernetes Service and PostgreSQL.

## Before you start

- Sign in as yourself to the test subscription, not as the test identity. You need Owner there.
- `az`, `jq` and `openssl` are installed.
- `Microsoft.PolicyInsights`, `Microsoft.KeyVault` and `Microsoft.EventHub` are registered
  (`az provider show --namespace <name> --query registrationState -o tsv`).

Run every block in the same `bash` shell (type `bash` first), from the repository root on `main`.

## 1. Set up

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
az account show --query name -o tsv   # stop unless this is the test subscription

. infra/tests/azure/config.sh        # sets TEST_LOCATION
TOKEN=$(openssl rand -hex 4)
RG=rg-aactest-policyrun-test-eus-001
KV_OK=$(printf 'kv-%s-test-%s' "aac$TOKEN" 001)      # random names, built as the kits build them
KV_BAD=$(printf 'kv-%s-test-%s' "aac$TOKEN" 002)
EH_OK=$(printf 'evhns-%s-test-eus-%s' "aac$TOKEN" 001)
EH_BAD=$(printf 'evhns-%s-test-eus-%s' "aac$TOKEN" 002)
TAGS="cost_centre=test owner=test environment=test data_classification=public"
az group exists --name "$RG"          # must print false. If it prints true, stop
```

## 2. Build the right and wrong resources

The wrong ones are empty, hold no data and are deleted in step 5.

```sh
az group create --name "$RG" --location "$TEST_LOCATION" --tags $TAGS -o none

az keyvault create -g "$RG" -n "$KV_OK" --location "$TEST_LOCATION" --tags $TAGS --retention-days 7 \
  --public-network-access Disabled --enable-rbac-authorization true --enable-purge-protection true -o none
az keyvault create -g "$RG" -n "$KV_BAD" --location "$TEST_LOCATION" --retention-days 7 \
  --public-network-access Enabled --enable-rbac-authorization false -o none

az eventhubs namespace create -g "$RG" -n "$EH_OK" --location "$TEST_LOCATION" --sku Standard --tags $TAGS \
  --public-network-access Disabled --disable-local-auth true --minimum-tls-version 1.2 -o none
az eventhubs namespace network-rule-set update -g "$RG" --namespace-name "$EH_OK" \
  --public-network-access Disabled -o none
az eventhubs namespace create -g "$RG" -n "$EH_BAD" --location "$TEST_LOCATION" --sku Standard \
  --public-network-access Enabled --disable-local-auth false --minimum-tls-version 1.2 -o none
```

## 3. Define, assign and scan

The definitions are made at subscription scope and assigned to this group only.

```sh
SCOPE=$(az group show --name "$RG" --query id -o tsv)
NAMES=""
for file in infra/policy-as-code/azure-policy/{key-vault,event-hubs}/GR-*.json; do
  service=$(basename "$(dirname "$file")")
  name="aactest-hand-$service-$(basename "$file" | cut -d- -f1-2)-$TOKEN"
  NAMES="$NAMES $name"
  az policy definition create --name "$name" --mode "$(jq -r .properties.mode "$file")" \
    --rules "$(jq -c .properties.policyRule "$file")" \
    --params "$(jq -c '.properties.parameters // {}' "$file")" -o none &&
    az policy assignment create --name "$name" --policy "$name" --scope "$SCOPE" -o none &&
    echo "ok $name" || echo "FAILED $name"
done
az policy state trigger-scan --resource-group "$RG"   # waits, about 12 minutes on 15 December
```

You want eight `ok` lines. On any `FAILED`, go to step 5.

## 4. Read the result

```sh
az policy state list --resource-group "$RG" -o json |
  jq -r --arg t "$TOKEN" '.[] | select(.policyAssignmentName | endswith($t)) |
    [(.policyAssignmentName | rtrimstr("-" + $t)), (.resourceId | split("/providers/") | last), .complianceState] | @tsv' |
  sort
```

The output holds resource names and states, no IDs. Results can arrive 5 to 15 minutes after the scan, so read
again until two reads agree and all eight definitions appear.

It worked when:

- every row for a `001` resource (vault, namespace and its network rule set) is `Compliant`, and
- each definition has a `NonCompliant` row for its service's `002` resource.

Anything else is a finding. Post the rows on #108 either way, with the date and the minutes the scan took.

## 5. Clean up

Run this even if an earlier step failed.

```sh
for name in $NAMES; do
  az policy assignment delete --name "$name" --scope "$SCOPE"
  az policy definition delete --name "$name"
done
az group delete --name "$RG" --yes

az group exists --name "$RG"   # false
az policy definition list --query "[?ends_with(name, '-$TOKEN')].name" -o tsv   # no output
```

The two vaults stay soft-deleted for 7 days, which is expected and costs nothing. Leave them.
