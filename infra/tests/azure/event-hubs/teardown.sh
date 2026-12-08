#!/usr/bin/env bash
# Delete the test resource group made by prerequisites.sh. Run it only after
# terraform destroy has finished. It refuses unless:
#   - the group carries the tag created-by=aac-event-hubs-test,
#   - no Event Hubs namespace or management lock remains (unless you pass
#     --remove-leftovers), and
#   - the group holds only the kit's resource types: virtual network, private
#     DNS zone, its virtual network link, private endpoint and its network
#     interface. It prints what it finds.
#
# Usage: ./teardown.sh <location> <suffix> <subscription> [--keep-group] [--remove-leftovers]
#   --keep-group  Delete every resource in the group but not the group, for a
#                 pre-made group whose role assignments live on it. It ends by
#                 checking the group is empty.
#   --remove-leftovers  For a lost or cancelled run. First delete each management
#                 lock on an Event Hubs namespace, then each namespace, then the
#                 private endpoints, links, zones and networks. It prints each
#                 thing it removes. A lock on the group itself, or on any other
#                 resource, is not the kit's: the script refuses and leaves it. Every other guard still applies. Use it
#                 when terraform destroy cannot run, for example after a kill -9
#                 or a lost machine. It deletes data the namespace holds.
#   The same values you gave prerequisites.sh. The subscription is the name or ID
#   you expect to be signed in to. The script stops if it does not match.
set -euo pipefail

KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=./lib.sh
. "$KIT/lib.sh"
# In CI, az errors carry object IDs and correlation GUIDs. Run the script again
# through a pipe into scrub, so a workflow that runs it directly needs no filter.
# A pipeline waits for scrub to finish, so the last line is never lost, and the
# exit status is the inner script's own. Output, errors included, comes out on
# stdout.
if [[ ${CI:-} == "true" && -z ${TEARDOWN_SCRUBBED:-} ]]; then
  set +e
  TEARDOWN_SCRUBBED=1 bash "$KIT/teardown.sh" "$@" 2>&1 | scrub
  status=${PIPESTATUS[0]}
  exit "$status"
fi

keep_group=0
leftovers=0
positional=()
for arg in "$@"; do
  case $arg in
    --keep-group) keep_group=1 ;;
    --remove-leftovers) leftovers=1 ;;
    *) positional+=("$arg") ;;
  esac
done
set -- "${positional[@]+"${positional[@]}"}"
[[ $# -eq 3 ]] || { echo "Usage: $0 <location> <suffix> <subscription> [--keep-group] [--remove-leftovers]" >&2; exit 2; }
location=$1
suffix=$2
expected=$3
[[ -n ${expected// /} ]] || { echo "The subscription must not be blank." >&2; exit 2; }
[[ $location =~ ^[a-z0-9]+$ ]] || { echo "Location must be a region name such as australiaeast." >&2; exit 2; }
[[ $suffix =~ ^[0-9]{3}$ ]] || { echo "Suffix must be a three-digit instance such as 001." >&2; exit 2; }

if ! az account show --only-show-errors >/dev/null 2>&1; then
  echo "az account show failed. Sign in to the test subscription first." >&2
  exit 1
fi
# Stop unless the signed-in subscription is the one you named. The value is
# never written to a file.
current_name=$(az account show --query name -o tsv --only-show-errors)
current_id=$(az account show --query id -o tsv --only-show-errors)
if [[ $expected != "$current_name" && $expected != "$current_id" ]]; then
  if [[ ${CI:-} == "true" ]]; then
    echo "The signed-in subscription is not the one you named. Stopping." >&2
  else
    echo "The signed-in subscription is '$current_name', not the one you named. Stopping." >&2
  fi
  exit 1
fi
if [[ ${CI:-} == "true" ]]; then
  echo "Subscription matches the one you named." >&2
else
  echo "Subscription in use: $current_name" >&2
fi

# Keep this name in step with prerequisites.sh and the README.
rg="rg-aactest-evh-test-${location}-${suffix}"

if [[ $(az group exists --name "$rg" --only-show-errors) != "true" ]]; then
  echo "Resource group $rg does not exist. Nothing to delete." >&2
  exit 0
fi

marker=$(az group show --name "$rg" --query "tags.\"created-by\"" -o tsv --only-show-errors)
if [[ $marker != "aac-event-hubs-test" ]]; then
  echo "$rg lacks the tag created-by=aac-event-hubs-test, so this kit did not create it. Refusing to delete it." >&2
  exit 1
fi

# Read each list into a variable first. A failed list inside process
# substitution would not stop set -e, and the type check would see nothing.
listing=$(az resource list -g "$rg" --query "[].{type:type,name:name}" -o tsv --only-show-errors)
types=$(az resource list -g "$rg" --query "[].type" -o tsv --only-show-errors)
echo "Resources in $rg:" >&2
[[ -z $listing ]] || printf '%s\n' "$listing" >&2
allowed="microsoft.network/virtualnetworks microsoft.network/privatednszones microsoft.network/privatednszones/virtualnetworklinks microsoft.network/privateendpoints microsoft.network/networkinterfaces"
if ((leftovers)); then allowed="$allowed microsoft.eventhub/namespaces"; fi
while IFS= read -r type; do
  [[ -n $type ]] || continue
  lower=$(printf '%s' "$type" | tr '[:upper:]' '[:lower:]')
  if [[ " $allowed " != *" $lower "* ]]; then
    echo "$rg holds a resource of type $type, which this kit does not create. Refusing to delete it." >&2
    exit 1
  fi
done <<<"$types"

namespaces=$(az resource list -g "$rg" --resource-type Microsoft.EventHub/namespaces --query "length(@)" -o tsv --only-show-errors)
if ((!leftovers)) && [[ $namespaces != "0" ]]; then
  echo "$rg still holds $namespaces Event Hubs namespace(s). Run terraform destroy first." >&2
  exit 1
fi

locks=$(az lock list -g "$rg" --query "length(@)" -o tsv --only-show-errors)
if ((!leftovers)) && [[ $locks != "0" ]]; then
  echo "$rg still holds $locks management lock(s). Remove them first." >&2
  exit 1
fi

if ((leftovers)); then
  # The kit's lock is the one the Event Hubs module puts on the namespace, so
  # its scope is a namespace in this group. Any other lock, such as one on the group placed by
  # its owner, is not the kit's. Check all of them before deleting anything.
  lock_list=$(az lock list -g "$rg" --query "[].[id,name]" -o tsv --only-show-errors)
  rg_lower=$(printf '%s' "$rg" | tr '[:upper:]' '[:lower:]')
  kit_locks=""
  foreign=""
  while IFS=$'\t' read -r id name; do
    [[ -n $id ]] || continue
    lower=$(printf '%s' "$id" | tr '[:upper:]' '[:lower:]')
    case $lower in
      */resourcegroups/$rg_lower/providers/microsoft.eventhub/namespaces/*/providers/microsoft.authorization/locks/*)
        kit_locks="${kit_locks}${id}"$'\t'"${name}"$'\n' ;;
      *) foreign="${foreign} ${name}" ;;
    esac
  done <<<"$lock_list"
  if [[ -n $foreign ]]; then
    echo "$rg holds a lock the kit did not create, not on an Event Hubs namespace:$foreign. Refusing to remove it. Ask its owner to remove it, then run this again." >&2
    exit 1
  fi
  echo "Removing leftovers in $rg." >&2
  # Locks first, because a lock blocks the deletes after it.
  while IFS=$'\t' read -r id name; do
    [[ -n $id ]] || continue
    echo "Removing lock $name" >&2
    az lock delete --ids "$id" --only-show-errors
  done <<<"$kit_locks"
  while IFS=$'\t' read -r id name; do
    [[ -n $id ]] || continue
    echo "Removing Event Hubs namespace $name" >&2
    az resource delete --ids "$id" --only-show-errors
  done < <(az resource list -g "$rg" --resource-type Microsoft.EventHub/namespaces --query "[].[id,name]" -o tsv --only-show-errors)
fi

if ((keep_group || leftovers)); then
  echo "Deleting every resource in $rg." >&2
  # Order matters: endpoints, then links, then zones, then networks.
  for type in Microsoft.Network/privateEndpoints Microsoft.Network/privateDnsZones/virtualNetworkLinks Microsoft.Network/privateDnsZones Microsoft.Network/virtualNetworks; do
    ids=$(az resource list -g "$rg" --resource-type "$type" --query "[].id" -o tsv --only-show-errors)
    while IFS= read -r id; do
      [[ -n $id ]] || continue
      echo "Removing ${type##*/} ${id##*/}" >&2
      az resource delete --ids "$id" --only-show-errors
    done <<<"$ids"
  done
  left=$(az resource list -g "$rg" --query "length(@)" -o tsv --only-show-errors)
  locks_left=$(az lock list -g "$rg" --query "length(@)" -o tsv --only-show-errors)
  if [[ $left != "0" || $locks_left != "0" ]]; then
    echo "$rg still holds $left resource(s) and $locks_left lock(s). Check them by hand: az resource list -g $rg" >&2
    exit 1
  fi
  if ((keep_group)); then
    echo "$rg is empty and kept." >&2
    exit 0
  fi
fi

echo "Deleting $rg (waits until it finishes)." >&2
az group delete --name "$rg" --yes --only-show-errors
echo "Deleted. Confirm with: az group exists --name $rg" >&2
