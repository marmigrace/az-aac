# shellcheck shell=bash
# What differs for the Log Analytics workspace kit. Sourced by lib.sh. The
# functions run inside run.sh or prerequisites.sh and use their variables.
#
# This kit has its own resource group and its own workspace name. It never uses
# the group that setup-groups.sh makes for the shared observability sink, because
# teardown deletes this kit's group. See ../README.md.
#
# Azure soft-deletes a workspace for 14 days and keeps its name taken for that
# time, so each run makes a new name. The kit never force-deletes, recovers or
# purges a workspace.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="Log Analytics workspace"
SVC_RG="rg-aactest-lawkit-test-${code}-${suffix}"
SVC_MARKER=aac-log-analytics-workspace-test
SVC_PROVIDERS="Microsoft.OperationalInsights Microsoft.Authorization"
SVC_MODULE=management/log-analytics-workspace
SVC_PLAN_TYPES="azapi_resource:Microsoft.OperationalInsights/workspaces azapi_resource:Microsoft.Authorization/locks"
SVC_OUTPUTS="id name workspace_id"
# Teardown: the resource under test, then what else the kit may find in the group.
# The kit makes nothing else, so any other type in the group is refused.
SVC_PRIMARY_TYPE=Microsoft.OperationalInsights/workspaces
SVC_PRIMARY_LABEL="Log Analytics workspace"
SVC_OTHER_TYPES=""
SVC_DELETE_ORDER=""
# The module removes its own lock first on destroy, so run.sh needs no unlock step.
SVC_HAS_LOCK=1
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=", not on a Log Analytics workspace"
SVC_DRIFT_WHAT="allow shared-key authentication"
SVC_DRIFT_VALUE=false
SVC_DRIFT_ATTRIBUTE=disableLocalAuth
SVC_DRIFT_REQUIREMENT=LAW-STD-003

# The plan guard only proves the lock's parent and the sharedKeys resource_id mention the
# workspace, because both are unknown until apply. After apply, read them from state:
# the lock's real parent_id and the keys action's resource_id must equal the workspace ID.
# Only IDs are read, so the sharedKeys output never reaches a log.
SVC_EVERY_FAILURE="the lock or the workspace keys are not tied to the workspace that was made."
svc_check_every() {
  tf show -json | jq -e '
    [.values.root_module | .. | .resources? // empty | .[]] as $r
    | [$r[] | select(.type == "azapi_resource" and .name == "this") | .values.id] as $p
    | [$r[] | select(.type == "azapi_resource" and .name == "lock") | .values.parent_id] as $l
    | [$r[] | select(.type == "azapi_resource_action" and .name == "shared_keys") | .values.resource_id] as $k
    | ($p | length == 1) and (($p[0] // "") != "") and ($l | length >= 1) and ($l | all(. == $p[0]))
      and ($k | length == 1) and $k[0] == $p[0]' >/dev/null
}

# The workspace needs nothing first, so only the group is made.
svc_prerequisites() { :; }

svc_check_prerequisites() {
  if [[ -z ${RG_NAME:-} ]]; then
    record 1 prerequisites FAIL "RG_NAME is empty."
    return 1
  fi
  record 1 prerequisites PASS "the resource group is ready."
}

# A new name each run: eight random hex characters, 28 characters in all. With
# no random part the name is left empty, so the plan fails instead of reusing one.
law_new_name() {
  local token
  token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')
  [[ $token =~ ^[0-9a-f]{8}$ ]] || return 1
  printf 'log-%s-test-%s-%s' "aac$token" "$code" "$suffix"
}

# A reviewed run can fix the name with AAC_WORKSPACE_NAME, so a plan scope written
# beforehand can match it. Unset or empty keeps the random name. A fixed name must
# look like log-aactest-lawkit-test-eus-001 (aactest, then a workload, test, the
# region code, the suffix) and be at most 63 characters, or the run stops. The same name within 14 days meets the
# soft-deleted workspace.
law_fixed_name() {
  [[ ${#AAC_WORKSPACE_NAME} -le 63 && $AAC_WORKSPACE_NAME =~ ^(log)-aactest-[a-z0-9]+(-[a-z0-9]+)*-test-${code}-${suffix}$ ]] && printf '%s' "$AAC_WORKSPACE_NAME"
}

svc_vars() {
  if [[ -n ${AAC_WORKSPACE_NAME:-} ]]; then
    WS_NAME=$(law_fixed_name) || {
      echo "AAC_WORKSPACE_NAME must look like log-aactest-lawkit-test-$code-$suffix (lower case, at most 63 characters)." >&2
      return 1
    }
  else
    WS_NAME=$(law_new_name) || WS_NAME=""
  fi
  VARS=(
    -var-file="$KIT/log-analytics-workspace/log-analytics-workspace.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=$WS_NAME"
  )
}

# LAW-STD-016. The generic az resource commands do the delete and the reads, so
# the kit calls no Azure Monitor command. If the lock does not hold, the delete
# soft-deletes the workspace this run made.
svc_step6() {
  local out rc level name
  if ! WS_ID=$(tf output -raw id 2>"$WORK/step6-output.log") || [[ -z $WS_ID ]]; then
    show_tail "$WORK/step6-output.log"
    record 6 lock-refuses-delete FAIL "terraform output could not read the workspace ID."
    return 1
  fi
  name=$(tf output -raw name 2>/dev/null)
  # az rest, not az resource delete --ids: on real Azure the latter printed only
  # "Some resources failed to be deleted" and dropped the ScopeLocked code.
  out=$(az rest --method delete --url "${WS_ID}?api-version=2025-07-01" </dev/null 2>&1)
  rc=$?
  if ((rc == 0)); then
    SKIP_PROOF=1
    record 6 lock-refuses-delete FINDING "LAW-STD-016 failed on real Azure: the CLI deleted a locked workspace."
    return 1
  fi
  if ! grep -q 'ScopeLocked' <<<"$out"; then
    echo "$out" | tail -n 10 | scrub >&2
    record 6 lock-refuses-delete FAIL "the CLI delete failed, but not with ScopeLocked."
    return 1
  fi
  if [[ -z $name || $(az resource show --ids "$WS_ID" --query name -o tsv 2>/dev/null) != "$name" ]]; then
    record 6 lock-refuses-delete FAIL "the workspace is not readable after the refused delete."
    return 1
  fi
  level=$(az lock list --resource-group "$RG_NAME" --query "[].level" -o tsv 2>/dev/null)
  if [[ $level != *CanNotDelete* ]]; then
    record 6 lock-refuses-delete FAIL "az lock list does not show a CanNotDelete lock."
    return 1
  fi
  record 6 lock-refuses-delete PASS "the CLI delete was refused with ScopeLocked, the workspace remains and the lock is CanNotDelete."
}

# Prints the value Azure stored. WS_ID is set by svc_step6. Only the workspace
# setting changes. The lock does not block an update.
svc_drift_change() {
  az resource update --ids "$WS_ID" --api-version 2025-07-01 --set properties.features.disableLocalAuth=false \
    --query properties.features.disableLocalAuth -o tsv --only-show-errors
}

svc_destroy_proof() { :; }
