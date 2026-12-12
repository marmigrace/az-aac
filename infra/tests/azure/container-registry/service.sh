# shellcheck shell=bash
# What differs for Container Registry. Sourced by lib.sh. The functions run
# inside run.sh or prerequisites.sh and use their variables.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Container Registry"
SVC_RG="rg-aactest-acr-test-${code}-${suffix}"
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
  record 1 prerequisites PASS "the tagged resource group is ready."
}

svc_vars() {
  VARS=(
    -var-file="$KIT/container-registry/container-registry.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=$(acr_name)"
  )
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
