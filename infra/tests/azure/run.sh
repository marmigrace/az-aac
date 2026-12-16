#!/usr/bin/env bash
# Run one service's whole test in a real test subscription, then tear it down.
# It does what README.md describes, checks every "It worked when" condition
# itself, and prints one line per step: PASS, FAIL, FINDING or SKIP with the
# reason. What differs between services is in <service>/service.sh.
#
# Usage: ./run.sh <service> <location> <suffix> <subscription> <work-dir> [--keep-group]
#   service       a name in SERVICES in lib.sh, such as event-hubs or key-vault
#   location      Azure region name. Use TEST_LOCATION from config.sh, which must list it
#   suffix        three-digit instance. Use TEST_SUFFIX from config.sh
#   subscription  Name or ID of the test subscription you expect to be signed in to
#   work-dir      A directory outside the repository. Holds the copy of the code,
#                 the Terraform state, the plans, the logs and evidence.md. Use a
#                 different one for each service
#   --keep-group  Empty the resource group at the end but do not delete it. For a
#                 pre-made group (made by setup-groups.sh) whose role assignments
#                 live on it. Passed on to teardown.sh.
#
# It refuses to start if AZURE_CONFIG_DIR is unset, the work directory is inside
# the repository, the signed-in subscription does not match, or the resource
# group already holds a resource. For a service with a node group, also if that
# group exists or cannot be read. Nothing is torn down after a refusal.
#
# Authorised teardown runs once anything exists, on a normal finish, a failure, or
# Ctrl-C (INT), TERM or HUP. It ignores further INT, TERM and HUP while it runs.
#
# Exit codes: 0 all passed. 1 a step FAILED or the resource group remains.
# 2 refused to start. 3 a FINDING and nothing else (the test found a defect).
#
# Supply a separately protected scope and digest as described in
# scripts/plan_guard.py. Missing proof stops before prerequisites. If a later
# decision fails, preserve the private work directory for authorised recovery.
# Test hook: AS_BUILT_COMMAND replaces scripts/check_as_built.py.
#
# The service files and the traps call functions that ShellCheck cannot see.
# shellcheck disable=SC2329
set -uo pipefail

refuse() {
  echo "Refusing to start: $*" >&2
  exit 2
}

keep_group=0
if [[ ${6:-} == "--keep-group" ]]; then keep_group=1; set -- "${@:1:5}"; fi
[[ $# -eq 5 ]] || { echo "Usage: $0 <service> <location> <suffix> <subscription> <work-dir> [--keep-group]" >&2; exit 2; }
service=$1
location=$2
suffix=$3
expected=$4
work_in=$5
if [[ ${AAC_ACR_PRIVATE_ENDPOINT:-0} != 0 ]]; then
  [[ $service == container-registry && $AAC_ACR_PRIVATE_ENDPOINT == 1 ]] ||
    refuse "AAC_ACR_PRIVATE_ENDPOINT=1 applies only to the container registry kit."
fi
[[ $location =~ ^[a-z0-9]+$ ]] || refuse "location must be a region name such as the one in config.sh."
[[ $suffix =~ ^[0-9]{3}$ ]] || refuse "suffix must be a three-digit instance such as 001."
[[ -n ${expected// /} ]] || refuse "the subscription must not be blank."
[[ -n ${work_in// /} ]] || refuse "the work directory must not be blank."

KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=./lib.sh
. "$KIT/lib.sh"
# A service.sh may replace this to check every item where the as-built mapping
# can only ask for one.
svc_check_every() { :; }
# A service.sh may define svc_diagnostics to prove its logs arrive. It runs after
# the as-built step and records its own result. Services that do not stay silent.
svc_diagnostics() { :; }
require_region || exit 2
load_service || refuse "unknown service. Use one of: $SERVICES."
REPO=$(cd "$KIT/../../.." && pwd -P)

# Guard 1: the default CLI profile may be a different subscription.
[[ -n ${AZURE_CONFIG_DIR:-} ]] || refuse "AZURE_CONFIG_DIR is not set. Point it at the profile for the test subscription."

# Guard 2: the work directory must be outside the repository, and must not hold it.
case $work_in in /*) WORK=$work_in ;; *) WORK=$PWD/$work_in ;; esac
WORK=${WORK%/}
case "$WORK/" in */../*) refuse "the work directory must not contain '..'." ;; esac
probe=$WORK
while [[ ! -d $probe ]]; do probe=$(dirname "$probe"); done
WORK=$(cd "$probe" && pwd -P)${WORK#"$probe"}
case "$WORK/" in "$REPO"/*) refuse "the work directory is inside the repository. Pick another." ;; esac
case "$REPO/" in "$WORK"/*) refuse "the work directory holds the repository. Pick another." ;; esac

for tool in az terraform opa jq rsync git python3; do
  command -v "$tool" >/dev/null 2>&1 || refuse "$tool is not installed or not on PATH."
done

# Guard 3: the signed-in subscription must be the one you named. It is never
# written to a file.
if ! current_name=$(az account show --query name -o tsv --only-show-errors 2>/dev/null); then
  refuse "az account show failed. Sign in to the test subscription first."
fi
current_id=$(az account show --query id -o tsv --only-show-errors 2>/dev/null)
if [[ $expected != "$current_name" && $expected != "$current_id" ]]; then
  if [[ ${CI:-} == "true" ]]; then
    refuse "the signed-in subscription is not the one you named."
  fi
  refuse "the signed-in subscription is '$current_name', not the one you named."
fi
if [[ ${CI:-} == "true" ]]; then
  echo "Subscription matches the one you named." >&2
else
  echo "Subscription in use: $current_name" >&2
fi

# Guard 4: teardown deletes what is in the group, so start only on an empty one.
if ! exists=$(az group exists --name "$SVC_RG" --only-show-errors 2>/dev/null); then
  refuse "cannot check whether $SVC_RG exists."
fi
if [[ $exists == "true" ]]; then
  if ! held=$(az resource list -g "$SVC_RG" --query "length(@)" -o tsv --only-show-errors 2>/dev/null); then
    refuse "cannot list what $SVC_RG holds."
  fi
  [[ $held == "0" ]] || refuse "$SVC_RG already holds $held resource(s). Nothing was changed or deleted. If a lost run left them, run: infra/tests/azure/teardown.sh $service $location $suffix <subscription> --keep-group --remove-leftovers"
fi

# Guard 5: a node group already there was not made by this run, and one that
# cannot be read now could not be confirmed gone later.
if [[ -n ${SVC_NODE_GROUP:-} ]]; then
  case $(az group exists --name "$SVC_NODE_GROUP" --only-show-errors 2>/dev/null) in
    false) ;;
    true) refuse "the node resource group $SVC_NODE_GROUP already exists. This run did not make it. Nothing was changed or deleted." ;;
    *) refuse "cannot check whether $SVC_NODE_GROUP exists, so its removal could not be confirmed. The signed-in identity needs to read resource groups in the subscription." ;;
  esac
fi

# Never inherit an earlier run's state, plans, inputs or decisions.
umask 077
mkdir -p "$WORK" || refuse "cannot create a private work directory."
entries=$(ls -A "$WORK") || refuse "cannot verify work directory contents."
[[ $(cd "$WORK" && pwd -P) == "$WORK" && -z $entries ]] || refuse "use a fresh, empty work directory."
chmod 700 "$WORK" || refuse "cannot protect the work directory."
[[ $exists == true || $exists == false ]] || refuse "cannot establish group ownership."
if [[ $exists == true ]]; then keep_group=1; fi
cd "$REPO" || exit 2

if [[ -x $REPO/.venv/bin/python ]]; then PY=$REPO/.venv/bin/python; else PY=python3; fi
if command -v checkov >/dev/null 2>&1; then CHECKOV=checkov; else CHECKOV=$REPO/.venv/bin/checkov; fi

RG_NAME=$SVC_RG
# A kit runs an example by default. A kit that runs a root elsewhere under
# infra/terraform sets SVC_TF_SOURCE in service.sh, such as
# environments/reference-landing-zone. The copy is named for the service, in the
# same parent folder, so the ../../modules path in the root still resolves.
SVC_TF_SOURCE=${SVC_TF_SOURCE:-examples/$service}
TF_COPY_PARENT=$(dirname "$SVC_TF_SOURCE")
TFDIR="$WORK/terraform/$TF_COPY_PARENT/$service"
OPA_DATA="$REPO/infra/policy-as-code/opa"

RESULTS=""
REPORT_CASES=()
AZURE_EVIDENCE=""
RUN_START=""
OWNED_RUN=0
FAILED=0
FINDINGS=0
CREATED=0
APPLIED=0
SKIP_PROOF=0
OWN_ID=""
INTERRUPTED=0
CLEANED=0
PLAN_N=""
HOLD=0
PREFLIGHT=""
PREPARED=""
ORIGINAL=""
VARS=()

# Scope and dependency proof are external to the plan. Variable values travel
# over a private pipe and never appear in the decision summary.
guard() {
  printf '%s\0' "$current_id" "$OWN_ID" ${VARS[@]+"${VARS[@]}"} |
    python3 "$REPO/scripts/plan_guard.py" "$1" "$service" "$WORK" "$TFDIR" "$RG_NAME" \
      "$CHECKOV" "$PREFLIGHT" "$PREPARED" "$ORIGINAL" "$keep_group" "${2:-}"
}

# No policy receipt is accepted from disk. Re-evaluate the exact saved file
# even on a busy-server retry, then call Terraform without another planning step.
guarded_apply() {
  local op=$1 plan=$2 log=$3 digest
  shift 3
  HOLD=1
  if ! digest=$(guard "$op" "$plan") || [[ ! $digest =~ ^[a-f0-9]{64}$ ]] ||
    ! python3 -c 'import hashlib, pathlib, sys
path = pathlib.Path(sys.argv[1])
if path.is_symlink() or not path.is_file():
    sys.exit(1)
with path.open("rb") as stream:
    sys.exit(hashlib.file_digest(stream, "sha256").hexdigest() != sys.argv[2])' "$plan" "$digest"; then
    record guard "$op" FAIL "saved plan refused. No apply or fallback deletion."
    return 1
  fi
  if [[ $op == create ]]; then ORIGINAL=$digest; fi
  HOLD=0
  tfq "$log" apply "$@" "$plan"
}

record() { # step name status note
  printf 'STEP %s %s: %s - %s\n' "$1" "$2" "$3" "$4"
  RESULTS="${RESULTS}| $1 | $2 | $3 | $4 |"$'\n'
  REPORT_CASES+=("$1" "$2" "$3" "$4")
  case $3 in
    FAIL) FAILED=1 ;;
    FINDING) FINDINGS=1 ;;
  esac
}

show_tail() { tail -n 15 "$1" | scrub >&2; }

# CI runners get coloured Terraform output, and the colour codes sit inside the
# lines this script reads, such as "Plan: N to add".
export TF_CLI_ARGS_init=-no-color TF_CLI_ARGS_plan=-no-color TF_CLI_ARGS_apply=-no-color
export TF_CLI_ARGS_destroy=-no-color TF_CLI_ARGS_output=-no-color
tf() { terraform -chdir="$TFDIR" "$@"; }
# Redirect inside the function, not on the call. Bash 3.2 (macOS) skips the
# INT trap when a function call carries a redirection and Ctrl-C arrives.
tfq() { local log=$1; shift; terraform -chdir="$TFDIR" "$@" >"$log" 2>&1; }
tfshow() { local out=$1 err=$2; shift 2; terraform -chdir="$TFDIR" show -json "$@" >"$out" 2>"$err"; }

as_built() { # output-file evidence-file
  if [[ -n ${AS_BUILT_COMMAND:-} ]]; then
    "$AS_BUILT_COMMAND" "$service" --terraform-dir "$TFDIR" --evidence "$2" >"$1" 2>&1
  else
    local options=()
    if [[ $service == container-registry && ${AAC_ACR_PRIVATE_ENDPOINT:-0} == 0 ]]; then
      options=(--registry-only)
    fi
    "$PY" "$REPO/scripts/check_as_built.py" "$service" --terraform-dir "$TFDIR" --evidence "$2" ${options[@]+"${options[@]}"} >"$1" 2>&1
  fi
}

# ---------------------------------------------------------------- step 1
step1() {
  local log=$WORK/step1.log out rc tag
  # Set this before the call. A signal while prerequisites.sh runs leaves the
  # group made but this script unaware, so cleanup would skip teardown.sh.
  # teardown.sh exits 0 for a missing group and refuses one without the tag.
  CREATED=1
  RUN_START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  out=$("$KIT/prerequisites.sh" "$service" "$location" "$suffix" "$expected" 2>"$log")
  rc=$?
  if ((rc != 0)); then
    # If the group exists and is not ours, prerequisites.sh refused it. Leave it
    # alone and do not tell the person to delete it.
    if tag=$(az group show --name "$RG_NAME" --query "tags.\"created-by\"" -o tsv --only-show-errors 2>/dev/null) && [[ $tag != "$SVC_MARKER" ]]; then
      CREATED=0
    fi
    show_tail "$log"
    record 1 prerequisites FAIL "prerequisites.sh stopped. It made nothing it did not tag."
    return 1
  fi
  eval "$out"
  OWNED_RUN=1
  if ! grep -q 'Prerequisites are ready\.' "$log"; then
    record 1 prerequisites FAIL "the script did not end with 'Prerequisites are ready.'"
    return 1
  fi
  if ! svc_check_prerequisites; then
    if ((!FAILED)); then
      record 1 prerequisites FAIL "the service prerequisites could not be prepared."
    fi
    return 1
  fi
}

# ---------------------------------------------------------------- step 2
# SVC_EXTRA_MODULES: other modules the example calls, as <domain>/<service>.
copy_extra_modules() {
  local extra
  for extra in ${SVC_EXTRA_MODULES:-}; do
    mkdir -p "$WORK/terraform/modules/${extra%/*}" &&
      rsync -a --exclude=tests --exclude=.terraform "$REPO/infra/terraform/modules/$extra" "$WORK/terraform/modules/${extra%/*}/" || return 1
  done
}

# SVC_LOCAL_STATE=1: the example declares a remote backend whose settings a test
# does not have. The test's copy drops that block and keeps its state in the work
# directory. Only the copy changes, never the repository file.
use_local_state() {
  local file=$TFDIR/main.tf
  sed '/^[[:space:]]*backend "azurerm" {}[[:space:]]*$/d' "$file" >"$file.new" && mv "$file.new" "$file" || return 1
  ! grep -q 'backend "' "$file"
}

step2() {
  local log=$WORK/step2.log
  mkdir -p "$WORK/terraform/$TF_COPY_PARENT" "$WORK/terraform/modules/${SVC_MODULE%/*}"
  if ! { rsync -a --exclude=tests --exclude=.terraform "$REPO/infra/terraform/$SVC_TF_SOURCE/" "$TFDIR/" &&
    rsync -a --exclude=tests --exclude=.terraform "$REPO/infra/terraform/modules/$SVC_MODULE" "$WORK/terraform/modules/${SVC_MODULE%/*}/" &&
    copy_extra_modules &&
    { [[ -z ${SVC_LOCAL_STATE:-} ]] || use_local_state; }; } >"$log" 2>&1; then
    show_tail "$log"
    record 2 plan FAIL "copying the code failed."
    return 1
  fi
  if ! TF_VAR_subscription_id=$(az account show --query id -o tsv --only-show-errors 2>/dev/null) || [[ -z $TF_VAR_subscription_id ]]; then
    record 2 plan FAIL "az account show could not read the subscription ID."
    return 1
  fi
  if [[ $current_id != "$TF_VAR_subscription_id" ]]; then
    HOLD=1
    record 2 plan FAIL "the subscription changed."
    return 1
  fi
  export TF_VAR_subscription_id
  if ! svc_vars; then
    record 2 plan FAIL "test inputs could not be prepared."
    return 1
  fi
  if ! tfq "$WORK/step2-init.log" init -lockfile=readonly || ! grep -q 'successfully initialized' "$WORK/step2-init.log"; then
    show_tail "$WORK/step2-init.log"
    record 2 plan FAIL "terraform init did not report success."
    return 1
  fi
  if ! PREPARED=$(guard prepare) || [[ ! $PREPARED =~ ^[a-f0-9]{64}$ ]]; then
    HOLD=1
    record 2 plan FAIL "cannot bind the effective inputs and runtime."
    return 1
  fi
  if ! tfq "$WORK/step2-plan.log" plan "${VARS[@]}" -out="$WORK/plan.tfplan"; then
    show_tail "$WORK/step2-plan.log"
    record 2 plan FAIL "terraform plan failed."
    return 1
  fi
  PLAN_N=$(sed -n 's/.*Plan: \([0-9][0-9]*\) to add, 0 to change, 0 to destroy\..*/\1/p' "$WORK/step2-plan.log" | head -n 1)
  if [[ -z $PLAN_N ]]; then
    show_tail "$WORK/step2-plan.log"
    record 2 plan FAIL "the plan did not end with 'Plan: N to add, 0 to change, 0 to destroy.'"
    return 1
  fi
  if ! tfshow "$WORK/plan.json" "$WORK/step2-show.log" "$WORK/plan.tfplan"; then
    record 2 plan FAIL "terraform show -json failed."
    return 1
  fi
  record 2 plan PASS "init succeeded and the plan adds $PLAN_N resources with no change or destroy."
}

# ---------------------------------------------------------------- step 3
step3() {
  local type rc passed failed count=0
  # azapi resources all share one Terraform type, so name them by their ARM type.
  if ! jq -r '.resource_changes[] | if .type == "azapi_resource" then "azapi_resource:" + ((.change.after.type // "") | split("@")[0]) else .type end' "$WORK/plan.json" | sort | uniq -c >"$WORK/step3-types.log" 2>&1; then
    record 3 policy-checks FAIL "could not read resource types from the plan."
    return 1
  fi
  for type in $SVC_PLAN_TYPES; do
    count=$((count + 1))
    if ! grep -q " $type\$" "$WORK/step3-types.log"; then
      record 3 policy-checks FAIL "the plan has no $type, so the policy checks would prove nothing. Not applying."
      return 1
    fi
  done
  opa eval --input "$WORK/plan.json" --data "$OPA_DATA" --fail-defined 'data[_].guardrails.deny[_]' >"$WORK/step3-opa.log" 2>&1
  rc=$?
  if ((rc != 0)); then
    show_tail "$WORK/step3-opa.log"
    record 3 policy-checks FAIL "OPA denied the plan or failed (exit $rc). Not applying."
    return 1
  fi
  "$CHECKOV" -f "$WORK/plan.json" --framework terraform_plan \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/aks/checks" \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/postgresql/checks" \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/event-hubs/checks" \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/acr" \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/vnet/checks" \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/key-vault/checks" \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/log-analytics/checks" \
    --external-checks-dir "$REPO/infra/policy-as-code/checkov/managed-identity/checks" \
    --check 'CKV_AAC_*' --skip-download >"$WORK/step3-checkov.log" 2>&1
  rc=$?
  passed=$(sed -n 's/.*Passed checks: \([0-9][0-9]*\).*/\1/p' "$WORK/step3-checkov.log" | head -n 1)
  failed=$(sed -n 's/.*Failed checks: \([0-9][0-9]*\).*/\1/p' "$WORK/step3-checkov.log" | head -n 1)
  if ((rc != 0)) || [[ -z $passed || -z $failed ]] || ((failed != 0 || passed == 0)); then
    show_tail "$WORK/step3-checkov.log"
    record 3 policy-checks FAIL "Checkov failed, reported failed checks, or passed none (exit $rc). Not applying."
    return 1
  fi
  record 3 policy-checks PASS "all $count expected resource types are in the plan, OPA denied nothing, Checkov passed $passed checks and failed 0."
}

# ---------------------------------------------------------------- step 4
step4() {
  local log=$WORK/step4.log added
  APPLIED=1
  # SVC_APPLY_ARGS: extra terraform apply options a service sets in service.sh.
  # Unset for most services, so they apply as before.
  if ! guarded_apply create "$WORK/plan.tfplan" "$log" ${SVC_APPLY_ARGS[@]+"${SVC_APPLY_ARGS[@]}"}; then
    if ((HOLD)); then return 1; fi
    show_tail "$log"
    # A service that defines svc_wait_ready gets one retry when Azure said the
    # server was busy. The saved plan is stale after a partial apply, so plan
    # again. The new plan may only add: it finishes the approved plan and
    # never changes or destroys anything. A second failure is a FAIL.
    if declare -F svc_wait_ready >/dev/null && grep -q 'ServerIsBusy' "$log"; then
      svc_wait_ready 4 apply || return 1
      echo "The apply hit ServerIsBusy. The server is Ready again, so the kit plans and applies once more."
      log=$WORK/step4-retry.log
      if ! tfq "$WORK/step4-retry-plan.log" plan "${VARS[@]}" -out="$WORK/apply-retry.tfplan" ||
        ! grep -Eq 'Plan: [0-9]+ to add, 0 to change, 0 to destroy\.' "$WORK/step4-retry-plan.log"; then
        show_tail "$WORK/step4-retry-plan.log"
        record 4 apply FAIL "terraform apply failed with ServerIsBusy, and the retry plan failed or was not add-only."
        return 1
      fi
      PLAN_N=$(sed -n 's/.*Plan: \([0-9][0-9]*\) to add, 0 to change, 0 to destroy\..*/\1/p' "$WORK/step4-retry-plan.log" | head -n 1)
      if ! guarded_apply retry "$WORK/apply-retry.tfplan" "$log" ${SVC_APPLY_ARGS[@]+"${SVC_APPLY_ARGS[@]}"}; then
        if ((HOLD)); then return 1; fi
        show_tail "$log"
        record 4 apply FAIL "terraform apply failed, and failed again on one retry. Teardown will destroy what was made."
        return 1
      fi
    else
      record 4 apply FAIL "terraform apply failed. Teardown will destroy what was made."
      return 1
    fi
  fi
  added=$(sed -n 's/.*Apply complete! Resources: \([0-9][0-9]*\) added, 0 changed, 0 destroyed\..*/\1/p' "$log" | head -n 1)
  if [[ $added != "$PLAN_N" ]]; then
    record 4 apply FAIL "apply did not end with the same added count as the plan."
    return 1
  fi
  tfq "$WORK/step4-output.log" output
  local name
  for name in $SVC_OUTPUTS; do
    if ! grep -Eq "^$name " "$WORK/step4-output.log"; then
      record 4 apply FAIL "terraform output does not show all of: $SVC_OUTPUTS."
      return 1
    fi
  done
  record 4 apply PASS "applied $added resources and the outputs are present."
}

# ---------------------------------------------------------------- step 5
step5() {
  if [[ $service == container-registry && ${AAC_ACR_PRIVATE_ENDPOINT:-0} == 1 ]]; then
    svc_wait_endpoint_approval || return 1
    before_change before-proof || return 1
  fi
  if ! as_built "$WORK/step5-as-built.log" "$WORK/as-built.md"; then
    show_tail "$WORK/step5-as-built.log"
    record 5 as-built FAIL "check_as_built.py did not exit 0."
    return 1
  fi
  if ! svc_check_every 2>"$WORK/step5-every.log"; then
    show_tail "$WORK/step5-every.log"
    record 5 as-built FAIL "$SVC_EVERY_FAILURE"
    return 1
  fi
  record 5 as-built PASS "every as-built check it covers passed. See the evidence below for any not checked."
}

# ---------------------------------------------------------------- policy step
# A kit with SVC_POLICY_DIR set (a folder under infra/policy-as-code/azure-policy)
# makes each definition in it, assigns it to the kit's group only, starts one scan
# and reads what Azure says about the kit's resources. A resource Azure calls
# NonCompliant is a FINDING. The assignments and definitions are removed before
# the next step, and again on exit if the run stops part way. The step is off
# unless AAC_POLICY_RUN=1, because it writes at subscription scope, which the
# test identity cannot do and must not be given. The owner runs it.
POLICY_MADE=()
SCAN_PID=""
POLICY_WAIT=${POLICY_WAIT:-900}
POLICY_POLL=${POLICY_POLL:-15}
# Every name carries this run's token, so a result can only come from this run's
# assignments, and a definition made by anyone else is never touched.
POLICY_TOKEN=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')
[[ $POLICY_TOKEN =~ ^[0-9a-f]{8}$ ]] || refuse "could not make a random token for the policy names."
# Checked at the start so a typo cannot waste a run.
if [[ ${AAC_POLICY_RUN:-0} == 1 ]]; then
  [[ $POLICY_WAIT =~ ^[1-9][0-9]{0,3}$ && $POLICY_WAIT -le 7200 ]] || refuse "POLICY_WAIT must be a whole number of seconds from 1 to 7200."
  [[ $POLICY_POLL =~ ^[1-9][0-9]{0,2}$ && $POLICY_POLL -le 300 ]] || refuse "POLICY_POLL must be a whole number of seconds from 1 to 300."
fi

# Only a confirmed not-found counts as absent, matched on the error code. Any other
# answer from Azure, such as a throttle or a denial, leaves the item in POLICY_MADE.
policy_not_found() {
  grep -Eq '\((PolicyDefinitionNotFound|PolicyAssignmentNotFound|ResourceNotFound)\)|Code: (PolicyDefinitionNotFound|PolicyAssignmentNotFound|ResourceNotFound)$' <<<"$1"
}

# Delete only what carries this run's token in its metadata, then list by that token
# and fail if anything of ours is still there.
policy_cleanup() {
  local made kind out left=0 scope="/subscriptions/$current_id/resourceGroups/$RG_NAME" args leftover
  for kind in assignment definition; do
    for made in ${POLICY_MADE[@]+"${POLICY_MADE[@]}"}; do
      args=(--name "$made" --subscription "$current_id")
      if [[ $kind == assignment ]]; then args+=(--scope "$scope"); fi
      if ! out=$(az policy "$kind" show "${args[@]}" --query metadata.aac_run -o tsv --only-show-errors 2>&1); then
        policy_not_found "$out" || left=1
        continue
      fi
      if [[ $out != "$POLICY_TOKEN" ]]; then
        left=1
        continue
      fi
      az policy "$kind" delete "${args[@]}" --only-show-errors 2>&1 | scrub >>"$WORK/policy-cleanup.log" || left=1
    done
  done
  if ((left)); then
    tail -n 5 "$WORK/policy-cleanup.log" 2>/dev/null >&2
    return 1
  fi
  if ((${#POLICY_MADE[@]})); then
    if ! leftover=$(
      az policy definition list --subscription "$current_id" --query "[?metadata.aac_run=='$POLICY_TOKEN'].name" -o tsv --only-show-errors 2>&1 || exit 1
      az policy assignment list --subscription "$current_id" --scope "$scope" --query "[?metadata.aac_run=='$POLICY_TOKEN'].name" -o tsv --only-show-errors 2>&1 || exit 1
    ) || [[ -n $leftover ]]; then
      echo "Policy items may remain for token $POLICY_TOKEN: $(tr '\n' ' ' <<<"$leftover" | scrub)" >&2
      return 1
    fi
  fi
  POLICY_MADE=()
}

# Stop a scan still running in the background. Safe to call when there is none.
policy_stop_scan() {
  if [[ -n $SCAN_PID ]]; then
    local tries=0
    kill "$SCAN_PID" 2>/dev/null
    while kill -0 "$SCAN_PID" 2>/dev/null && ((tries < 5)); do
      sleep 1
      tries=$((tries + 1))
    done
    if kill -0 "$SCAN_PID" 2>/dev/null; then
      kill -9 "$SCAN_PID" 2>/dev/null
      echo "The policy scan ignored SIGTERM and had to be killed." >&2
    fi
    wait "$SCAN_PID" 2>/dev/null
    SCAN_PID=""
  fi
}

# One read of the states for an assignment. Prints "<count> <state>" lines.
# The error text goes to a log, never away.
policy_read() {
  local out
  out=$(az policy state list --subscription "$current_id" --resource-group "$RG_NAME" \
    --filter "policyAssignmentName eq '$1'" --query "[].complianceState" -o tsv --only-show-errors 2>"$WORK/policy-state.log") || return 1
  sort <<<"$out" | grep -v '^$' | uniq -c | tr -s ' ' | sed 's/^ //'
}

step_policy() {
  [[ -n ${SVC_POLICY_DIR:-} ]] || return 0
  if [[ ${AAC_POLICY_RUN:-0} != 1 ]]; then
    record 5c policy SKIP "off by default. The owner runs it with AAC_POLICY_RUN=1 and Resource Policy Contributor at subscription scope. See the kit README."
    return 0
  fi
  local file gr name scope="/subscriptions/$current_id/resourceGroups/$RG_NAME" start waited out files
  local line states results="" bad=0 made=0 note total rows=0 rc settled mode
  files=("$REPO/infra/policy-as-code/azure-policy/$SVC_POLICY_DIR"/GR-*.json)
  if [[ ! -e ${files[0]} ]]; then
    record 5c policy FAIL "no definitions found in $SVC_POLICY_DIR."
    return 1
  fi
  for file in "${files[@]}"; do
    gr=$(basename "$file" | cut -d- -f1-2)
    name="aactest-$code-$service-$gr-$POLICY_TOKEN"
    if ! jq -c '.properties.policyRule' "$file" >"$WORK/policy-rule.json" ||
      ! jq -c '.properties.parameters // {}' "$file" >"$WORK/policy-params.json" ||
      ! mode=$(jq -er '.properties.mode' "$file"); then
      record 5c policy FAIL "$gr: the definition file could not be read."
      policy_cleanup
      return 1
    fi
    # Refuse a name that is already taken, and a name that cannot be checked.
    if out=$(az policy definition show --name "$name" --subscription "$current_id" --only-show-errors 2>&1); then
      record 5c policy FAIL "$gr: a definition of that name already exists. Nothing further was changed."
      policy_cleanup
      return 1
    elif ! policy_not_found "$out"; then
      record 5c policy FAIL "$gr: Azure could not say whether the definition name is free. Nothing further was changed."
      policy_cleanup
      return 1
    fi
    # Cleanup only removes what carries this run's token, so listing it before the write is safe.
    POLICY_MADE+=("$name")
    if ! az policy definition create --name "$name" --subscription "$current_id" --mode "$mode" \
      --rules "$WORK/policy-rule.json" --params "$WORK/policy-params.json" \
      --metadata aac_run="$POLICY_TOKEN" aac_marker="$SVC_MARKER" --only-show-errors 2>&1 | scrub >"$WORK/policy-$gr.log"; then
      show_tail "$WORK/policy-$gr.log"
      if grep -q AuthorizationFailed "$WORK/policy-$gr.log"; then
        record 5c policy FAIL "$gr could not be defined. The owner needs Resource Policy Contributor at subscription scope."
      else
        record 5c policy FAIL "$gr could not be defined."
      fi
      # The write may have landed even though the call failed, so look again after a pause.
      sleep "${POLICY_RETRY_PAUSE:-5}"
      policy_cleanup
      return 1
    fi
    if ! az policy assignment create --name "$name" --subscription "$current_id" --policy "$name" --scope "$scope" \
      --metadata aac_run="$POLICY_TOKEN" aac_marker="$SVC_MARKER" --only-show-errors 2>&1 | scrub >>"$WORK/policy-$gr.log"; then
      show_tail "$WORK/policy-$gr.log"
      record 5c policy FAIL "$gr could not be assigned to the kit's group."
      policy_cleanup
      return 1
    fi
    made=$((made + 1))
  done
  # Wait for the scan to finish before reading anything, and stop it at the deadline.
  start=$(date +%s)
  az policy state trigger-scan --subscription "$current_id" --resource-group "$RG_NAME" --only-show-errors >"$WORK/policy-scan.log" 2>&1 &
  SCAN_PID=$!
  while kill -0 "$SCAN_PID" 2>/dev/null; do
    if (($(date +%s) - start >= POLICY_WAIT)); then
      policy_stop_scan
      record 5c policy FAIL "the policy scan did not finish in ${POLICY_WAIT}s."
      policy_cleanup
      return 1
    fi
    sleep 1
  done
  wait "$SCAN_PID"
  rc=$?
  SCAN_PID=""
  if ((rc)); then
    show_tail "$WORK/policy-scan.log"
    record 5c policy FAIL "the policy scan failed."
    policy_cleanup
    return 1
  fi
  # One loop for every assignment, on one clock. A read counts only when the same
  # non-empty answer comes twice, one poll apart, so a half-finished scan is not accepted.
  for name in "${POLICY_MADE[@]}"; do rm -f "$WORK/policy-prev-$name" "$WORK/policy-final-$name"; done
  while :; do
    settled=1
    for name in "${POLICY_MADE[@]}"; do
      [[ -e $WORK/policy-final-$name ]] && continue
      if states=$(policy_read "$name"); then
        if [[ -n $states && -e $WORK/policy-prev-$name && $states == "$(cat "$WORK/policy-prev-$name")" ]]; then
          printf '%s\n' "$states" >"$WORK/policy-final-$name"
          continue
        fi
        printf '%s\n' "$states" >"$WORK/policy-prev-$name"
      elif grep -q AuthorizationFailed "$WORK/policy-state.log"; then
        show_tail "$WORK/policy-state.log"
        record 5c policy FAIL "Azure refused to list the policy states. The owner needs Reader or Resource Policy Contributor on the subscription."
        policy_cleanup
        return 1
      fi
      settled=0
    done
    ((settled)) && break
    if (($(date +%s) - start >= POLICY_WAIT)); then break; fi
    sleep "$POLICY_POLL"
  done
  waited=$(($(date +%s) - start))
  [[ -s $WORK/policy-state.log ]] && show_tail "$WORK/policy-state.log"
  for name in "${POLICY_MADE[@]}"; do
    states=""
    [[ -e $WORK/policy-final-$name ]] && states=$(cat "$WORK/policy-final-$name")
    # Allowlist: only the exact states Compliant and NonCompliant are understood.
    local unknown=0 noncompliant=0
    total=0
    while read -r rc line; do
      [[ -n $line ]] || continue
      total=$((total + rc))
      case $line in
        Compliant) ;;
        NonCompliant) noncompliant=1 ;;
        *) unknown=1 ;;
      esac
    done <<<"$states"
    if ((total > rows)); then rows=$total; fi
    if [[ -z $states ]] || ((unknown)); then
      results+="$name: no usable result (${states:-none}) after ${waited}s; "
      bad=2
    else
      results+="$name: $(tr '\n' ' ' <<<"$states")(${waited}s); "
      if ((noncompliant && bad == 0)); then bad=1; fi
    fi
  done
  if ! policy_cleanup; then
    record 5c policy FAIL "a policy assignment or definition could not be removed, is not ours, or is still listed. Check the subscription."
    return 1
  fi
  note="Azure evaluated $made definitions on $rows resources in this group. ${results%; }."
  case $bad in
    0) record 5c policy PASS "$note Every resource it covers is Compliant. The wrong-resource half is not run here." ;;
    1) record 5c policy FINDING "$note The definition or the example is wrong." ;;
    *)
      record 5c policy FAIL "$note"
      return 1
      ;;
  esac
}

# ---------------------------------------------------------------- step 6
# svc_step6 in <service>/service.sh.

# ---------------------------------------------------------------- step 7
step7() {
  local value rc
  value=$(svc_drift_change 2>"$WORK/step7-update.log")
  # Azure may accept a change and store something else, so read what it stored.
  if [[ $value != "$SVC_DRIFT_VALUE" ]]; then
    show_tail "$WORK/step7-update.log"
    record 7 drift FAIL "the manual change to $SVC_DRIFT_WHAT did not take."
    return 1
  fi
  tfq "$WORK/step7-plan.log" plan "${VARS[@]}" -detailed-exitcode
  rc=$?
  if ((rc != 2)) || ! grep -q "$SVC_DRIFT_ATTRIBUTE" "$WORK/step7-plan.log"; then
    record 7 drift FAIL "the plan did not show the drift (exit $rc, expected 2)."
    return 1
  fi
  as_built "$WORK/step7-as-built.log" "$WORK/as-built-drift.md"
  rc=$?
  if ((rc == 0)) || ! grep -Eq "$SVC_DRIFT_REQUIREMENT \| failed" "$WORK/step7-as-built.log"; then
    record 7 drift FAIL "the as-built check did not fail $SVC_DRIFT_REQUIREMENT on the drift."
    return 1
  fi
  if ! tfq "$WORK/step7-fix-plan.log" plan "${VARS[@]}" -out="$WORK/fix.tfplan" || ! grep -q '1 to change, 0 to destroy' "$WORK/step7-fix-plan.log"; then
    record 7 drift FAIL "the fix plan did not show '1 to change, 0 to destroy'."
    return 1
  fi
  if ! guarded_apply repair "$WORK/fix.tfplan" "$WORK/step7-fix-apply.log"; then
    record 7 drift FAIL "applying the fix failed."
    return 1
  fi
  tfq "$WORK/step7-after-plan.log" plan "${VARS[@]}" -detailed-exitcode
  rc=$?
  if ((rc != 0)); then
    record 7 drift FAIL "the plan after the fix was not clean (exit $rc)."
    return 1
  fi
  if ! as_built "$WORK/step7-after-as-built.log" "$WORK/as-built-after-fix.md"; then
    record 7 drift FAIL "the as-built check still fails after the fix."
    return 1
  fi
  if ! svc_check_every 2>"$WORK/step7-every.log"; then
    record 7 drift FAIL "$SVC_EVERY_FAILURE"
    return 1
  fi
  record 7 drift PASS "drift was detected by plan and as-built ($SVC_DRIFT_REQUIREMENT), then fixed and both were clean."
}

# ---------------------------------------------------------------- step 8
# Child resources inherit the Event Hubs namespace lock, and Terraform does not
# delete them after the lock, so Azure refuses a destroy while the lock is there.
# Remove the lock first. Skip that when the state holds no lock, so a failed apply
# is not completed during teardown.
destroy_resources() {
  local held plan=$WORK/destroy.tfplan done_note="terraform destroyed everything."
  held=$(tf state list 2>/dev/null) || { record 8c destroy FAIL "cannot read state before teardown."; return 1; }
  if ((SVC_HAS_LOCK)) && [[ $held == *azurerm_management_lock.* ]]; then
    plan=$WORK/destroy-unlocked.tfplan
    done_note="removed the lock, then terraform destroyed everything."
    # Lock removal has separate authority. Never continue after a refusal.
    if ! { tfq "$WORK/step8-unlock-plan.log" plan "${VARS[@]}" -var lock=null -out="$WORK/unlock.tfplan" &&
      guarded_apply unlock "$WORK/unlock.tfplan" "$WORK/step8-unlock-apply.log"; }; then
      HOLD=1
      record 8c destroy FAIL "lock removal stopped. Check its current state before recovery."
      return 1
    fi
    if ! tfq "$WORK/step8-destroy2-plan.log" plan -destroy "${VARS[@]}" -var lock=null -out="$plan"; then
      show_tail "$WORK/step8-destroy2-plan.log"
      record 8c destroy FAIL "the destroy plan without the lock failed."
      return 1
    fi
  fi
  # A service that Azure keeps busy after a change (PostgreSQL) defines
  # svc_wait_ready. Wait for it before the destroy and, if the destroy still
  # fails, wait again and retry once with a fresh destroy plan. A second failure
  # is a FAIL: nothing hides it.
  if declare -F svc_wait_ready >/dev/null; then
    svc_wait_ready 8c destroy || return 1
  fi
  if ! guarded_apply destroy "$plan" "$WORK/step8-destroy.log"; then
    if ((HOLD)); then return 1; fi
    show_tail "$WORK/step8-destroy.log"
    if declare -F svc_wait_ready >/dev/null && svc_wait_ready 8c destroy; then
      echo "The destroy failed. The server is Ready again, so the kit plans and tries the destroy once more."
      if tfq "$WORK/step8-destroy-retry-plan.log" plan -destroy "${VARS[@]}" -out="$WORK/destroy-retry.tfplan" &&
        guarded_apply destroy-retry "$WORK/destroy-retry.tfplan" "$WORK/step8-destroy-retry.log"; then
        done_note="$done_note The first destroy failed and the retry worked."
      else
        if ((HOLD)); then return 1; fi
        show_tail "$WORK/step8-destroy-retry.log"
        record 8c destroy FAIL "terraform destroy failed, and failed again on one retry."
        return 1
      fi
    else
      # svc_wait_ready records its own FAIL when the server is never Ready.
      declare -F svc_wait_ready >/dev/null || record 8c destroy FAIL "terraform destroy failed."
      return 1
    fi
  fi
  held=$(tf state list 2>/dev/null) || { record 8c destroy FAIL "cannot verify empty state."; return 1; }
  if [[ -n $held ]]; then
    record 8c destroy FAIL "terraform state list still shows resources."
    return 1
  fi
  record 8c destroy PASS "$done_note"
}

terraform_teardown() {
  local proof=1
  if ((!SVC_TF_DESTROY)); then
    # Delete only the one resource this run's own state holds, by its ID.
    if ! tfshow "$WORK/state-show.json" "$WORK/step8-state.log"; then
      record 8c destroy FAIL "terraform show could not read the state, so nothing is deleted."
      return 1
    fi
    # The first type in SVC_PLAN_TYPES is the resource under test. Others, such as a
    # diagnostic setting, go with it when the group is deleted.
    OWN_ID=$(jq -r --arg type "${SVC_PLAN_TYPES%% *}" '[.. | objects | select(.mode? == "managed" and .type? == $type) | .values.id] | if length == 1 then .[0] else empty end' "$WORK/state-show.json")
    if [[ -n $OWN_ID ]]; then
      record 8c destroy SKIP "Terraform may not destroy this resource (prevent_destroy). teardown.sh deletes it."
    else
      record 8c destroy SKIP "this run's Terraform state holds no resource, so it deletes none."
    fi
    return 0
  fi
  if ((FAILED || SKIP_PROOF || INTERRUPTED)); then proof=0; fi
  if ! tfq "$WORK/step8-plan.log" plan -destroy "${VARS[@]}" -out="$WORK/destroy.tfplan"; then
    show_tail "$WORK/step8-plan.log"
    record 8a destroy-plan FAIL "the destroy plan failed. Stop and review ownership before authorised recovery."
    return 1
  fi
  if ((proof)); then
    svc_destroy_proof || return 1
    if ((FAILED)); then HOLD=1; return 1; fi
  fi
  destroy_resources
}

# ---------------------------------------------------------------- teardown and evidence
write_evidence() {
  local file=$WORK/evidence.md
  {
    echo "# $SVC_TITLE test evidence"
    echo
    echo "- Date: $(date +%Y-%m-%d)"
    echo "- Commit: $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)"
    echo "- Region: $location"
    echo "- Service: $service"
    echo
    echo "| Step | Name | Result | Note |"
    echo "| --- | --- | --- | --- |"
    printf '%s' "$RESULTS"
    echo
    echo "## Azure Activity Log and cost"
    echo
    printf '%s\n' "$AZURE_EVIDENCE"
    echo
    if [[ -s $WORK/decisions.jsonl ]]; then
      echo "## Saved plan decisions"
      echo
      echo 'See decisions.jsonl in the private work directory for operation, revision, checks and holds.'
      echo
    fi
    echo "## As-built output"
    echo
    if [[ -f $WORK/as-built.md ]]; then
      cat "$WORK/as-built.md"
    else
      echo "Not run."
    fi
  } >"$file"
  if grep -Eiq '/subscriptions/|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}' "$file"; then
    rm -f "$file"
    echo "evidence.md held an Azure ID or GUID, so it was removed. Read the step logs in the work directory." >&2
    FAILED=1
    return 1
  fi
  echo "Evidence: $file" >&2
}

cleanup() {
  local status=$? left code receipt teardown_confirmed=0
  trap '' INT TERM HUP
  ((CLEANED)) && return
  CLEANED=1
  if ((CREATED)); then
    echo "Teardown starts." >&2
    policy_stop_scan
    if ((${#POLICY_MADE[@]})) && ! policy_cleanup; then
      record 8f policy-cleanup FAIL "a policy assignment or definition may remain. Check the subscription."
    fi
    if ((APPLIED && !HOLD)) && ! terraform_teardown; then HOLD=1; fi
    if ((!HOLD)); then
      if ! receipt=$(guard group-cleanup) || [[ ! $receipt =~ ^[a-f0-9]{64}$ ]]; then HOLD=1; fi
    fi
    keep_args=()
    if ((keep_group)); then keep_args=(--keep-group); fi
    if [[ -n $OWN_ID ]]; then keep_args+=(--only "$OWN_ID"); fi
    if [[ $service == container-registry && ${AAC_ACR_PRIVATE_ENDPOINT:-0} == 1 && -n $OWN_ID ]]; then
      keep_args+=(--acr-receipts "$TFDIR" "$PREPARED" "$ORIGINAL")
      local input
      for input in "${VARS[@]}"; do keep_args+=(--guard-input "$input"); done
    fi
    if ((HOLD)); then
      record 8d delete-group FAIL "Recovery hold. No automatic deletion."
      echo "Recovery hold. Preserve the private state and logs. Have the owner reconcile IDs, locks and charges before any manual action." >&2
    elif "$KIT/teardown.sh" "$service" "$location" "$suffix" "$expected" ${keep_args[@]+"${keep_args[@]}"} \
      --guarded-work "$WORK" "$PREFLIGHT" "$CHECKOV" >"$WORK/step8-teardown.log" 2>&1; then
      :
    else
      show_tail "$WORK/step8-teardown.log"
      record 8d delete-group FAIL "teardown.sh stopped without deleting the group."
    fi
    if ((keep_group)); then
      left=$(az resource list -g "$RG_NAME" --query "length(@)" -o tsv --only-show-errors 2>/dev/null)
      if [[ $left == "0" ]]; then
        record 8d empty-group PASS "the group was kept and holds no resources."
        teardown_confirmed=1
      else
        record 8d empty-group FAIL "the kept group $RG_NAME is not empty or cannot be read."
        echo "WARNING: $RG_NAME still holds resources. List them: az resource list -g $RG_NAME" >&2
        echo "Only after separate ownership review and approval: infra/tests/azure/teardown.sh $service $location $suffix <subscription> --keep-group --remove-leftovers" >&2
      fi
    else
      left=$(az group exists --name "$RG_NAME" --only-show-errors 2>/dev/null)
    fi
    if ((keep_group)); then
      :
    elif [[ $left == "false" ]]; then
      record 8d delete-group PASS "az group exists prints false."
      teardown_confirmed=1
    else
      record 8d delete-group FAIL "the resource group $RG_NAME still exists."
      {
        echo "################################################################"
        echo "WARNING: the test resource group $RG_NAME STILL EXISTS and costs money."
        echo "Only after separate ownership review and approval: infra/tests/azure/teardown.sh $service $location $suffix <subscription> --remove-leftovers"
        echo "If that refuses, stop. Confirm ownership and obtain separate recovery authority."
        echo "################################################################"
      } >&2
    fi
    # Anything but a clear "false" fails. The kit never deletes this group.
    if [[ -n ${SVC_NODE_GROUP:-} ]]; then
      if [[ $(az group exists --name "$SVC_NODE_GROUP" --only-show-errors 2>/dev/null) == "false" ]]; then
        record 8e node-group PASS "the node resource group is gone."
      else
        record 8e node-group FAIL "the node resource group $SVC_NODE_GROUP still exists or cannot be checked."
        teardown_confirmed=0
        echo "WARNING: $SVC_NODE_GROUP may still exist and cost money. The kit does not delete it. Check that the cluster is gone, then look at the group." >&2
      fi
    fi
  fi
  if ((HOLD)); then
    AZURE_EVIDENCE="Activity Log and cost unavailable during a recovery hold. Charges can continue."
  elif ((OWNED_RUN)) && [[ -n $current_id && -n $RUN_START ]]; then
    if ! AZURE_EVIDENCE=$("$PY" "$KIT/run_evidence.py" collect "$WORK" "$current_id" "$RG_NAME" "$RUN_START" "$keep_group"); then
      AZURE_EVIDENCE="Activity Log and cost unavailable. Evidence collection stopped."
    fi
    if ((!teardown_confirmed)); then
      AZURE_EVIDENCE+=$'\nTeardown was not confirmed. Charges can continue.'
    fi
  else
    AZURE_EVIDENCE="Activity Log and cost unavailable. The run did not establish its Azure scope."
  fi
  printf '%s\n' "$AZURE_EVIDENCE"
  write_evidence
  code=0
  if ((FAILED)); then
    code=1
  elif ((FINDINGS)); then
    code=3
  fi
  if ((INTERRUPTED && code == 0)); then code=1; fi
  if ((status != 0 && code == 0 && !INTERRUPTED)); then code=1; fi
  if ! printf '%s\0' ${REPORT_CASES[@]+"${REPORT_CASES[@]}"} |
    "$PY" "$KIT/run_evidence.py" junit "$WORK" "$service" "$code"; then
    echo "JUnit evidence could not be written." >&2
    if ((code == 0)); then code=1; fi
  fi
  if ((code == 0)); then
    echo "RESULT: PASS" >&2
  elif ((code == 3)); then
    echo "RESULT: FINDING. The test found a defect. Read the FINDING lines." >&2
  else
    echo "RESULT: FAIL" >&2
  fi
  exit "$code"
}

trap cleanup EXIT
trap 'INTERRUPTED=1; FAILED=1; echo "Interrupted. Tearing down." >&2; exit 130' INT
trap 'INTERRUPTED=1; FAILED=1; echo "Terminated. Tearing down." >&2; exit 143' TERM
trap 'INTERRUPTED=1; FAILED=1; echo "Hung up. Tearing down." >&2; exit 129' HUP

if ! PREFLIGHT=$(guard preflight) || [[ ! $PREFLIGHT =~ ^[a-f0-9]{64}$ ]]; then
  record 0 preflight FAIL "missing or incomplete inventory, runtime or operation authority. Nothing created."
  exit 1
fi
before_change() {
  local receipt
  if ! receipt=$(guard "$1") || [[ ! $receipt =~ ^[a-f0-9]{64}$ ]]; then
    HOLD=1
    record guard "$1" FAIL "operation authority or ownership could not be confirmed."
    return 1
  fi
}
step1 && step2 && step3 && step4 && step5 && svc_diagnostics &&
  before_change before-proof && step_policy && before_change before-proof && svc_step6 && before_change before-drift && step7
exit 0
