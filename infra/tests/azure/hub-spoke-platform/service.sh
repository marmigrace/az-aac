# shellcheck shell=bash
# What differs for the hub-spoke platform kit. Sourced by lib.sh. The functions
# run inside run.sh or prerequisites.sh and use their variables.
#
# It runs infra/terraform/environments/reference-landing-zone: one hub, two
# spokes and a peering in each direction for each spoke. All three networks
# share one test group, so the test makes one group and the peering is
# the only thing that joins them. The root makes no network security group, so
# prerequisites.sh makes one with Azure's default rules, and the kit gives it to
# every subnet (GR-001). It deploys no firewall, gateway, DDoS plan or
# virtual machine.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Hub-spoke platform"
SVC_RG="rg-aactest-hubspoke-test-${code}-${suffix}"
SVC_MARKER=aac-hub-spoke-platform-test
SVC_PROVIDERS="Microsoft.Network"
SVC_TF_SOURCE=environments/reference-landing-zone
SVC_MODULE=networking/virtual-network
SVC_PLAN_TYPES="azapi_resource:Microsoft.Network/virtualNetworks azapi_resource:Microsoft.Network/virtualNetworks/subnets azurerm_virtual_network_peering"
SVC_OUTPUTS="hub_id hub_subnet_ids spoke_ids spoke_subnet_ids hub_to_spoke_peering_ids spoke_to_hub_peering_ids"
# Teardown: the resource under test, then what else the kit may find in the group.
SVC_PRIMARY_TYPE=Microsoft.Network/virtualNetworks
SVC_PRIMARY_LABEL="virtual network"
SVC_OTHER_TYPES="microsoft.network/networksecuritygroups"
# The networks go first, because their subnets hold the security group.
SVC_DELETE_ORDER="Microsoft.Network/networkSecurityGroups"
SVC_HAS_LOCK=0
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=" (this kit creates none)"
SVC_DRIFT_WHAT="allow forwarded traffic on a hub peering"
SVC_DRIFT_VALUE=true
SVC_DRIFT_ATTRIBUTE=allow_forwarded_traffic
SVC_DRIFT_REQUIREMENT=HUB-STD-007

HUB_NAME="vnet-aactest-hub-test-${code}-${suffix}"
SPOKE_NAMES=("vnet-aactest-spoke1-test-${code}-${suffix}" "vnet-aactest-spoke2-test-${code}-${suffix}")
NSG_NAME="nsg-aactest-hubspoke-test-${code}-${suffix}"

svc_prerequisites() {
  local nsg_id
  if ! az network nsg show -g "$rg" -n "$NSG_NAME" --only-show-errors >/dev/null 2>&1; then
    echo "Network security group $NSG_NAME" >&2
    az network nsg create -g "$rg" -n "$NSG_NAME" --location "$location" --tags "${TEST_TAGS[@]}" --only-show-errors -o none
  fi
  nsg_id=$(az network nsg show -g "$rg" -n "$NSG_NAME" --query id -o tsv --only-show-errors)
  EXPORTS=$(printf 'export NSG_ID=%q' "$nsg_id")$'\n'
}

svc_check_prerequisites() {
  if [[ -z ${RG_NAME:-} || -z ${NSG_ID:-} ]]; then
    record 1 prerequisites FAIL "RG_NAME or NSG_ID is empty."
    return 1
  fi
  if [[ $NSG_ID != */networkSecurityGroups/$NSG_NAME ]]; then
    record 1 prerequisites FAIL "the network security group ID does not end as expected."
    return 1
  fi
  record 1 prerequisites PASS "the resource group and the network security group are ready."
}

# Three non-overlapping /26 ranges inside the documentation range 192.0.2.0/24,
# and one /27 subnet in each.
svc_vars() {
  local hub spokes
  hub=$(printf '{name="%s",resource_group_name="%s",address_space=["192.0.2.0/26"],subnets={app={name="%s",address_prefixes=["192.0.2.0/27"],network_security_group_id="%s"}}}' \
    "$HUB_NAME" "$RG_NAME" "snet-aactest-hub-test-$code-$suffix" "$NSG_ID")
  spokes=$(printf '{spoke1={name="%s",resource_group_name="%s",address_space=["192.0.2.64/26"],subnets={app={name="%s",address_prefixes=["192.0.2.64/27"],network_security_group_id="%s"}}},spoke2={name="%s",resource_group_name="%s",address_space=["192.0.2.128/26"],subnets={app={name="%s",address_prefixes=["192.0.2.128/27"],network_security_group_id="%s"}}}}' \
    "${SPOKE_NAMES[0]}" "$RG_NAME" "snet-aactest-spoke1-test-$code-$suffix" "$NSG_ID" \
    "${SPOKE_NAMES[1]}" "$RG_NAME" "snet-aactest-spoke2-test-$code-$suffix" "$NSG_ID")
  VARS=(
    -var-file="$KIT/hub-spoke-platform/hub-spoke-platform.tfvars.json"
    -var "location=$location"
    -var "hub=$hub"
    -var "spokes=$spokes"
  )
}

svc_step6() {
  record 6 lock-refuses-delete SKIP "the root creates no delete lock, and the standard asks for none."
}

# Prints the value Azure stored. The change is on the first spoke's peering from
# the hub, which is the side step 5 reads for the hub.
svc_drift_change() {
  az network vnet peering update --resource-group "$RG_NAME" --vnet-name "$HUB_NAME" \
    --name "peer-$HUB_NAME-to-${SPOKE_NAMES[0]}" --set allowForwardedTraffic=true \
    --query allowForwardedTraffic -o tsv --only-show-errors
}

svc_destroy_proof() { :; }

# HUB-STD-002, 007 and 008. check_as_built.py reads the hub's peerings. This
# reads the spokes' side as well, and that each spoke peers with the hub.
SVC_EVERY_FAILURE="HUB-STD-002, 007 or 008: not every peering is Connected, open to virtual network traffic, with forwarded traffic, gateway transit and remote gateways off, in both directions."
svc_check_every() {
  local hub spoke peerings
  peerings=$(az network vnet peering list --resource-group "$RG_NAME" --vnet-name "$HUB_NAME" -o json --only-show-errors) || return 1
  jq -e --argjson want "${#SPOKE_NAMES[@]}" 'length == $want and all(.[]; .peeringState == "Connected" and .allowVirtualNetworkAccess == true and .allowForwardedTraffic == false and .allowGatewayTransit == false and .useRemoteGateways == false)' <<<"$peerings" >/dev/null || return 1
  hub=$(printf '%s' "$HUB_NAME" | tr '[:upper:]' '[:lower:]')
  for spoke in "${SPOKE_NAMES[@]}"; do
    peerings=$(az network vnet peering list --resource-group "$RG_NAME" --vnet-name "$spoke" -o json --only-show-errors) || return 1
    jq -e --arg hub "$hub" 'length == 1 and all(.[]; .peeringState == "Connected" and .allowVirtualNetworkAccess == true and .allowForwardedTraffic == false and .allowGatewayTransit == false and .useRemoteGateways == false and (.remoteVirtualNetwork.id | ascii_downcase | endswith("/virtualnetworks/" + $hub)))' <<<"$peerings" >/dev/null || return 1
  done
}
