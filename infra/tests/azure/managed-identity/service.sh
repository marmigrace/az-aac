# shellcheck shell=bash
# What differs for the managed identity. Sourced by lib.sh. The functions run
# inside run.sh or prerequisites.sh and use their variables.
#
# The test makes no role assignment and no host, so the identity can do nothing.
# It costs nothing: Microsoft Learn says a managed identity has no extra cost.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Managed identity"
SVC_RG="rg-aactest-mi-test-${code}-${suffix}"
SVC_MARKER=aac-managed-identity-test
SVC_PROVIDERS="Microsoft.ManagedIdentity Microsoft.Authorization"
SVC_MODULE=security/managed-identity
SVC_PLAN_TYPES="azurerm_user_assigned_identity azurerm_federated_identity_credential azurerm_management_lock"
SVC_OUTPUTS="id name principal_id client_id tenant_id"
# Teardown: the resource under test, then what else the kit may find in the group.
SVC_PRIMARY_TYPE=Microsoft.ManagedIdentity/userAssignedIdentities
SVC_PRIMARY_LABEL="managed identity"
SVC_OTHER_TYPES=""
SVC_DELETE_ORDER=""
# The module does not remove its own lock on destroy, so run.sh applies lock=null
# first, as it does for Event Hubs.
SVC_HAS_LOCK=1
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=", not on a managed identity"
SVC_DRIFT_WHAT="the owner tag"
SVC_DRIFT_VALUE=drifted
SVC_DRIFT_ATTRIBUTE=tags
SVC_DRIFT_REQUIREMENT=MI-STD-019

# Nothing to build before Terraform runs. The resource group is made by
# prerequisites.sh.
svc_prerequisites() { :; }

svc_check_prerequisites() {
  record 1 prerequisites PASS "the tagged resource group is ready."
}

svc_vars() {
  VARS=(
    -var-file="$KIT/managed-identity/managed-identity.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=id-aactest-mi-test-$code-$suffix"
  )
}

# If the lock does not hold, this deletes the identity this run made.
svc_step6() {
  local out rc level name="id-aactest-mi-test-$code-$suffix"
  out=$(az identity delete --resource-group "$RG_NAME" --name "$name" </dev/null 2>&1)
  rc=$?
  if ((rc == 0)); then
    SKIP_PROOF=1
    record 6 lock-refuses-delete FINDING "MI-STD-014 failed on real Azure: the CLI deleted a locked identity."
    return 1
  fi
  if ! grep -q 'ScopeLocked' <<<"$out"; then
    echo "$out" | tail -n 10 | scrub >&2
    record 6 lock-refuses-delete FAIL "the CLI delete failed, but not with ScopeLocked."
    return 1
  fi
  if [[ $(az identity show --resource-group "$RG_NAME" --name "$name" --query name -o tsv 2>/dev/null) != "$name" ]]; then
    record 6 lock-refuses-delete FAIL "the identity is not readable after the refused delete."
    return 1
  fi
  level=$(az lock list --resource-group "$RG_NAME" --query "[].level" -o tsv 2>/dev/null)
  if [[ $level != *CanNotDelete* ]]; then
    record 6 lock-refuses-delete FAIL "az lock list does not show a CanNotDelete lock."
    return 1
  fi
  record 6 lock-refuses-delete PASS "the CLI delete was refused with ScopeLocked, the identity remains and the lock is CanNotDelete."
}

# Prints the value Azure stored. A merge changes one tag and keeps the others.
svc_drift_change() {
  local id
  id=$(az identity show --resource-group "$RG_NAME" --name "id-aactest-mi-test-$code-$suffix" --query id -o tsv --only-show-errors) || return 1
  az tag update --resource-id "$id" --operation Merge --tags owner=drifted --query properties.tags.owner -o tsv --only-show-errors
}

svc_destroy_proof() { :; }

# The region is not in as-built.yaml, which holds only fixed values, so read it
# here. Azure may return the region name in another case.
SVC_EVERY_FAILURE="the identity is not in the region the test asked for."
svc_check_every() {
  local found
  found=$(az identity show --resource-group "$RG_NAME" --name "id-aactest-mi-test-$code-$suffix" --query location -o tsv --only-show-errors) || return 1
  [[ $(printf '%s' "$found" | tr '[:upper:]' '[:lower:]') == "$(printf '%s' "$location" | tr '[:upper:]' '[:lower:]')" ]]
}
