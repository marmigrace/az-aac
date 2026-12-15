#!/usr/bin/env bash
# Run once, signed in as yourself (an owner of the test subscription), before the
# tests. Safe to run again. It:
#   - creates the test resource groups, tagged with their created-by marker. These
#     are the resources with a kit (SERVICES in lib.sh) and those that have no
#     kit yet (ACCESS_ONLY), so the identity has access before a kit
#     exists. The ACCESS_ONLY names are not runnable: run.sh, prerequisites.sh and teardown.sh
#     refuse them as unknown services,
#   - makes one empty group for each test group code in the register that has no
#     kit or access-only service yet (test-groups.txt), so a new kit needs no setup
#     change,
#   - marks an existing group only if it holds no resources,
#   - gives the test managed identity Contributor on each group,
#   - for AKS, makes the cluster's own identity in the platform group, gives it
#     Network Contributor on the AKS test group, and lets the test identity
#     attach it (Managed Identity Operator on that identity only),
#   - makes the custom role "AAC test group reader" if absent, and gives it to the
#     test identity on the whole subscription. It allows one action: read resource
#     groups, and
#   - gives it the existing custom role "AAC test lock operator" once, on the whole
#     subscription, adding the subscription to the role's assignable scopes if
#     needed. No group gets its own lock assignment, and
#   - makes the shared observability sink if absent: a Log Analytics workspace
#     (daily cap and retention from config.sh) and a workspace-based Application
#     Insights component linked to it, in the log-analytics group. It needs the
#     Azure CLI extension application-insights and never installs it. It checks
#     the stored retention, cap and workspace delete lock.
#
# It checks every group before it changes anything. It deletes nothing.
#
# Usage: ./setup-groups.sh <subscription-name> [location] [suffix]
#   subscription-name  The name of the test subscription you expect to be signed
#                      in to. The script stops if it does not match.
#   location           Default TEST_LOCATION in config.sh
#   suffix             Default TEST_SUFFIX in config.sh
set -euo pipefail

KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=./lib.sh
. "$KIT/lib.sh"

# The test identity (IDENTITY), the group it and the cluster identity live in
# (IDENTITY_GROUP) and the cluster identity (CLUSTER_IDENTITY) come from
# config.sh. Set them in the environment to use others.
LOCK_ROLE="AAC test lock operator"
READER_ROLE="AAC test group reader"
READER_ACTION="Microsoft.Resources/subscriptions/resourceGroups/read"
# Waits between attempts while Azure spreads a role change. Tests set this to 0.
RETRY_SECONDS=${RETRY_SECONDS:-15}

die() {
  echo "Stopping: $*" >&2
  exit 1
}

[[ $# -ge 1 && $# -le 3 ]] || { echo "Usage: $0 <subscription-name> [location] [suffix]" >&2; exit 2; }
expected=$1
location=${2:-$TEST_LOCATION}
suffix=${3:-$TEST_SUFFIX}
[[ -n ${expected// /} ]] || die "the subscription name must not be blank."
[[ $location =~ ^[a-z0-9]+$ ]] || die "location must be a region name such as the one in config.sh."
[[ $suffix =~ ^[0-9]{3}$ ]] || die "suffix must be a three-digit instance such as 001."
require_region || exit 1
for tool in az jq; do
  command -v "$tool" >/dev/null 2>&1 || die "$tool is not installed or not on PATH."
done

current=$(az account show --query name -o tsv --only-show-errors) || die "az account show failed. Sign in first."
[[ $expected == "$current" ]] || die "the signed-in subscription is '$current', not '$expected'. Nothing changed."
echo "Subscription in use: $current"

principal=$(az identity show -g "$IDENTITY_GROUP" -n "$IDENTITY" --query principalId -o tsv --only-show-errors) ||
  die "cannot read the managed identity $IDENTITY in $IDENTITY_GROUP."
[[ -n $principal ]] || die "the managed identity $IDENTITY has no principal ID."

# What each kit needs, from its service.sh.
groups=()
markers=()
cluster_identities=()
providers=""
for service in $SERVICES $ACCESS_ONLY; do
  # A service with a kit loads its service.sh. One without a kit only has its
  # group and access made here.
  if [[ " $SERVICES " == *" $service "* ]]; then
    load_service
  else
    load_access_only || die "$service has no entry in load_access_only."
  fi
  groups+=("$SVC_RG")
  markers+=("$SVC_MARKER")
  cluster_identities+=("$SVC_CLUSTER_IDENTITY")
  providers="$providers $SVC_PROVIDERS"
done

# A register test group code with no kit and no access-only service gets an empty
# group of its own. A code that names a service is already covered above.
# shellcheck disable=SC2154
while read -r group_code covered_by _; do
  [[ -z $group_code || $group_code == \#* || -n $covered_by ]] && continue
  [[ $group_code =~ ^[a-z][a-z0-9]*$ ]] || die "test-groups.txt has an invalid code: $group_code."
  groups+=("rg-${TEST_ORG}-${group_code}-test-${code}-${suffix}")
  markers+=("aac-${group_code}-test")
  cluster_identities+=("")
done <"$KIT/test-groups.txt"
total=${#groups[@]}

# The shared observability sink (config.sh: LAW_*) goes in the group made for
# log-analytics. Stop before any change if it would not, or if the Azure CLI
# extension that makes Application Insights is missing. The script never installs
# an extension, and never lets the CLI install one in the middle of a run.
export AZURE_EXTENSION_USE_DYNAMIC_INSTALL=no
law_expected=$(
  service=log-analytics
  load_access_only
  echo "$SVC_RG"
)
[[ $LAW_GROUP == "$law_expected" ]] ||
  die "LAW_GROUP is $LAW_GROUP, but the group made for log-analytics here is $law_expected. Set the region and instance in config.sh, not in the arguments, or set LAW_GROUP to match. Nothing changed."
az extension show --name application-insights --only-show-errors >/dev/null 2>&1 ||
  die "the Azure CLI extension application-insights is not installed. Install it yourself with: az extension add --name application-insights. Nothing changed."

# Check every group before changing any. A marked group is one teardown.sh may
# empty, so never mark a group that already holds something.
states=()
for i in "${!groups[@]}"; do
  group=${groups[$i]}
  exists=$(az group exists --name "$group" --only-show-errors) || die "cannot check $group."
  if [[ $exists != "true" ]]; then
    states+=(missing)
    continue
  fi
  marker=$(az group show --name "$group" --query 'tags."created-by"' -o tsv --only-show-errors) || die "cannot read $group."
  if [[ $marker == "${markers[$i]}" ]]; then
    states+=(marked)
  elif [[ -n $marker ]]; then
    die "$group has created-by=$marker, not ${markers[$i]}. Nothing changed."
  else
    count=$(az resource list -g "$group" --query "length(@)" -o tsv --only-show-errors) || die "cannot list $group."
    [[ $count == "0" ]] || die "$group has no created-by tag and holds $count resource(s). Check them (az resource list -g $group), remove what you do not need, then run this again. Nothing changed."
    states+=(unmarked)
  fi
done

group_id() { az group show --name "$1" --query id -o tsv --only-show-errors; }

# The role may be assignable only on some groups, so look at each in turn.
find_role() {
  local scope found
  for scope in "" "${groups[@]}"; do
    if [[ -z $scope ]]; then
      found=$(az role definition list --name "$LOCK_ROLE" --only-show-errors -o json) || continue
    else
      scope=$(group_id "$scope" 2>/dev/null) || continue
      found=$(az role definition list --name "$LOCK_ROLE" --scope "$scope" --only-show-errors -o json) || continue
    fi
    if [[ $(jq 'length' <<<"$found") != "0" ]]; then
      jq -c '.[0]' <<<"$found"
      return 0
    fi
  done
  return 1
}

role=$(find_role) || die "the custom role '$LOCK_ROLE' was not found. This script does not create it. Nothing changed."

# The AKS test must see that a node group has gone, and Azure answers that only
# to an identity that can read resource groups across the subscription. The ID is
# read from your sign-in and never written to a file.
subscription_id=$(az account show --query id -o tsv --only-show-errors) || die "cannot read the subscription ID. Nothing changed."
subscription_scope="/subscriptions/$subscription_id"

reader_definition() {
  az role definition list --name "$READER_ROLE" --scope "$subscription_scope" --only-show-errors -o json
}

# True only if the definition allows that one read and nothing else.
reads_groups_only() {
  jq -e --arg action "$READER_ACTION" 'length == 1 and (.[0].permissions |
      (map(.actions[]) == [$action]) and
      (map((.notActions // []) + (.dataActions // []) + (.notDataActions // []) | .[]) == []))' <<<"$1" >/dev/null
}

reader=$(reader_definition) || die "cannot look for the role '$READER_ROLE'. Nothing changed."
if [[ $(jq 'length' <<<"$reader") != "0" ]]; then
  reads_groups_only "$reader" || die "the role '$READER_ROLE' exists but does not allow exactly $READER_ACTION. Fix or remove it. Nothing changed."
fi

retry() {
  local attempt
  for attempt in 1 2 3 4 5 6; do
    if "$@"; then return 0; fi
    echo "Attempt $attempt failed. Azure may still be applying the last change. Waiting." >&2
    sleep "$RETRY_SECONDS"
  done
  return 1
}

assigned() { # role scope [principal]
  local count who=${3:-$principal}
  count=$(az role assignment list --scope "$2" --role "$1" --query "[?principalId=='$who'] | length(@)" -o tsv --only-show-errors) || return 2
  [[ $count != "0" ]]
}

assign() { # role scope name [principal]
  local rc attempt who=${4:-$principal}
  # Just after a role is made or changed, Azure can say it does not exist.
  for attempt in 1 2 3 4 5 6; do
    rc=0
    assigned "$1" "$2" "$who" || rc=$?
    ((rc == 2)) || break
    echo "Attempt $attempt failed. Azure may still be applying the last change. Waiting." >&2
    sleep "$RETRY_SECONDS"
  done
  ((rc != 2)) || die "cannot list role assignments on $3."
  if ((rc == 0)); then
    echo "$3: $1 already assigned."
    return 0
  fi
  retry az role assignment create --assignee-object-id "$who" --assignee-principal-type ServicePrincipal \
    --role "$1" --scope "$2" --only-show-errors -o none || die "could not assign $1 on $3."
  echo "$3: $1 assigned."
}

for i in "${!groups[@]}"; do
  group=${groups[$i]}
  case ${states[$i]} in
    missing)
      az group create --name "$group" --location "$location" --tags "${TEST_TAGS[@]}" "created-by=${markers[$i]}" --only-show-errors -o none
      echo "$group: created."
      ;;
    unmarked)
      az tag update --resource-id "$(group_id "$group")" --operation Merge --tags "${TEST_TAGS[@]}" "created-by=${markers[$i]}" --only-show-errors -o none
      echo "$group: existed and was empty, now tagged."
      ;;
    marked) echo "$group: already tagged." ;;
  esac
  scope=$(group_id "$group")
  assign Contributor "$scope" "$group"
  cluster=${cluster_identities[$i]}
  if [[ -n $cluster ]]; then
    if ! az identity show -g "$IDENTITY_GROUP" -n "$cluster" --query id -o tsv --only-show-errors >/dev/null 2>&1; then
      az identity create -g "$IDENTITY_GROUP" -n "$cluster" --location "$location" --tags "${TEST_TAGS[@]}" --only-show-errors -o none ||
        die "could not create the identity $cluster."
      echo "$cluster: created."
    fi
    cluster_id=$(az identity show -g "$IDENTITY_GROUP" -n "$cluster" --query id -o tsv --only-show-errors) || die "cannot read $cluster."
    cluster_principal=$(az identity show -g "$IDENTITY_GROUP" -n "$cluster" --query principalId -o tsv --only-show-errors) || die "cannot read $cluster."
    assign "Network Contributor" "$scope" "$group" "$cluster_principal"
    assign "Managed Identity Operator" "$cluster_id" "$cluster"
  fi
done

if [[ $(jq 'length' <<<"$reader") == "0" ]]; then
  az role definition create --role-definition "$(jq -nc --arg name "$READER_ROLE" --arg action "$READER_ACTION" --arg scope "$subscription_scope" \
    '{Name: $name, IsCustom: true, Description: "See which resource groups exist. Nothing else.", Actions: [$action], AssignableScopes: [$scope]}')" \
    --only-show-errors -o none || die "could not create the role '$READER_ROLE'."
  echo "$READER_ROLE: created."
fi
assign "$READER_ROLE" "$subscription_scope" subscription

# The lock role goes on the whole subscription once, so no group needs its own
# assignment and a new group needs no role step. Add the subscription to the
# role's assignable scopes first, unless a scope already covers it.
covered=$(jq --arg scope "$subscription_scope" '[.assignableScopes[] | ascii_downcase as $s | select(($scope | ascii_downcase) == $s)] | length' <<<"$role")
if [[ $covered == "0" ]]; then
  role=$(jq -c --arg scope "$subscription_scope" '.assignableScopes += [$scope]' <<<"$role")
  az role definition update --role-definition "$role" --only-show-errors -o none ||
    die "could not add the subscription to the assignable scopes of '$LOCK_ROLE'."
  echo "subscription: added to the assignable scopes of '$LOCK_ROLE'."
fi
assign "$LOCK_ROLE" "$subscription_scope" subscription

# The shared sink: a Log Analytics workspace and a workspace-based Application
# Insights component linked to it. It is made once and never deleted by a test run.
# Public network access is left at Azure's default (open for ingestion and query).
# This is a sink for test data only, which the kits write nothing sensitive to. A
# private link would need a network the test subscription does not have. The daily
# cap and the short retention keep the cost down.
law_show() { az monitor log-analytics workspace show -g "$LAW_GROUP" -n "$LAW_NAME" --only-show-errors -o json 2>/dev/null; }
appi_show() { az monitor app-insights component show -a "$LAW_APPINSIGHTS_NAME" -g "$LAW_GROUP" --only-show-errors -o json 2>/dev/null; }
if ! law_show >/dev/null; then
  az monitor log-analytics workspace create -g "$LAW_GROUP" -n "$LAW_NAME" --location "$location" \
    --retention-time "$LAW_RETENTION_DAYS" --quota "$LAW_DAILY_CAP_GB" --tags "${TEST_TAGS[@]}" --only-show-errors -o none ||
    die "could not create the workspace $LAW_NAME."
  echo "$LAW_NAME: created."
fi
workspace_id=$(law_show | jq -er '.id | select(type == "string" and length > 0)') || die "cannot read the workspace $LAW_NAME."
workspace_scope="$subscription_scope/resourceGroups/$LAW_GROUP/providers/Microsoft.OperationalInsights/workspaces/$LAW_NAME"
[[ $(tr '[:upper:]' '[:lower:]' <<<"$workspace_id") == "$(tr '[:upper:]' '[:lower:]' <<<"$workspace_scope")" ]] ||
  die "the workspace ID does not match the shared sink."
law_lock=aac-test-workspace-delete-lock
law_lock_level() {
  az lock list --resource "$workspace_id" --only-show-errors -o json 2>/dev/null |
    jq -r --arg id "$workspace_id/providers/Microsoft.Authorization/locks/$law_lock" '
      if type != "array" then error("invalid lock list")
      else [.[] | select((.id | ascii_downcase) == ($id | ascii_downcase)) | .level] |
        if length == 0 then "absent" elif length == 1 then .[0] else error("duplicate lock") end
      end'
}
lock_level=$(law_lock_level) || die "cannot read the delete lock on the shared workspace."
if [[ $lock_level == "absent" ]]; then
  az lock create --name "$law_lock" --lock-type CanNotDelete --resource "$workspace_id" --only-show-errors -o none 2>/dev/null ||
    die "could not create the delete lock on the shared workspace."
fi
[[ $(law_lock_level) == "CanNotDelete" ]] || die "the shared workspace does not have the expected delete lock."
if ! appi_show >/dev/null; then
  az monitor app-insights component create -a "$LAW_APPINSIGHTS_NAME" -g "$LAW_GROUP" --location "$location" \
    --workspace "$workspace_id" --kind web --application-type web --tags "${TEST_TAGS[@]}" --only-show-errors -o none ||
    die "could not create the Application Insights component $LAW_APPINSIGHTS_NAME."
  echo "$LAW_APPINSIGHTS_NAME: created."
fi

for provider in $(tr ' ' '\n' <<<"$providers" | sort -u); do
  state=$(az provider show --namespace "$provider" --query registrationState -o tsv --only-show-errors) || state=unknown
  [[ $state == "Registered" ]] || echo "Register this provider before the tests: az provider register --namespace $provider"
done

# Read everything back.
echo
echo "Check:"
failed=0
for i in "${!groups[@]}"; do
  group=${groups[$i]}
  scope=$(group_id "$group")
  result=OK
  [[ $(az group show --name "$group" --query 'tags."created-by"' -o tsv --only-show-errors) == "${markers[$i]}" ]] || result="MISSING TAG"
  retry assigned Contributor "$scope" || result="MISSING Contributor"
  [[ $result == "OK" ]] || failed=1
  echo "  $result  $group  created-by=${markers[$i]}  roles: Contributor"
done
result=OK
retry assigned "$READER_ROLE" "$subscription_scope" || result="MISSING ASSIGNMENT"
# A new role definition takes a moment to be listed.
reader_ready() { reader=$(reader_definition) && reads_groups_only "$reader"; }
retry reader_ready || result="WRONG OR MISSING ROLE"
[[ $result == "OK" ]] || failed=1
echo "  $result  subscription  $READER_ROLE  allows only: $READER_ACTION"
result=OK
retry assigned "$LOCK_ROLE" "$subscription_scope" || result="MISSING ASSIGNMENT"
[[ $result == "OK" ]] || failed=1
echo "  $result  subscription  $LOCK_ROLE  assigned once for every group"

# Read the sink back. Azure may store a value other than the one asked for.
law=$(law_show) || law="{}"
result=OK
stored_days=$(jq -r '.retentionInDays // "none"' <<<"$law")
stored_cap=$(jq -r '.workspaceCapping.dailyQuotaGb // "none"' <<<"$law")
[[ $stored_days == "$LAW_RETENTION_DAYS" ]] || result="RETENTION IS $stored_days DAYS, NOT $LAW_RETENTION_DAYS"
jq -e --argjson want "$LAW_DAILY_CAP_GB" '.workspaceCapping.dailyQuotaGb == $want' <<<"$law" >/dev/null 2>&1 ||
  result="DAILY CAP IS $stored_cap GB, NOT $LAW_DAILY_CAP_GB"
[[ $result == "OK" ]] || failed=1
echo "  $result  $LAW_NAME  retention $LAW_RETENTION_DAYS days, daily cap $LAW_DAILY_CAP_GB GB, delete lock, in $LAW_GROUP"
linked=$(appi_show | jq -r '.workspaceResourceId // "none"' | tr '[:upper:]' '[:lower:]')
result=OK
[[ $linked == "$(tr '[:upper:]' '[:lower:]' <<<"$workspace_id")" ]] || result="NOT LINKED TO THE WORKSPACE"
[[ $result == "OK" ]] || failed=1
echo "  $result  $LAW_APPINSIGHTS_NAME  linked to $LAW_NAME"
((failed == 0)) || die "something is missing. See the lines above."
echo
echo "It worked: $((total + 4)) lines above start with OK."
echo "To look again: az group list --query \"[?contains(name,'aactest') || contains(name,'aacaks')].{name:name,createdBy:tags.\\\"created-by\\\"}\" -o table"
