# shellcheck shell=bash
# What differs for Container Registry. Sourced by lib.sh. The functions run
# inside run.sh or prerequisites.sh and use their variables.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Container Registry"
SVC_RG="rg-aactest-acr-test-${code}-${suffix}"
SVC_MARKER=aac-container-registry-test
SVC_PROVIDERS="Microsoft.ContainerRegistry Microsoft.Network"
SVC_MODULE=containers/container-registry
SVC_PLAN_TYPES="azurerm_container_registry azurerm_private_endpoint"
SVC_OUTPUTS="registry_id login_server"
# The example declares an empty azurerm backend (see its README). The test keeps
# state in its work directory, so its copy of the example drops that block.
SVC_LOCAL_STATE=1
SVC_PRIMARY_TYPE=Microsoft.ContainerRegistry/registries
SVC_PRIMARY_LABEL="container registry"
SVC_OTHER_TYPES="microsoft.network/virtualnetworks microsoft.network/privatednszones microsoft.network/privatednszones/virtualnetworklinks microsoft.network/privateendpoints microsoft.network/networkinterfaces"
SVC_DELETE_ORDER="Microsoft.Network/privateEndpoints Microsoft.Network/privateDnsZones/virtualNetworkLinks Microsoft.Network/privateDnsZones Microsoft.Network/virtualNetworks"
SVC_HAS_LOCK=0
# The module sets prevent_destroy, and this kit does not switch it off. When this
# run's Terraform state holds the registry, teardown.sh deletes it instead.
SVC_TF_DESTROY=0
SVC_FOREIGN_LOCK=" (this kit creates none)"
SVC_DRIFT_WHAT="turn anonymous pull on"
SVC_DRIFT_VALUE=true
SVC_DRIFT_ATTRIBUTE=anonymous_pull_enabled
SVC_DRIFT_REQUIREMENT=ACR-STD-005

# Registry names are global and take no hyphens.
acr_name() { printf 'craactesttest%s%s' "$code" "$suffix"; }

svc_prerequisites() {
  local vnet="vnet-aactest-acr-test-${code}-${suffix}"
  local subnet="snet-aactest-acr-test-${code}-${suffix}"
  local zone="privatelink.azurecr.io"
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
  if [[ $SUBNET_ID != */subnets/snet-aactest-acr-test-$code-$suffix || $DNS_ZONE_ID != */privateDnsZones/privatelink.azurecr.io ]]; then
    record 1 prerequisites FAIL "the subnet or DNS zone ID does not end as expected."
    return 1
  fi
  record 1 prerequisites PASS "resource group, network, subnet and DNS zone are ready."
}

svc_vars() {
  VARS=(
    -var-file="$KIT/container-registry/container-registry.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=$(acr_name)"
    -var "private_endpoint_subnet_id=$SUBNET_ID"
    -var "private_dns_zone_id=$DNS_ZONE_ID"
  )
  cp "$KIT/container-registry/private-endpoint.tf" "$TFDIR/private-endpoint.tf"
}

# The module sets prevent_destroy, so Terraform must refuse a destroy plan.
svc_step6() {
  local rc
  tfq "$WORK/step6-plan.log" plan -destroy "${VARS[@]}"
  rc=$?
  if ((rc == 0)); then
    record 6 destroy-refused FINDING "Terraform planned to destroy the registry, so prevent_destroy does not protect it."
    return 1
  fi
  if ! grep -q 'Instance cannot be destroyed' "$WORK/step6-plan.log"; then
    show_tail "$WORK/step6-plan.log"
    record 6 destroy-refused FAIL "the destroy plan failed, but not because of prevent_destroy."
    return 1
  fi
  record 6 destroy-refused PASS "Terraform refused to plan the destroy (prevent_destroy)."
}

# Prints the value Azure stored. Public access is off and the registry is empty.
svc_drift_change() {
  az acr update --resource-group "$RG_NAME" --name "$(acr_name)" --anonymous-pull-enabled true --query anonymousPullEnabled -o tsv
}

svc_destroy_proof() { :; }
