# Run sheet: Azure Policy on five services

Issue #108. The owner runs this by hand, with the Azure CLI only. It builds a right and a wrong resource for
a service, lets Azure evaluate that service's definitions on them, then removes everything.

Do one part at a time, from step 1 to step 5. Each part uses the same group name, so finish one before the next.

| Part | `SERVICES` | Definitions | Expected time | Estimated cost |
| --- | --- | --- | --- | --- |
| A | `key-vault event-hubs` | 8 | 30 to 45 minutes | Under US$0.10 |
| B | `acr` | 3 | 25 to 40 minutes | About US$2. Premium is priced per day, however short the run |
| C | `postgresql` | 3 | 40 to 60 minutes | Under US$0.60 an hour for two servers |
| D | `aks` | 2 | 45 to 70 minutes | About US$0.50 an hour for two clusters, plus node disks |

Times and costs are estimates from [PRICING.md](PRICING.md) and the 15 December 2026 scan, not from a run of
this sheet. The Basic registry and the Burstable servers have no price recorded there, so part C uses the price of
the larger server the kit builds. Run step 5 as soon as you
have the result, because parts C and D cost money every hour.

No command here has been run as written. The same method worked for Key Vault on
[15 December 2026](key-vault/evidence-2026-12-15-policy.md). The other four services have no result yet.

## Why this does not use `run.sh`

`run.sh` needs a reviewed private plan scope before it creates anything
([how to prepare one](../../../docs/plan-scope-draft/README.md)). Read from the code, not tried in Azure:

- Key Vault: the kit makes a random vault name, so a scope written beforehand cannot match it.
- Event Hubs: the guard rejects values that are unknown at plan time, such as the ID of a new namespace.

The other kits need the same reviewed scope. So this sheet does not show that any kit's step 5c works, and its
resources are not built by the kits' Terraform. Both stay open on #108.

## Before you start

- Sign in as yourself to the test subscription, not as the test identity. You need Owner there.
- `az`, `jq` and `openssl` are installed.
- `Microsoft.PolicyInsights` and the part's own provider are registered
  (`az provider show --namespace <name> --query registrationState -o tsv`): `Microsoft.KeyVault` and
  `Microsoft.EventHub` (A), `Microsoft.ContainerRegistry` (B), `Microsoft.DBforPostgreSQL` (C),
  `Microsoft.ContainerService` (D).
- Part C: PostgreSQL is restricted in the default region on the test subscription. Use the region of the
  [11 December 2026 run](postgresql-flexible-server/evidence-2026-12-11.md), or another that lists
  `Standard_B1ms` in `az postgres flexible-server list-skus --location <region> -o table`.
- Part D: 8 spare vCPUs, both in the region and in the Standard DASv4 family
  (`az vm list-usage --location <region> -o table`).

Run every block in the same `bash` shell (type `bash` first), from the repository root on `main`.

## 1. Set up

```sh
SERVICES="<the part's value from the table>"
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
az account show --query name -o tsv   # stop unless this is the test subscription

# Part C only: export TEST_LOCATION=<region>
. infra/tests/azure/config.sh        # sets TEST_LOCATION, and TEST_REGION_CODE for the names
TOKEN=$(openssl rand -hex 4)
code=$TEST_REGION_CODE
RG="rg-aactest-policyrun-test-${code}-001"
TAGS="cost_centre=test owner=test environment=test data_classification=public"
az group exists --name "$RG"          # must print false. If it prints true, stop
```

Start a new shell for each part. `config.sh` loads once per shell, so a changed region is ignored.

## 2. Build the right and wrong resources

The wrong ones are empty, hold no data and are deleted in step 5. A name ending `001` is the right resource and
`002` is the wrong one. Make the group, then run your part's block only.

```sh
echo "$TOKEN"   # note it down. Step 5 needs it if this shell closes
az group create --name "$RG" --location "$TEST_LOCATION" --tags $TAGS aac_run="$TOKEN" -o none
```

### Part A: Key Vault and Event Hubs

```sh
KV_OK=$(printf 'kv-%s-test-%s' "aac$TOKEN" 001)      # random names, built as the kits build them
KV_BAD=$(printf 'kv-%s-test-%s' "aac$TOKEN" 002)
EH_OK=$(printf 'evhns-%s-test-%s-%s' "aac$TOKEN" "$code" 001)
EH_BAD=$(printf 'evhns-%s-test-%s-%s' "aac$TOKEN" "$code" 002)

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
az eventhubs namespace authorization-rule create -g "$RG" --namespace-name "$EH_BAD" --name extra \
  --rights Listen -o none
```

### Part B: Container Registry

Only Premium can turn public access off, so the right registry is Premium and the wrong one is Basic.

```sh
CR_OK=$(printf 'craac%stest%s' "$TOKEN" 001)
CR_BAD=$(printf 'craac%stest%s' "$TOKEN" 002)

az acr create -g "$RG" -n "$CR_OK" --location "$TEST_LOCATION" --sku Premium --tags $TAGS \
  --public-network-enabled false --admin-enabled false -o none
az acr create -g "$RG" -n "$CR_BAD" --location "$TEST_LOCATION" --sku Basic \
  --public-network-enabled true --admin-enabled true -o none
```

### Part C: PostgreSQL

Both servers use Microsoft Entra sign-in only, with you as administrator, so there is no password. The wrong
server's one firewall rule names an address reserved for documentation, so it lets nobody in.

```sh
PG_OK=$(printf 'psql-%s-test-%s-%s' "aac$TOKEN" "$code" 001)
PG_BAD=$(printf 'psql-%s-test-%s-%s' "aac$TOKEN" "$code" 002)
ADMIN_ID=$(az ad signed-in-user show --query id -o tsv)
ADMIN_NAME=$(az ad signed-in-user show --query userPrincipalName -o tsv)

pg_create() {   # name, public access, then any tags
  az postgres flexible-server create -g "$RG" -n "$1" --location "$TEST_LOCATION" --yes \
    --tier Burstable --sku-name Standard_B1ms --storage-size 32 --version 16 --public-access "$2" \
    --microsoft-entra-auth Enabled --password-auth Disabled --admin-type User \
    --admin-object-id "$ADMIN_ID" --admin-display-name "$ADMIN_NAME" "${@:3}" -o none
}
pg_change() {   # a new server can refuse a change with ServerIsBusy, so try for up to 10 minutes
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    "$@" && return
    sleep 60
  done
  echo "FAILED: go to step 5"
}
pg_create "$PG_OK" Disabled --tags $TAGS
pg_create "$PG_BAD" Enabled

# Azure CLI 2.86. In 2.94 the server is --server-name and the rule is --name.
pg_change az postgres flexible-server firewall-rule create -g "$RG" --name "$PG_BAD" --rule-name documentation \
  --start-ip-address 192.0.2.1 --end-ip-address 192.0.2.1 -o none
pg_change az postgres flexible-server parameter set -g "$RG" --server-name "$PG_BAD" \
  --name require_secure_transport --value OFF -o none
```

### Part D: Kubernetes Service

Each cluster has two nodes, the
[fewest Microsoft documents for a system pool](https://learn.microsoft.com/azure/aks/use-system-pools), and runs
nothing. The same page asks for 4 vCPUs a node. The 2 vCPU size here is the one the kit's own runs used. The wrong cluster has a public API server that accepts traffic from its
own nodes only. Azure keeps the nodes in two more groups, which go when the clusters go.

```sh
AKS_OK=$(printf 'aks-%s-test-%s-%s' "aac$TOKEN" "$code" 001)
AKS_BAD=$(printf 'aks-%s-test-%s-%s' "aac$TOKEN" "$code" 002)

aks_create() {   # name, then the settings that differ
  az aks create -g "$RG" -n "$1" --location "$TEST_LOCATION" --yes --tier free --no-ssh-key \
    --node-count 2 --node-vm-size Standard_D2as_v4 --node-resource-group "$RG-nodes-${1: -3}" "${@:2}" -o none
}
aks_create "$AKS_OK" --enable-private-cluster --tags $TAGS
aks_create "$AKS_BAD" --api-server-authorized-ip-ranges 0.0.0.0/32
```

## 3. Define, assign and scan

The definitions are made at subscription scope and assigned to this group only.

```sh
SCOPE=$(az group show --name "$RG" --query id -o tsv)
NAMES=""
for file in $(for s in $SERVICES; do ls infra/policy-as-code/azure-policy/"$s"/GR-*.json; done); do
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

You want one `ok` line for each definition in the part's row of the table. On any `FAILED`, go to step 5.

## 4. Read the result

```sh
az policy state list --resource-group "$RG" -o json |
  jq -r --arg t "$TOKEN" '.[] | select(.policyAssignmentName | endswith($t)) |
    select((.resourceId | ascii_downcase | contains("/configurations/") | not) or
      (.resourceId | test("/(require_secure_transport|ssl_min_protocol_version)$"; "i"))) |
    [(.policyAssignmentName | rtrimstr("-" + $t)), (.resourceId | split("/providers/") | last), .complianceState] | @tsv' |
  sort
```

The output holds resource names and states, no IDs. Results can arrive 5 to 15 minutes after the scan, so read
again until two reads agree and both lines below hold, or an hour has passed. The filter hides PostgreSQL settings that the
definitions do not check.

It worked when:

- each definition has at least one `Compliant` row for its service's `001` resource, or for something under it, and
  no `NonCompliant` one, and
- each definition has at least one `NonCompliant` row for its service's `002` resource, or for something under it.

A definition with no `001` row has not passed. Azure did not evaluate the right resource.

For PostgreSQL, also look for these rows. GR-001 should have two `NonCompliant` rows: the `002` server and its
firewall rule. GR-002 is about settings, so its rows end `require_secure_transport` or `ssl_min_protocol_version`.
If GR-002 has no rows at all, Azure did not evaluate server settings, which is a finding about the definition.

Anything else is a finding. Post the rows on #108 either way, with the date and the minutes the scan took.

## 5. Clean up

Run this even if an earlier step failed. It deletes the group only if this run made it. If the shell closed, run
the step 1 block again without its `TOKEN=` line, set `TOKEN` to the value you noted, and
set `SCOPE` and `NAMES`. This time it is right for the group to exist:

```sh
SCOPE=$(az group show --name "$RG" --query id -o tsv)
NAMES=$(az policy definition list --query "[?ends_with(name, '-$TOKEN')].name" -o tsv)
```

```sh
for name in $NAMES; do
  az policy assignment delete --name "$name" --scope "$SCOPE"
  az policy definition delete --name "$name"
done
if [ "$(az group show --name "$RG" --query tags.aac_run -o tsv)" = "$TOKEN" ]; then
  az group delete --name "$RG" --yes
else
  echo "STOP: $RG is not from this run. Nothing in it was deleted."
fi

az group exists --name "$RG"   # false
az group list --query "[?starts_with(name, '$RG')].name" -o tsv   # no output (part D node groups)
az policy definition list --query "[?ends_with(name, '-$TOKEN')].name" -o tsv   # no output
```

Part A: the two vaults stay soft-deleted for 7 days, which is expected and costs nothing. Leave them.

## What this does not test

- PostgreSQL GR-003 on a private endpoint, and GR-002 on a low `ssl_min_protocol_version`. The wrong server breaks
  `require_secure_transport` only.
- Private endpoint connections, for Key Vault GR-003 and Event Hubs GR-003.
- Event Hubs GR-002 on a low TLS version, and on a rule made on a single event hub. The wrong namespace breaks local
  sign-in and has one extra namespace rule.
- A tag that is present but blank. The wrong resources have no tags at all.
- The `Deny` effect. The definitions run with their default, `Audit`.
