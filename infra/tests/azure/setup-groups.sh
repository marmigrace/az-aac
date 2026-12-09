#!/usr/bin/env bash
# Run once, signed in as yourself (an owner of the test subscription), before the
# tests. Safe to run again. It:
#   - creates the three test resource groups, tagged with their created-by marker,
#   - marks an existing group only if it holds no resources,
#   - gives the test managed identity Contributor on each group, and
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
providers=""
for service in $SERVICES; do
  load_service
  groups+=("$SVC_RG")
  markers+=("$SVC_MARKER")
  locks+=("$SVC_HAS_LOCK")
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

retry() {
  local attempt
  for attempt in 1 2 3 4 5 6; do
    if "$@"; then return 0; fi
    echo "Attempt $attempt failed. Azure may still be applying the last change. Waiting." >&2
    sleep "$RETRY_SECONDS"
  done
  return 1
}

assigned() { # role scope
  local count
  count=$(az role assignment list --scope "$2" --role "$1" --query "[?principalId=='$principal'] | length(@)" -o tsv --only-show-errors) || return 2
  [[ $count != "0" ]]
}

assign() { # role scope group
  local rc=0
  assigned "$1" "$2" || rc=$?
  ((rc != 2)) || die "cannot list role assignments on $3."
  if ((rc == 0)); then
    echo "$3: $1 already assigned."
    return 0
  fi
  retry az role assignment create --assignee-object-id "$principal" --assignee-principal-type ServicePrincipal \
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
done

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
((failed == 0)) || die "something is missing. See the lines above."
echo
echo "It worked: three lines above start with OK."
echo "To look again: az group list --query \"[?contains(name,'aactest')].{name:name,createdBy:tags.\\\"created-by\\\"}\" -o table"
