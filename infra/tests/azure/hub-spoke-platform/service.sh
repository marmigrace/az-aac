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
# Terraform loads these local module sources even with the optional paths off.
SVC_EXTRA_MODULES="networking/firewall-policy networking/azure-firewall networking/route-table networking/network-security-group networking/private-dns-zone networking/private-endpoint"
HUB_SPOKE_VNET_TYPE="azapi_resource:Microsoft.Network/virtualNetworks"
HUB_SPOKE_SUBNET_TYPE="azapi_resource:Microsoft.Network/virtualNetworks/subnets"
HUB_SPOKE_PEERING_TYPE="azurerm_virtual_network_peering"
SVC_PLAN_TYPES="$HUB_SPOKE_VNET_TYPE $HUB_SPOKE_SUBNET_TYPE $HUB_SPOKE_PEERING_TYPE"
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

# The generated JSON defines names in spoke key order. Keep the exact file for
# Terraform and the saved-plan guard. Only an offline check can span groups.
svc_overlay() {
  local file=$1 group=$2 names
  local -a fields
  [[ -f $file && $file == /*.tfvars.json ]] || return 1
  names=$(jq -ers --arg group "$group" --arg nsg "$NSG_NAME" --arg region "$location" '
    select(length == 1) | .[0]
    | select((keys - ["location","tags","hub","spokes","peering_allow_forwarded_traffic",
        "peering_allow_gateway_transit","peering_use_remote_gateways"]) == [])
    | select(.location == $region and (.tags | type == "object")
        and (.spokes | type == "object" and length > 0))
    | select(all(.peering_allow_forwarded_traffic, .peering_allow_gateway_transit,
        .peering_use_remote_gateways; . == false or . == null))
    | . as $input
    | [.hub, (.spokes | to_entries | sort_by(.key)[] | .value)]
    | select(all(.[]; (.name | test("^[a-zA-Z0-9][a-zA-Z0-9._-]*\\z"))
        and (.address_space | type == "array" and length > 0)
        and (.resource_group_name | type == "string" and length > 0)
        and ((.subnets // {}) | type == "object")))
    | select((map(.name | ascii_downcase) | unique | length) == length)
    | select($group == "" or (all(.[]; .resource_group_name == $group)
        and any(.[]; (.subnets | length) > 0)
        and all(.[] | .subnets[]?; .route_table_id == null and
          (.network_security_group_id | endswith("/resourceGroups/\($group)/providers/Microsoft.Network/networkSecurityGroups/\($nsg)")))
        and ($input.spokes | keys[0]) == "spoke1"))
    | [([.[] | .subnets[]?] | length), .[].name] | @tsv
  ' "$file") || return 1
  IFS=$'\t' read -r -a fields <<<"$names"
  HUB_NAME=${fields[1]}
  SPOKE_NAMES=("${fields[@]:2}")
  SVC_PLAN_TYPES="$HUB_SPOKE_VNET_TYPE $HUB_SPOKE_PEERING_TYPE"
  if ((fields[0] > 0)); then
    SVC_PLAN_TYPES+=" $HUB_SPOKE_SUBNET_TYPE"
  fi
  HUB_SPOKE_FILE=$file
}

HUB_SPOKE_FILE=""
if [[ ${HUB_SPOKE_TFVARS+x} ]]; then
  svc_overlay "$HUB_SPOKE_TFVARS" "$SVC_RG" || {
    echo "Invalid overlay or outside this kit's group, region, subnet or drift scope." >&2
    return 1
  }
fi

# Compare the add-only inventory to the overlay before running policy checks.
svc_check_overlay_plan() {
  jq -es --slurpfile inputs "$HUB_SPOKE_FILE" \
    --arg vnet "$HUB_SPOKE_VNET_TYPE" --arg subnet "$HUB_SPOKE_SUBNET_TYPE" \
    --arg peering "$HUB_SPOKE_PEERING_TYPE" '
    select(length == 1 and ($inputs | length) == 1) | .[0]
    | $inputs[0] as $v
    | ([$v.hub, $v.spokes[]]) as $nets
    | ([$nets[] | [$vnet, .name]] +
       [$nets[] | .subnets[]? | [$subnet, .name]] +
       [$v.spokes[] | [$peering, "peer-\($v.hub.name)-to-\(.name)"],
                       [$peering, "peer-\(.name)-to-\($v.hub.name)"]]) as $expected
    | (.resource_changes | type == "array")
      and all(.resource_changes[]; (.type == "azapi_resource" or .type == $peering)
          and .mode == "managed" and .change.actions == ["create"])
      and ([.resource_changes[] | [if .type == "azapi_resource" then "azapi_resource:" + (.change.after.type | split("@")[0])
                                   else .type end, .change.after.name]] | sort) == ($expected | sort)
  ' "$1" >/dev/null
}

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
  if [[ -n $HUB_SPOKE_FILE ]] && ! jq -es --arg id "$NSG_ID" '
    length == 1 and all(.[0] | (.hub, .spokes[]) | .subnets[]?;
      .network_security_group_id == $id and .route_table_id == null)
  ' "$HUB_SPOKE_FILE" >/dev/null; then
    record 1 prerequisites FAIL "Subnet attachments must use only the kit network security group."
    return 1
  fi
  record 1 prerequisites PASS "the resource group and the network security group are ready."
}

# Three non-overlapping /26 ranges inside the documentation range 192.0.2.0/24,
# and one /27 subnet in each.
svc_vars() {
  local hub spokes
  if (($#)); then svc_overlay "$1" "" || return 1; fi
  if [[ -n $HUB_SPOKE_FILE ]]; then
    VARS=("-var-file=$HUB_SPOKE_FILE")
    return 0
  fi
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
