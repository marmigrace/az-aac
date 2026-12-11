# shellcheck shell=bash
# What differs for Key Vault. Sourced by lib.sh. The functions run inside run.sh
# or prerequisites.sh and use their variables.
#
# Purge protection is on, as the standard requires. A destroyed vault stays
# soft-deleted for 7 days and its name stays taken, so each run makes a new name.
# The kit never purges or recovers a vault.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Key Vault"
SVC_RG="rg-aactest-kv-test-${code}-${suffix}"
SVC_MARKER=aac-key-vault-test
SVC_PROVIDERS="Microsoft.KeyVault Microsoft.Network Microsoft.Authorization"
SVC_MODULE=security/key-vault
# The example also calls the diagnostic-setting module (KV-STD-011).
SVC_EXTRA_MODULES=management/diagnostic-setting
SVC_PLAN_TYPES="azapi_resource:Microsoft.KeyVault/vaults azapi_resource:Microsoft.Network/privateEndpoints azapi_resource:Microsoft.Authorization/locks azurerm_monitor_diagnostic_setting"
SVC_OUTPUTS="id name uri"
# Teardown: the resource under test, then what else the kit may find in the group.
SVC_PRIMARY_TYPE=Microsoft.KeyVault/vaults
SVC_PRIMARY_LABEL="key vault"
SVC_OTHER_TYPES="microsoft.network/virtualnetworks microsoft.network/privatednszones microsoft.network/privatednszones/virtualnetworklinks microsoft.network/privateendpoints microsoft.network/networkinterfaces"
SVC_DELETE_ORDER="Microsoft.Network/privateEndpoints Microsoft.Network/privateDnsZones/virtualNetworkLinks Microsoft.Network/privateDnsZones Microsoft.Network/virtualNetworks"
# The module removes its own lock first on destroy, so run.sh needs no unlock step.
SVC_HAS_LOCK=1
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=", not on a key vault"
SVC_DRIFT_WHAT="let trusted Microsoft services through the firewall"
SVC_DRIFT_VALUE=AzureServices
SVC_DRIFT_ATTRIBUTE=bypass
SVC_DRIFT_REQUIREMENT=KV-STD-003

svc_prerequisites() {
  local vnet="vnet-aactest-kv-test-${code}-${suffix}"
  local subnet="snet-aactest-kv-test-${code}-${suffix}"
  local zone="privatelink.vaultcore.azure.net"
  local link="link-${vnet}" vnet_id subnet_id zone_id

  if ! az network vnet show -g "$rg" -n "$vnet" --only-show-errors >/dev/null 2>&1; then
    echo "Virtual network $vnet" >&2
    az network vnet create -g "$rg" -n "$vnet" --location "$location" \
      --address-prefixes 192.0.2.0/24 --tags "${TEST_TAGS[@]}" --only-show-errors -o none
  fi

  if ! az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --only-show-errors >/dev/null 2>&1; then
    echo "Subnet $subnet" >&2
    az network vnet subnet create -g "$rg" --vnet-name "$vnet" -n "$subnet" \
      --address-prefixes 192.0.2.0/27 --only-show-errors -o none
  fi

  if ! az network private-dns zone show -g "$rg" -n "$zone" --only-show-errors >/dev/null 2>&1; then
    echo "Private DNS zone $zone" >&2
    az network private-dns zone create -g "$rg" -n "$zone" --tags "${TEST_TAGS[@]}" --only-show-errors -o none
  fi

  if ! az network private-dns link vnet show -g "$rg" -z "$zone" -n "$link" --only-show-errors >/dev/null 2>&1; then
    echo "DNS zone link $link" >&2
    vnet_id=$(az network vnet show -g "$rg" -n "$vnet" --query id -o tsv --only-show-errors)
    az network private-dns link vnet create -g "$rg" -z "$zone" -n "$link" \
      --virtual-network "$vnet_id" --registration-enabled false --only-show-errors -o none
  fi

  subnet_id=$(az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --query id -o tsv --only-show-errors)
  zone_id=$(az network private-dns zone show -g "$rg" -n "$zone" --query id -o tsv --only-show-errors)
  EXPORTS=$(printf 'export SUBNET_ID=%q\nexport DNS_ZONE_ID=%q' "$subnet_id" "$zone_id")$'\n'
}

svc_check_prerequisites() {
  if [[ -z ${RG_NAME:-} || -z ${SUBNET_ID:-} || -z ${DNS_ZONE_ID:-} ]]; then
    record 1 prerequisites FAIL "RG_NAME, SUBNET_ID or DNS_ZONE_ID is empty."
    return 1
  fi
  if [[ $SUBNET_ID != */subnets/snet-aactest-kv-test-$code-$suffix || $DNS_ZONE_ID != */privateDnsZones/privatelink.vaultcore.azure.net ]]; then
    record 1 prerequisites FAIL "the subnet or DNS zone ID does not end as expected."
    return 1
  fi
  # The shared workspace is read, never changed. Its ID stays in the environment:
  # it holds the subscription ID, so it is not put on a command line or in a log.
  if ! export_workspace_id; then
    record 1 prerequisites FAIL "the shared Log Analytics workspace cannot be read, so diagnostics have nowhere to go."
    return 1
  fi
  export TF_VAR_log_analytics_workspace_id=$WORKSPACE_ID
  record 1 prerequisites PASS "resource group, network, subnet, DNS zone and the shared workspace are ready."
}

# A new name each run: eight random hex characters, 23 characters in all. With
# no random part the name is left empty, so the plan fails instead of reusing one.
kv_new_name() {
  local token
  token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')
  [[ $token =~ ^[0-9a-f]{8}$ ]] || return 1
  printf 'kv-%s-test-%s' "aac$token" "$suffix"
}

svc_vars() {
  KV_NAME=$(kv_new_name) || KV_NAME=""
  TF_VAR_tenant_id=$(az account show --query tenantId -o tsv --only-show-errors 2>/dev/null)
  export TF_VAR_tenant_id
  VARS=(
    -var-file="$KIT/key-vault/key-vault.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=$KV_NAME"
    -var "private_endpoint_subnet_id=$SUBNET_ID"
    -var "private_dns_zone_id=$DNS_ZONE_ID"
  )
}

# Step 5b. Diagnostics reach the shared workspace (issue 42, KV-STD-011). The
# test identity has no data role, so the audit event is a management-plane
# update that sets the bypass to the value it already has (None). Azure logs
# vault-level requests such as VaultPatch as AuditEvent. The firewall blocks a
# data-plane call from here before it reaches the vault, and a blocked call is
# not logged. The event is sent again every DIAG_RESEND_SECONDS, because one
# sent before the setting took effect may never be logged. It waits up to
# DIAG_WAIT_SECONDS for a row and fails if none arrives. The query reads the
# shared workspace and changes nothing in it.
kv_audit_event() {
  az keyvault update --resource-group "$RG_NAME" --name "$KV_NAME" --bypass None --only-show-errors -o none 2>>"$WORK/step5b-event.log"
}

svc_diagnostics() {
  local wait=${DIAG_WAIT_SECONDS:-900} poll=${DIAG_POLL_SECONDS:-30} resend=${DIAG_RESEND_SECONDS:-300}
  local vault_id customer query body out rows ingest start now elapsed last_event sent=1
  if ! vault_id=$(tf output -raw id 2>"$WORK/step5b.log") || [[ -z $vault_id ]]; then
    record 5b diagnostics FAIL "terraform output did not give the vault ID."
    return 1
  fi
  if ! customer=$(az monitor log-analytics workspace show -g "$LAW_GROUP" -n "$LAW_NAME" --query customerId -o tsv --only-show-errors 2>"$WORK/step5b.log") || [[ -z $customer ]]; then
    show_tail "$WORK/step5b.log"
    record 5b diagnostics FAIL "could not read the shared workspace's customer ID to query it."
    return 1
  fi
  query="AZKVAuditLogs | where _ResourceId =~ '$vault_id' | summarize rows=count(), ingest_seconds=datetime_diff('second', min(ingestion_time()), min(TimeGenerated))"
  body=$(jq -nc --arg q "$query" '{query: $q}')
  : >"$WORK/step5b-event.log"
  if ! kv_audit_event; then
    show_tail "$WORK/step5b-event.log"
    record 5b diagnostics FAIL "the audit event (a vault update that changes nothing) failed."
    return 1
  fi
  start=$(date +%s)
  last_event=$start
  while :; do
    now=$(date +%s)
    elapsed=$((now - start))
    # A table that has no data yet may not exist, so a failed query means not yet.
    if out=$(az rest --method post --url "https://api.loganalytics.io/v1/workspaces/$customer/query"       --resource https://api.loganalytics.io --body "$body" --only-show-errors 2>>"$WORK/step5b.log"); then
      rows=$(jq -r '.tables[0].rows[0][0] // 0' <<<"$out" 2>/dev/null)
      ingest=$(jq -r '.tables[0].rows[0][1] // "unknown"' <<<"$out" 2>/dev/null)
      if [[ $rows =~ ^[0-9]+$ ]] && ((rows > 0)); then
        record 5b diagnostics PASS "$rows AZKVAuditLogs rows. First row seen $elapsed seconds after the first audit event ($sent sent, polled every $poll seconds). Azure's own ingestion delay was $ingest seconds. The event was a management-plane vault update, because the kit gives no data role."
        return 0
      fi
    fi
    if ((elapsed >= wait)); then
      tail -n 5 "$WORK/step5b.log" | scrub >&2
      record 5b diagnostics FAIL "no AZKVAuditLogs row arrived within $elapsed seconds ($sent audit events sent). The setting may be wrong, the table may be late, or the query may lack rights."
      return 1
    fi
    sleep "$poll"
    now=$(date +%s)
    if ((now - last_event >= resend)); then
      kv_audit_event && sent=$((sent + 1))
      last_event=$now
    fi
  done
}

# If the lock does not hold, this soft-deletes the vault this run made.
svc_step6() {
  local out rc level
  out=$(az keyvault delete --resource-group "$RG_NAME" --name "$KV_NAME" </dev/null 2>&1)
  rc=$?
  if ((rc == 0)); then
    SKIP_PROOF=1
    record 6 lock-refuses-delete FINDING "KV-STD-008 failed on real Azure: the CLI deleted a locked vault."
    return 1
  fi
  if ! grep -q 'ScopeLocked' <<<"$out"; then
    echo "$out" | tail -n 10 | scrub >&2
    record 6 lock-refuses-delete FAIL "the CLI delete failed, but not with ScopeLocked."
    return 1
  fi
  if [[ $(az keyvault show --resource-group "$RG_NAME" --name "$KV_NAME" --query name -o tsv 2>/dev/null) != "$KV_NAME" ]]; then
    record 6 lock-refuses-delete FAIL "the vault is not readable after the refused delete."
    return 1
  fi
  level=$(az lock list --resource-group "$RG_NAME" --query "[].level" -o tsv 2>/dev/null)
  if [[ $level != *CanNotDelete* ]]; then
    record 6 lock-refuses-delete FAIL "az lock list does not show a CanNotDelete lock."
    return 1
  fi
  record 6 lock-refuses-delete PASS "the CLI delete was refused with ScopeLocked, the vault remains and the lock is CanNotDelete."
}

# Prints the value Azure stored. Public access stays off and the vault is empty.
svc_drift_change() {
  az keyvault update --resource-group "$RG_NAME" --name "$KV_NAME" --bypass AzureServices --query properties.networkAcls.bypass -o tsv
}

svc_destroy_proof() { :; }
