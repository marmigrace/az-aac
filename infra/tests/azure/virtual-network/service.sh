# shellcheck shell=bash
# What differs for Virtual Network. Sourced by lib.sh. The functions run inside
# run.sh or prerequisites.sh and use their variables.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Virtual Network"
SVC_RG="rg-aactest-network-test-${location}-${suffix}"
SVC_MARKER=aac-virtual-network-test
SVC_PROVIDERS="Microsoft.Network"
SVC_MODULE=networking/virtual-network
SVC_PLAN_TYPES="azapi_resource:Microsoft.Network/virtualNetworks azapi_resource:Microsoft.Network/virtualNetworks/subnets azurerm_network_security_group"
SVC_OUTPUTS="id name subnet_ids"
SVC_PRIMARY_TYPE=Microsoft.Network/virtualNetworks
SVC_PRIMARY_LABEL="virtual network"
SVC_OTHER_TYPES="microsoft.network/networksecuritygroups"
# The network goes first, because its subnet holds the security group.
SVC_DELETE_ORDER="Microsoft.Network/networkSecurityGroups"
SVC_HAS_LOCK=0
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=" (this kit creates none)"
SVC_DRIFT_WHAT="turn default outbound access on"
SVC_DRIFT_VALUE=true
SVC_DRIFT_ATTRIBUTE=defaultOutboundAccess
SVC_DRIFT_REQUIREMENT=VNET-STD-003

svc_prerequisites() { :; }

svc_check_prerequisites() {
  record 1 prerequisites PASS "the tagged resource group is ready."
}

# The tfvars file is shared with the Azure test workflow, which reads it from
# the folder above.
svc_vars() {
  VARS=(
    -var-file="$KIT/virtual-network.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=vnet-aactest-test-$location-$suffix"
    -var "subnets={app={name=\"snet-aactest-test-$location-$suffix\",address_prefixes=[\"192.0.2.0/27\"]}}"
  )
}

svc_step6() {
  record 6 lock-refuses-delete SKIP "the example creates no delete lock, and the standard asks for none."
}

# Prints the value Azure stored.
svc_drift_change() {
  local name
  name=$(tf output -raw name) || return 1
  az network vnet subnet update --resource-group "$RG_NAME" --vnet-name "$name" \
    --name "snet-aactest-test-$location-$suffix" --default-outbound-access true --query defaultOutboundAccess -o tsv
}

svc_destroy_proof() { :; }

# VNET-STD-002 and 003 say every subnet. check_as_built.py can only ask whether
# one subnet matches, so read them all here.
SVC_EVERY_FAILURE="VNET-STD-002 or 003: not every subnet has a security group and default outbound access off."
svc_check_every() {
  local name subnets
  name=$(tf output -raw name) || return 1
  subnets=$(az network vnet subnet list --resource-group "$RG_NAME" --vnet-name "$name" -o json --only-show-errors) || return 1
  jq -e 'length > 0 and all(.[]; .defaultOutboundAccess == false and (.networkSecurityGroup.id // "") != "")' <<<"$subnets" >/dev/null
}
