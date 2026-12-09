#!/usr/bin/env bash
# Run once, signed in as yourself (an owner of the test subscription), before the
# tests. Safe to run again. It:
#   - creates the five test resource groups, tagged with their created-by marker,
#   - marks an existing group only if it holds no resources,
#   - gives the test managed identity Contributor on each group,
#   - for AKS, makes the cluster's own identity in the platform group, gives it
#     Network Contributor on the AKS test group, and lets the test identity
#     attach it (Managed Identity Operator on that identity only),
#   - makes the custom role "AAC test group reader" if absent, and gives it to the
#     test identity on the whole subscription. It allows one action: read resource
#     groups, and
#   - on a group where a test makes a delete lock, also gives it the existing
#     custom role "AAC test lock operator", adding the group to the role's
#     assignable scopes if needed.
#
# It checks every group before it changes anything. It deletes nothing.
#
# Usage: ./setup-groups.sh <subscription-name> [location] [suffix]
#   subscription-name  The name of the test subscription you expect to be signed
#                      in to. The script stops if it does not match.
#   location           Default australiaeast
#   suffix             Default 001
set -euo pipefail

KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=./lib.sh
. "$KIT/lib.sh"

IDENTITY=id-aactest-github-test-australiaeast-001
IDENTITY_GROUP=rg-aactest-platform-test-001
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
location=${2:-australiaeast}
suffix=${3:-001}
[[ -n ${expected// /} ]] || die "the subscription name must not be blank."
[[ $location =~ ^[a-z0-9]+$ ]] || die "location must be a region name such as australiaeast."
[[ $suffix =~ ^[0-9]{3}$ ]] || die "suffix must be a three-digit instance such as 001."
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
locks=()
cluster_identities=()
providers=""
for service in $SERVICES; do
  load_service
  groups+=("$SVC_RG")
  markers+=("$SVC_MARKER")
  locks+=("$SVC_HAS_LOCK")
  cluster_identities+=("$SVC_CLUSTER_IDENTITY")
  providers="$providers $SVC_PROVIDERS"
done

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
  if ((locks[i])); then
    # A scope above the group (the subscription) already covers it.
    covered=$(jq --arg scope "$scope" '[.assignableScopes[] | ascii_downcase as $s | select(($scope | ascii_downcase) == $s or (($scope | ascii_downcase) | startswith($s + "/")))] | length' <<<"$role")
    if [[ $covered == "0" ]]; then
      role=$(jq -c --arg scope "$scope" '.assignableScopes += [$scope]' <<<"$role")
      az role definition update --role-definition "$role" --only-show-errors -o none ||
        die "could not add $group to the assignable scopes of '$LOCK_ROLE'."
      echo "$group: added to the assignable scopes of '$LOCK_ROLE'."
    fi
    assign "$LOCK_ROLE" "$scope" "$group"
  fi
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
  roles=Contributor
  if ((locks[i])); then
    retry assigned "$LOCK_ROLE" "$scope" || result="MISSING $LOCK_ROLE"
    roles="Contributor, $LOCK_ROLE"
  fi
  [[ $result == "OK" ]] || failed=1
  echo "  $result  $group  created-by=${markers[$i]}  roles: $roles"
done
result=OK
retry assigned "$READER_ROLE" "$subscription_scope" || result="MISSING ASSIGNMENT"
# A new role definition takes a moment to be listed.
reader_ready() { reader=$(reader_definition) && reads_groups_only "$reader"; }
retry reader_ready || result="WRONG OR MISSING ROLE"
[[ $result == "OK" ]] || failed=1
echo "  $result  subscription  $READER_ROLE  allows only: $READER_ACTION"
((failed == 0)) || die "something is missing. See the lines above."
echo
echo "It worked: seven lines above start with OK."
echo "To look again: az group list --query \"[?contains(name,'aactest') || contains(name,'aacaks')].{name:name,createdBy:tags.\\\"created-by\\\"}\" -o table"
