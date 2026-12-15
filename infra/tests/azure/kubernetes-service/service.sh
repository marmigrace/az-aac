# shellcheck shell=bash
# What differs for Kubernetes Service. Sourced by lib.sh. The functions run
# inside run.sh or prerequisites.sh and use their variables.
#
# AKS makes a second resource group for the nodes and removes it with the
# cluster. The kit checks that it is absent before and after, and never deletes it.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Kubernetes Service"
# Shorter than the other kits' names: the node group name below holds this one
# and the cluster name, and Azure allows 80 characters.
SVC_RG="rg-aacaks-test-${code}-${suffix}"
SVC_POLICY_DIR=aks
SVC_MARKER=aac-kubernetes-service-test
SVC_PROVIDERS="Microsoft.ContainerService Microsoft.Compute Microsoft.Network Microsoft.ManagedIdentity Microsoft.PolicyInsights"
SVC_MODULE=containers/kubernetes-service
# The example also calls the diagnostic-setting module (AKS-STD-006).
SVC_EXTRA_MODULES=management/diagnostic-setting
SVC_PLAN_TYPES="azapi_resource:Microsoft.ContainerService/managedClusters azapi_resource:Microsoft.ContainerService/managedClusters/agentPools azapi_update_resource azurerm_monitor_diagnostic_setting"
SVC_OUTPUTS="id private_fqdn"
SVC_PRIMARY_TYPE=Microsoft.ContainerService/managedClusters
SVC_PRIMARY_LABEL="AKS cluster"
SVC_OTHER_TYPES="microsoft.network/virtualnetworks"
SVC_DELETE_ORDER="Microsoft.Network/virtualNetworks"
SVC_HAS_LOCK=0
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=" (this kit creates none)"
SVC_DRIFT_WHAT="turn automatic cluster upgrades off"
SVC_DRIFT_VALUE=none
SVC_DRIFT_ATTRIBUTE=upgradeChannel
SVC_DRIFT_REQUIREMENT=AKS-STD-005

AKS_NAME="aks-aac-test-${code}-${suffix}"
SVC_NODE_GROUP="MC_${SVC_RG}_${AKS_NAME}_${location}"
# The identity and the group it lives in come from config.sh. The group is
# outside the test group, which must be empty before a run.
SVC_CLUSTER_IDENTITY=$CLUSTER_IDENTITY
AKS_IDENTITY_GROUP=$IDENTITY_GROUP

svc_prerequisites() {
  local vnet="vnet-aacaks-test-${code}-${suffix}"
  local subnet="snet-aacaks-test-${code}-${suffix}"
  local subnet_id identity_id

  if ((${#SVC_NODE_GROUP} > 80)); then
    echo "The node group name would be ${#SVC_NODE_GROUP} characters and Azure allows 80. Use a region with a shorter name." >&2
    return 1
  fi
  identity_id=$(az identity show -g "$AKS_IDENTITY_GROUP" -n "$SVC_CLUSTER_IDENTITY" --query id -o tsv --only-show-errors) || {
    echo "Cannot read the cluster identity $SVC_CLUSTER_IDENTITY. Run setup-groups.sh first." >&2
    return 1
  }

  if ! az network vnet show -g "$rg" -n "$vnet" --only-show-errors >/dev/null 2>&1; then
    echo "Virtual network $vnet" >&2
    az network vnet create -g "$rg" -n "$vnet" --location "$location" \
      --address-prefixes 198.51.100.0/24 --tags "${TEST_TAGS[@]}" --only-show-errors -o none
  fi
  if ! az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --only-show-errors >/dev/null 2>&1; then
    echo "Subnet $subnet" >&2
    az network vnet subnet create -g "$rg" --vnet-name "$vnet" -n "$subnet" \
      --address-prefixes 198.51.100.0/26 --only-show-errors -o none
  fi

  subnet_id=$(az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --query id -o tsv --only-show-errors)
  EXPORTS=$(printf 'export SUBNET_ID=%q\nexport IDENTITY_ID=%q' "$subnet_id" "$identity_id")$'\n'
}

svc_check_prerequisites() {
  if [[ -z ${RG_NAME:-} || -z ${SUBNET_ID:-} || -z ${IDENTITY_ID:-} ]]; then
    record 1 prerequisites FAIL "RG_NAME, SUBNET_ID or IDENTITY_ID is empty."
    return 1
  fi
  if [[ $SUBNET_ID != */subnets/snet-aacaks-test-$code-$suffix || $IDENTITY_ID != */userAssignedIdentities/$SVC_CLUSTER_IDENTITY ]]; then
    record 1 prerequisites FAIL "the subnet or identity ID does not end as expected."
    return 1
  fi
  # The shared workspace is read, never changed.
  require_diagnostic_workspace || return 1
  record 1 prerequisites PASS "resource group, network, subnet, cluster identity and the shared workspace are ready."
}

svc_vars() {
  VARS=(
    -var-file="$KIT/kubernetes-service/kubernetes-service.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=$AKS_NAME"
    -var "node_subnet_id=$SUBNET_ID"
    -var "identity_id=$IDENTITY_ID"
  )
}

# Step 5b. Admin audit events reach the shared workspace (AKS-STD-006). The
# cluster is private, local accounts are off and the kit has no network path in,
# so it makes no event. kube-audit-admin leaves out get and list requests, and the
# cluster's own controllers write to the API server, so the step waits for any
# AKSAuditAdmin row. The shared diagnostics_wait_for_rows in lib.sh waits up to
# DIAG_WAIT_SECONDS and fails if none arrives.
svc_diagnostics() {
  local cluster_id
  if ! cluster_id=$(tf output -raw id 2>"$WORK/step5b.log") || [[ -z $cluster_id ]]; then
    record 5b diagnostics FAIL "terraform output did not give the cluster ID."
    return 1
  fi
  diagnostics_wait_for_rows AKSAuditAdmin "_ResourceId =~ '$cluster_id'" "the diagnostic setting was applied" ""
}

# Local accounts are off, so Azure must refuse the local administrator
# credential. Any credential it does return is thrown away unread.
svc_step6() {
  local out rc
  out=$(az aks get-credentials --resource-group "$RG_NAME" --name "$AKS_NAME" --admin --file - --only-show-errors </dev/null 2>&1 >/dev/null)
  rc=$?
  if ((rc == 0)); then
    record 6 local-admin-refused FINDING "AKS-STD-002 failed on real Azure: a local administrator credential was issued."
    return 1
  fi
  if ! grep -qi 'local accounts' <<<"$out"; then
    echo "$out" | tail -n 10 | scrub >&2
    record 6 local-admin-refused FAIL "the request failed, but not because local accounts are disabled."
    return 1
  fi
  record 6 local-admin-refused PASS "Azure refused the local administrator credential because local accounts are disabled."
}

# Prints the value Azure stored.
svc_drift_change() {
  az aks update --resource-group "$RG_NAME" --name "$AKS_NAME" --auto-upgrade-channel none --yes \
    --query autoUpgradeProfile.upgradeChannel -o tsv
}

svc_destroy_proof() { :; }

# AKS-STD-008 and 009 say every node pool. check_as_built.py can only ask whether
# one pool matches, so read them all here.
SVC_EVERY_FAILURE="AKS-STD-008 or 009: not every node pool has the four tags and no node public IP."
svc_check_every() {
  local id cluster
  id=$(tf output -raw id) || return 1
  cluster=$(az resource show --ids "$id" --api-version 2026-03-01 -o json --only-show-errors) || return 1
  jq -e '.properties.agentPoolProfiles | length >= 2 and all(.[];
      .enableNodePublicIP == false and
      ((.tags // {}) as $tags | all("cost_centre", "owner", "environment", "data_classification"; ($tags[.] // "") != "")))' \
    <<<"$cluster" >/dev/null
}
