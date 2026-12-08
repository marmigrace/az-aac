#!/usr/bin/env bash
# Run the whole Event Hubs test in a real test subscription, then tear it down.
# It does what README.md describes, checks every "It worked when" condition
# itself, and prints one line per step: PASS, FAIL or FINDING with the reason.
#
# Usage: ./run.sh <location> <suffix> <subscription> <work-dir> [--keep-group]
#   location      Azure region name, for example australiaeast
#   suffix        three-digit instance, for example 001
#   subscription  Name or ID of the test subscription you expect to be signed in to
#   work-dir      A directory outside the repository. Holds the copy of the code,
#                 the Terraform state, the plans, the logs and evidence.md
#   --keep-group  Empty the resource group at the end but do not delete it. For a
#                 pre-made group (tagged created-by=aac-event-hubs-test) whose
#                 role assignments live on it. Passed on to teardown.sh.
#
# It refuses to start if AZURE_CONFIG_DIR is unset, the work directory is inside
# the repository, or the signed-in subscription does not match.
#
# Teardown always runs once anything exists, on a normal finish, a failure, or
# Ctrl-C (INT), TERM or HUP. It ignores further INT, TERM and HUP while it runs.
#
# Exit codes: 0 all passed. 1 a step FAILED or the resource group remains.
# 2 refused to start. 3 a FINDING and nothing else (the test found a defect).
#
# Test hook: AS_BUILT_COMMAND replaces scripts/check_as_built.py.
set -uo pipefail

refuse() {
  echo "Refusing to start: $*" >&2
  exit 2
}

keep_group=0
if [[ ${5:-} == "--keep-group" ]]; then keep_group=1; set -- "${@:1:4}"; fi
[[ $# -eq 4 ]] || { echo "Usage: $0 <location> <suffix> <subscription> <work-dir> [--keep-group]" >&2; exit 2; }
location=$1
suffix=$2
expected=$3
work_in=$4
[[ $location =~ ^[a-z0-9]+$ ]] || refuse "location must be a region name such as australiaeast."
[[ $suffix =~ ^[0-9]{3}$ ]] || refuse "suffix must be a three-digit instance such as 001."
[[ -n ${expected// /} ]] || refuse "the subscription must not be blank."
[[ -n ${work_in// /} ]] || refuse "the work directory must not be blank."

KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=./lib.sh
. "$KIT/lib.sh"
REPO=$(cd "$KIT/../../../.." && pwd -P)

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

for tool in az terraform opa jq rsync git; do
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

mkdir -p "$WORK"
cd "$REPO" || exit 2

if [[ -x $REPO/.venv/bin/python ]]; then PY=$REPO/.venv/bin/python; else PY=python3; fi
if command -v checkov >/dev/null 2>&1; then CHECKOV=checkov; else CHECKOV=$REPO/.venv/bin/checkov; fi

# Keep these names in step with prerequisites.sh, teardown.sh and the README.
RG_NAME="rg-aactest-evh-test-${location}-${suffix}"
TFDIR="$WORK/terraform/examples/event-hubs"
MARKER=aac-event-hubs-test
OPA_DATA="$REPO/infra/policy-as-code/opa"

RESULTS=""
FAILED=0
FINDINGS=0
CREATED=0
APPLIED=0
SKIP_PROOF=0
INTERRUPTED=0
CLEANED=0
PLAN_N=""

record() { # step name status note
  printf 'STEP %s %s: %s - %s\n' "$1" "$2" "$3" "$4"
  RESULTS="${RESULTS}| $1 | $2 | $3 | $4 |"$'\n'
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
    "$AS_BUILT_COMMAND" event-hubs --terraform-dir "$TFDIR" --evidence "$2" >"$1" 2>&1
  else
    "$PY" "$REPO/scripts/check_as_built.py" event-hubs --terraform-dir "$TFDIR" --evidence "$2" >"$1" 2>&1
  fi
}

count_denials() { grep -oE '"(EH|GR)-[A-Z0-9-]+ ' "$1" | wc -l | tr -d ' '; }
count_011() { grep -o '"EH-STD-011 ' "$1" | wc -l | tr -d ' '; }

# ---------------------------------------------------------------- step 1
step1() {
  local log=$WORK/step1.log out rc tag
  # Set this before the call. A signal while prerequisites.sh runs leaves the
  # group made but this script unaware, so cleanup would skip teardown.sh.
  # teardown.sh exits 0 for a missing group and refuses one without the tag.
  CREATED=1
  out=$("$KIT/prerequisites.sh" "$location" "$suffix" "$expected" 2>"$log")
  rc=$?
  if ((rc != 0)); then
    # If the group exists and is not ours, prerequisites.sh refused it. Leave it
    # alone and do not tell the person to delete it.
    if tag=$(az group show --name "$RG_NAME" --query "tags.\"created-by\"" -o tsv --only-show-errors 2>/dev/null) && [[ $tag != "$MARKER" ]]; then
      CREATED=0
    fi
    show_tail "$log"
    record 1 prerequisites FAIL "prerequisites.sh stopped. It made nothing it did not tag."
    return 1
  fi
  eval "$out"
  if ! grep -q 'Prerequisites are ready\.' "$log"; then
    record 1 prerequisites FAIL "the script did not end with 'Prerequisites are ready.'"
    return 1
  fi
  if [[ -z ${RG_NAME:-} || -z ${SUBNET_ID:-} || -z ${DNS_ZONE_ID:-} ]]; then
    record 1 prerequisites FAIL "RG_NAME, SUBNET_ID or DNS_ZONE_ID is empty."
    return 1
  fi
  if [[ $SUBNET_ID != */subnets/snet-aactest-evh-test-$location-$suffix || $DNS_ZONE_ID != */privateDnsZones/privatelink.servicebus.windows.net ]]; then
    record 1 prerequisites FAIL "the subnet or DNS zone ID does not end as expected."
    return 1
  fi
  record 1 prerequisites PASS "resource group, network, subnet and DNS zone are ready."
}

# ---------------------------------------------------------------- step 2
step2() {
  local log=$WORK/step2.log
  mkdir -p "$WORK/terraform/examples" "$WORK/terraform/modules/integration"
  if ! { rsync -a --exclude=tests --exclude=.terraform "$REPO/infra/terraform/examples/event-hubs" "$WORK/terraform/examples/" &&
    rsync -a --exclude=tests --exclude=.terraform "$REPO/infra/terraform/modules/integration/event-hubs" "$WORK/terraform/modules/integration/"; } >"$log" 2>&1; then
    show_tail "$log"
    record 2 plan FAIL "copying the code failed."
    return 1
  fi
  if ! TF_VAR_subscription_id=$(az account show --query id -o tsv --only-show-errors 2>/dev/null) || [[ -z $TF_VAR_subscription_id ]]; then
    record 2 plan FAIL "az account show could not read the subscription ID."
    return 1
  fi
  export TF_VAR_subscription_id
  VARS=(
    -var-file="$KIT/event-hubs.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=evhns-aactest-test-$location-$suffix"
    -var "event_hubs={\"evh-aactest-test-$location-$suffix\"={partition_count=1,message_retention_days=1}}"
    -var "private_endpoint_subnet_id=$SUBNET_ID"
    -var "private_dns_zone_id=$DNS_ZONE_ID"
  )
  if ! tfq "$WORK/step2-init.log" init -lockfile=readonly || ! grep -q 'successfully initialized' "$WORK/step2-init.log"; then
    show_tail "$WORK/step2-init.log"
    record 2 plan FAIL "terraform init did not report success."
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
  local type rc passed failed
  if ! jq -r '.resource_changes[].type' "$WORK/plan.json" | sort | uniq -c >"$WORK/step3-types.log" 2>&1; then
    record 3 policy-checks FAIL "could not read resource types from the plan."
    return 1
  fi
  for type in azurerm_eventhub_namespace azurerm_eventhub azurerm_private_endpoint azurerm_management_lock; do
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
    --check 'CKV_AAC_*' --skip-download >"$WORK/step3-checkov.log" 2>&1
  rc=$?
  passed=$(sed -n 's/.*Passed checks: \([0-9][0-9]*\).*/\1/p' "$WORK/step3-checkov.log" | head -n 1)
  failed=$(sed -n 's/.*Failed checks: \([0-9][0-9]*\).*/\1/p' "$WORK/step3-checkov.log" | head -n 1)
  if ((rc != 0)) || [[ -z $passed || -z $failed ]] || ((failed != 0 || passed == 0)); then
    show_tail "$WORK/step3-checkov.log"
    record 3 policy-checks FAIL "Checkov failed, reported failed checks, or passed none (exit $rc). Not applying."
    return 1
  fi
  record 3 policy-checks PASS "all four resource types are in the plan, OPA denied nothing, Checkov passed $passed checks and failed 0."
}

# ---------------------------------------------------------------- step 4
step4() {
  local log=$WORK/step4.log added
  APPLIED=1
  if ! tfq "$log" apply "$WORK/plan.tfplan"; then
    show_tail "$log"
    record 4 apply FAIL "terraform apply failed. Teardown will destroy what was made."
    return 1
  fi
  added=$(sed -n 's/.*Apply complete! Resources: \([0-9][0-9]*\) added, 0 changed, 0 destroyed\..*/\1/p' "$log" | head -n 1)
  if [[ $added != "$PLAN_N" ]]; then
    record 4 apply FAIL "apply did not end with the same added count as the plan."
    return 1
  fi
  tfq "$WORK/step4-output.log" output
  if ! grep -Eq '^id ' "$WORK/step4-output.log" || ! grep -Eq '^name ' "$WORK/step4-output.log" || ! grep -Eq '^event_hub_ids ' "$WORK/step4-output.log"; then
    record 4 apply FAIL "terraform output does not show id, name and event_hub_ids."
    return 1
  fi
  record 4 apply PASS "applied $added resources and the outputs are present."
}

# ---------------------------------------------------------------- step 5
step5() {
  if ! as_built "$WORK/step5-as-built.log" "$WORK/as-built.md"; then
    show_tail "$WORK/step5-as-built.log"
    record 5 as-built FAIL "check_as_built.py did not exit 0."
    return 1
  fi
  record 5 as-built PASS "every as-built check it covers passed. See the evidence below for any not checked."
}

# ---------------------------------------------------------------- step 6
step6() {
  local out rc level
  if ! NS=$(tf output -raw name 2>"$WORK/step6-output.log") || [[ -z $NS ]]; then
    show_tail "$WORK/step6-output.log"
    record 6 lock-refuses-delete FAIL "terraform output could not read the namespace name."
    return 1
  fi
  out=$(az eventhubs namespace delete --resource-group "$RG_NAME" --name "$NS" </dev/null 2>&1)
  rc=$?
  if ((rc == 0)); then
    SKIP_PROOF=1
    record 6 lock-refuses-delete FINDING "EH-STD-009 failed on real Azure: the CLI deleted a locked namespace."
    return 1
  fi
  if ! grep -q 'ScopeLocked' <<<"$out"; then
    echo "$out" | tail -n 10 | scrub >&2
    record 6 lock-refuses-delete FAIL "the CLI delete failed, but not with ScopeLocked."
    return 1
  fi
  if [[ $(az eventhubs namespace show --resource-group "$RG_NAME" --name "$NS" --query name -o tsv 2>/dev/null) != "$NS" ]]; then
    record 6 lock-refuses-delete FAIL "the namespace is not readable after the refused delete."
    return 1
  fi
  level=$(az lock list --resource-group "$RG_NAME" --query "[].level" -o tsv 2>/dev/null)
  if [[ $level != *CanNotDelete* ]]; then
    record 6 lock-refuses-delete FAIL "az lock list does not show a CanNotDelete lock."
    return 1
  fi
  record 6 lock-refuses-delete PASS "the CLI delete was refused with ScopeLocked, the namespace remains and the lock is CanNotDelete."
}

# ---------------------------------------------------------------- step 7
step7() {
  local value rc
  value=$(az eventhubs namespace update --resource-group "$RG_NAME" --name "$NS" --disable-local-auth false --query disableLocalAuth -o tsv 2>"$WORK/step7-update.log")
  if [[ $value != "false" ]]; then
    show_tail "$WORK/step7-update.log"
    record 7 drift FAIL "the manual change to turn SAS keys on did not take."
    return 1
  fi
  tfq "$WORK/step7-plan.log" plan "${VARS[@]}" -detailed-exitcode
  rc=$?
  if ((rc != 2)) || ! grep -q 'local_authentication_enabled' "$WORK/step7-plan.log"; then
    record 7 drift FAIL "the plan did not show the drift (exit $rc, expected 2)."
    return 1
  fi
  as_built "$WORK/step7-as-built.log" "$WORK/as-built-drift.md"
  rc=$?
  if ((rc == 0)) || ! grep -Eq 'EH-STD-004 \| failed' "$WORK/step7-as-built.log"; then
    record 7 drift FAIL "the as-built check did not fail EH-STD-004 on the drift."
    return 1
  fi
  if ! tfq "$WORK/step7-fix-plan.log" plan "${VARS[@]}" -out="$WORK/fix.tfplan" || ! grep -q '1 to change, 0 to destroy' "$WORK/step7-fix-plan.log"; then
    record 7 drift FAIL "the fix plan did not show '1 to change, 0 to destroy'."
    return 1
  fi
  if ! tfq "$WORK/step7-fix-apply.log" apply "$WORK/fix.tfplan"; then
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
  record 7 drift PASS "drift was detected by plan and as-built (EH-STD-004), then fixed and both were clean."
}

# ---------------------------------------------------------------- step 8
destroy_and_check() { # label
  local log=$WORK/step8-destroy.log
  if tfq "$log" apply "$WORK/destroy.tfplan"; then
    return 0
  fi
  if grep -q 'ScopeLocked' "$log"; then
    record 8c destroy FINDING "the lock blocked terraform destroy, so the module README and policy page claim is wrong. Owner to correct."
    if tfq "$WORK/step8-unlock-plan.log" plan "${VARS[@]}" -var lock=null -out="$WORK/unlock.tfplan" &&
      tfq "$WORK/step8-unlock-apply.log" apply "$WORK/unlock.tfplan" &&
      tfq "$WORK/step8-destroy2-plan.log" plan -destroy "${VARS[@]}" -var lock=null -out="$WORK/destroy2.tfplan" &&
      tfq "$WORK/step8-destroy2-apply.log" apply "$WORK/destroy2.tfplan"; then
      LOCK_FALLBACK=1
      return 0
    fi
    record 8c destroy FAIL "the lock fallback did not destroy the resources."
    return 1
  fi
  show_tail "$log"
  record 8c destroy FAIL "terraform destroy failed, and not because of the lock."
  return 1
}

terraform_teardown() {
  local proof=1 rc n total remaining
  LOCK_FALLBACK=0
  if ((FAILED || SKIP_PROOF || INTERRUPTED)); then proof=0; fi
  if ! tfq "$WORK/step8-plan.log" plan -destroy "${VARS[@]}" -out="$WORK/destroy.tfplan"; then
    show_tail "$WORK/step8-plan.log"
    record 8a destroy-plan FAIL "the destroy plan failed. Destroy by hand with terraform destroy."
    return 1
  fi
  if ((proof)); then
    tfshow "$WORK/destroy.json" /dev/null "$WORK/destroy.tfplan"
    opa eval --input "$WORK/destroy.json" --data "$OPA_DATA" --fail-defined 'data[_].guardrails.deny[_]' >"$WORK/step8-opa-deny.log" 2>&1
    rc=$?
    n=$(count_011 "$WORK/step8-opa-deny.log")
    total=$(count_denials "$WORK/step8-opa-deny.log")
    if ((rc == 1 && n == 2 && total == 2)); then
      record 8a destroy-plan-denied PASS "OPA denied the destroy plan with exactly two EH-STD-011 denials."
    else
      record 8a destroy-plan-denied FAIL "expected exit 1 with exactly two EH-STD-011 denials (got exit $rc, $n EH-STD-011, $total in all)."
    fi
    jq -r '.resource_changes[] | select(.type|IN("azurerm_eventhub_namespace","azurerm_eventhub")) | select(.change.actions|index("delete")) | .address' "$WORK/destroy.json" |
      jq -R '{address: ., approved_by: "test run", change: "disposable test"}' | jq -s '{eventhubs_approved_removals: .}' >"$WORK/approved.json"
    opa eval --input "$WORK/destroy.json" --data "$OPA_DATA" --data "$WORK/approved.json" --fail-defined 'data[_].guardrails.deny[_]' >"$WORK/step8-opa-allow.log" 2>&1
    rc=$?
    if ((rc == 0)) && [[ $(jq '.eventhubs_approved_removals | length' "$WORK/approved.json" 2>/dev/null) == "2" ]]; then
      record 8b approved-removal PASS "with approved.json (two entries with approver and change) OPA passed."
    else
      record 8b approved-removal FAIL "OPA did not pass with the approved-removal file (exit $rc). Destroying anyway to clean up."
    fi
  fi
  destroy_and_check || return 1
  remaining=$(tf state list 2>/dev/null)
  if [[ -n $remaining ]]; then
    record 8c destroy FAIL "terraform state list still shows resources."
    return 1
  fi
  if ((LOCK_FALLBACK == 0)); then
    if ((proof)); then
      record 8c destroy PASS "lock did not block terraform destroy."
    else
      record 8c destroy PASS "terraform destroyed everything."
    fi
  fi
}

# ---------------------------------------------------------------- teardown and evidence
write_evidence() {
  local file=$WORK/evidence.md
  {
    echo "# Event Hubs test evidence"
    echo
    echo "- Date: $(date +%Y-%m-%d)"
    echo "- Commit: $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)"
    echo "- Region: $location"
    echo
    echo "| Step | Name | Result | Note |"
    echo "| --- | --- | --- | --- |"
    printf '%s' "$RESULTS"
    echo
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
  local status=$? left code
  trap '' INT TERM HUP
  ((CLEANED)) && return
  CLEANED=1
  if ((CREATED)); then
    echo "Teardown starts." >&2
    if ((APPLIED)); then terraform_teardown; fi
    keep_args=()
    if ((keep_group)); then keep_args=(--keep-group); fi
    if "$KIT/teardown.sh" "$location" "$suffix" "$expected" ${keep_args[@]+"${keep_args[@]}"} >"$WORK/step8-teardown.log" 2>&1; then
      :
    else
      show_tail "$WORK/step8-teardown.log"
      record 8d delete-group FAIL "teardown.sh stopped without deleting the group."
    fi
    if ((keep_group)); then
      left=$(az resource list -g "$RG_NAME" --query "length(@)" -o tsv --only-show-errors 2>/dev/null)
      if [[ $left == "0" ]]; then
        record 8d empty-group PASS "the group was kept and holds no resources."
      else
        record 8d empty-group FAIL "the kept group $RG_NAME is not empty or cannot be read."
        echo "WARNING: $RG_NAME still holds resources. List them: az resource list -g $RG_NAME" >&2
      fi
    else
      left=$(az group exists --name "$RG_NAME" --only-show-errors 2>/dev/null)
    fi
    if ((keep_group)); then
      :
    elif [[ $left == "false" ]]; then
      record 8d delete-group PASS "az group exists prints false."
    else
      record 8d delete-group FAIL "the resource group $RG_NAME still exists."
      {
        echo "################################################################"
        echo "WARNING: the test resource group $RG_NAME STILL EXISTS and costs money."
        echo "Delete it yourself: az group delete --name $RG_NAME --yes"
        echo "################################################################"
      } >&2
    fi
  fi
  write_evidence
  code=0
  if ((FAILED)); then
    code=1
  elif ((FINDINGS)); then
    code=3
  fi
  if ((INTERRUPTED && code == 0)); then code=1; fi
  if ((status != 0 && code == 0 && !INTERRUPTED)); then code=1; fi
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

step1 && step2 && step3 && step4 && step5 && step6 && step7
exit 0
