# shellcheck shell=bash
# What differs for Container Registry. Sourced by lib.sh. The functions run
# inside run.sh or prerequisites.sh and use their variables.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Container Registry"
SVC_RG="rg-aactest-acr-test-${code}-${suffix}"
SVC_POLICY_DIR=acr
SVC_MARKER=aac-container-registry-test
SVC_PROVIDERS="Microsoft.ContainerRegistry"
SVC_MODULE=containers/container-registry
SVC_PLAN_TYPES="azurerm_container_registry"
SVC_OUTPUTS="registry_id login_server"
# The example declares an empty azurerm backend (see its README). The test keeps
# state in its work directory, so its copy of the example drops that block.
SVC_LOCAL_STATE=1
SVC_PRIMARY_TYPE=Microsoft.ContainerRegistry/registries
SVC_PRIMARY_LABEL="container registry"
SVC_OTHER_TYPES=""
SVC_DELETE_ORDER=""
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

svc_prerequisites() { :; }

svc_check_prerequisites() {
  if [[ ${AAC_ACR_PRIVATE_ENDPOINT:-0} != 1 ]]; then
    record 1 prerequisites PASS "the tagged resource group is ready."
    return 0
  fi
  # Only run.sh invokes this function, after the exact preflight has passed.
  local rg=$RG_NAME
  local vnet="vnet-aactest-acr-test-${code}-${suffix}"
  local subnet="snet-aactest-acr-test-${code}-${suffix}"
  local zone="privatelink.azurecr.io"
  local link="link-${vnet}" vnet_id subnet_id zone_id
  local count
  count=$(az resource list -g "$rg" --query 'length(@)' -o tsv --only-show-errors) || return 1
  if [[ $count != 0 ]]; then
    HOLD=1
    return 1
  fi

  local run_tag="aac-plan-scope=$AAC_PLAN_SCOPE_SHA256"
  az network vnet create -g "$rg" -n "$vnet" --location "$location" --address-prefixes 192.0.2.0/24 \
    --tags "${TEST_TAGS[@]}" "$run_tag" --only-show-errors -o none || return 1
  az network vnet subnet create -g "$rg" --vnet-name "$vnet" -n "$subnet" \
    --address-prefixes 192.0.2.0/27 --only-show-errors -o none || return 1
  count=$(az network private-dns zone list -g "$rg" --query 'length(@)' -o tsv --only-show-errors) || return 1
  if [[ $count != 0 ]]; then
    HOLD=1
    return 1
  fi
  az network private-dns zone create -g "$rg" -n "$zone" --tags "${TEST_TAGS[@]}" "$run_tag" --only-show-errors -o none || return 1
  vnet_id=$(az network vnet show -g "$rg" -n "$vnet" --query id -o tsv --only-show-errors) || return 1
  az network private-dns link vnet create -g "$rg" -z "$zone" -n "$link" \
    --virtual-network "$vnet_id" --registration-enabled false --only-show-errors -o none || return 1

  subnet_id=$(az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --query id -o tsv --only-show-errors) || return 1
  zone_id=$(az network private-dns zone show -g "$rg" -n "$zone" --query id -o tsv --only-show-errors) || return 1
  SUBNET_ID=$subnet_id
  DNS_ZONE_ID=$zone_id
  if [[ $SUBNET_ID != */subnets/snet-aactest-acr-test-$code-$suffix || $DNS_ZONE_ID != */privateDnsZones/privatelink.azurecr.io ]]; then
    record 1 prerequisites FAIL "the subnet or DNS zone ID does not end as expected."
    return 1
  fi
  record 1 prerequisites PASS "resource group, network, subnet and DNS zone are ready."
}

svc_wait_endpoint_approval() {
  local registry endpoint result status attempt
  registry="/subscriptions/$current_id/resourceGroups/$RG_NAME/providers/Microsoft.ContainerRegistry/registries/$(acr_name)"
  endpoint=$(tf output -raw private_endpoint_id 2>/dev/null) || {
    record 5 endpoint-approval FAIL "Terraform did not report a private endpoint ID."
    return 1
  }
  if [[ -z $endpoint ]]; then
    record 5 endpoint-approval FAIL "Terraform reported an empty private endpoint ID."
    return 1
  fi
  echo "Checking for the registry owner's approval of the private endpoint." >&2
  for ((attempt=0; attempt<30; attempt++)); do
    if ! result=$(az rest --method get --url "https://management.azure.com$registry/privateEndpointConnections?api-version=2023-07-01" --only-show-errors -o json 2>/dev/null); then
      break
    fi
    status=$(jq -r --arg id "$endpoint" '.value[] | select((.properties.privateEndpoint.id | ascii_downcase) == ($id | ascii_downcase)) | .properties.privateLinkServiceConnectionState.status' <<<"$result") || break
    case $status in
      Approved) return 0 ;;
      Pending|"") sleep 10 ;;
      *) break ;;
    esac
  done
  record 5 endpoint-approval FAIL "the registry owner did not approve the exact endpoint during the wait."
  return 1
}

svc_vars() {
  VARS=(
    -var-file="$KIT/container-registry/container-registry.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=$(acr_name)"
  )
  if [[ ${AAC_ACR_PRIVATE_ENDPOINT:-0} == 1 ]]; then
    VARS+=(-var "private_endpoint_subnet_id=$SUBNET_ID" -var "private_dns_zone_id=$DNS_ZONE_ID")
    cp "$KIT/container-registry/private-endpoint.tf" "$TFDIR/private-endpoint.tf" || return 1
    SVC_PLAN_TYPES+=" azurerm_private_endpoint"
  fi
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
