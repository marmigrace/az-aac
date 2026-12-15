# shellcheck shell=bash
# What differs for Event Hubs. Sourced by lib.sh. The functions run inside
# run.sh or prerequisites.sh and use their variables.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Event Hubs"
SVC_RG="rg-aactest-evh-test-${code}-${suffix}"
SVC_POLICY_DIR=event-hubs
SVC_MARKER=aac-event-hubs-test
SVC_PROVIDERS="Microsoft.EventHub Microsoft.Network Microsoft.Authorization"
SVC_MODULE=integration/event-hubs
SVC_PLAN_TYPES="azurerm_eventhub_namespace azurerm_eventhub azurerm_private_endpoint azurerm_management_lock"
SVC_OUTPUTS="id name event_hub_ids"
# Teardown: the resource under test, then what else the kit may find in the group.
SVC_PRIMARY_TYPE=Microsoft.EventHub/namespaces
SVC_PRIMARY_LABEL="Event Hubs namespace"
SVC_OTHER_TYPES="microsoft.network/virtualnetworks microsoft.network/privatednszones microsoft.network/privatednszones/virtualnetworklinks microsoft.network/privateendpoints microsoft.network/networkinterfaces"
SVC_DELETE_ORDER="Microsoft.Network/privateEndpoints Microsoft.Network/privateDnsZones/virtualNetworkLinks Microsoft.Network/privateDnsZones Microsoft.Network/virtualNetworks"
SVC_HAS_LOCK=1
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=", not on an Event Hubs namespace"
SVC_DRIFT_WHAT="turn SAS keys on"
SVC_DRIFT_VALUE=false
SVC_DRIFT_ATTRIBUTE=local_authentication_enabled
SVC_DRIFT_REQUIREMENT=EH-STD-004

svc_prerequisites() {
  local vnet="vnet-aactest-evh-test-${code}-${suffix}"
  local subnet="snet-aactest-evh-test-${code}-${suffix}"
  local zone="privatelink.servicebus.windows.net"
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
  if [[ $SUBNET_ID != */subnets/snet-aactest-evh-test-$code-$suffix || $DNS_ZONE_ID != */privateDnsZones/privatelink.servicebus.windows.net ]]; then
    record 1 prerequisites FAIL "the subnet or DNS zone ID does not end as expected."
    return 1
  fi
  record 1 prerequisites PASS "resource group, network, subnet and DNS zone are ready."
}

svc_vars() {
  VARS=(
    -var-file="$KIT/event-hubs/event-hubs.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=evhns-aactest-test-$code-$suffix"
    -var "event_hubs={\"evh-aactest-test-$code-$suffix\"={partition_count=1,message_retention_days=1}}"
    -var "private_endpoint_subnet_id=$SUBNET_ID"
    -var "private_dns_zone_id=$DNS_ZONE_ID"
  )
}

svc_step6() {
  local out rc level
  if ! NS=$(tf output -raw name 2>"$WORK/step6-output.log") || [[ -z $NS ]]; then
    show_tail "$WORK/step6-output.log"
    record 6 lock-refuses-delete FAIL "terraform output could not read the namespace name."
    return 1
  fi
  out=$(az eventhubs namespace delete --resource-group "$RG_NAME" --name "$NS" </dev/null 2>&1)
  rc=$?
  if ((rc == 0)); then
    SKIP_PROOF=1
    record 6 lock-refuses-delete FINDING "EH-STD-009 failed on real Azure: the CLI deleted a locked namespace."
    return 1
  fi
  if ! grep -q 'ScopeLocked' <<<"$out"; then
    echo "$out" | tail -n 10 | scrub >&2
    record 6 lock-refuses-delete FAIL "the CLI delete failed, but not with ScopeLocked."
    return 1
  fi
  if [[ $(az eventhubs namespace show --resource-group "$RG_NAME" --name "$NS" --query name -o tsv 2>/dev/null) != "$NS" ]]; then
    record 6 lock-refuses-delete FAIL "the namespace is not readable after the refused delete."
    return 1
  fi
  level=$(az lock list --resource-group "$RG_NAME" --query "[].level" -o tsv 2>/dev/null)
  if [[ $level != *CanNotDelete* ]]; then
    record 6 lock-refuses-delete FAIL "az lock list does not show a CanNotDelete lock."
    return 1
  fi
  record 6 lock-refuses-delete PASS "the CLI delete was refused with ScopeLocked, the namespace remains and the lock is CanNotDelete."
}

# Prints the value Azure stored. NS is set by svc_step6.
svc_drift_change() {
  az eventhubs namespace update --resource-group "$RG_NAME" --name "$NS" --disable-local-auth false --query disableLocalAuth -o tsv
}

count_denials() { grep -oE '"(EH|GR)-[A-Z0-9-]+ ' "$1" | wc -l | tr -d ' '; }
count_011() { grep -o '"EH-STD-011 ' "$1" | wc -l | tr -d ' '; }

# EH-STD-011: OPA denies the destroy plan until an approval file names it.
svc_destroy_proof() {
  local rc n total
  tfshow "$WORK/destroy.json" /dev/null "$WORK/destroy.tfplan"
  opa eval --input "$WORK/destroy.json" --data "$OPA_DATA" --fail-defined 'data[_].guardrails.deny[_]' >"$WORK/step8-opa-deny.log" 2>&1
  rc=$?
  n=$(count_011 "$WORK/step8-opa-deny.log")
  total=$(count_denials "$WORK/step8-opa-deny.log")
  if ((rc == 1 && n == 2 && total == 2)); then
    record 8a destroy-plan-denied PASS "OPA denied the destroy plan with exactly two EH-STD-011 denials."
  else
    record 8a destroy-plan-denied FAIL "expected exit 1 with exactly two EH-STD-011 denials (got exit $rc, $n EH-STD-011, $total in all)."
  fi
  jq -r '.resource_changes[] | select(.type|IN("azurerm_eventhub_namespace","azurerm_eventhub")) | select(.change.actions|index("delete")) | .address' "$WORK/destroy.json" |
    jq -R '{address: ., approved_by: "test run", change: "disposable test"}' | jq -s '{eventhubs_approved_removals: .}' >"$WORK/approved.json"
  opa eval --input "$WORK/destroy.json" --data "$OPA_DATA" --data "$WORK/approved.json" --fail-defined 'data[_].guardrails.deny[_]' >"$WORK/step8-opa-allow.log" 2>&1
  rc=$?
  if ((rc == 0)) && [[ $(jq '.eventhubs_approved_removals | length' "$WORK/approved.json" 2>/dev/null) == "2" ]]; then
    record 8b approved-removal PASS "with approved.json (two entries with approver and change) OPA passed."
  else
    record 8b approved-removal FAIL "OPA did not pass with the approved-removal file (exit $rc). Stop for an ownership and recovery review."
  fi
}
