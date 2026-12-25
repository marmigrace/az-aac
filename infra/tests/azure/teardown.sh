#!/usr/bin/env bash
# Delete one service's test resource group, or empty it. Run it only after
# terraform destroy has finished. It refuses unless:
#   - the group carries that kit's created-by tag,
#   - the service's own resource (Event Hubs namespace, virtual network,
#     container registry or key vault) and any management lock are gone (unless you pass
#     --remove-leftovers), and
#   - the group holds only the resource types that kit creates, listed in
#     <service>/service.sh. It prints what it finds.
#
# Usage: ./teardown.sh <service> <location> <suffix> <subscription> [--keep-group] [--remove-leftovers | --only <id>]
#   --keep-group  Delete every resource in the group but not the group, for a
#                 pre-made group whose role assignments live on it. It ends by
#                 checking the group is empty.
#   --only <id>   What run.sh uses for a registry: delete that one resource, taken
#                 from the run's Terraform state. It refuses before any delete if
#                 the group holds anything else.
#   --remove-leftovers  For a lost or cancelled run. First delete each lock the
#                 kit made (for example on a key vault or a PostgreSQL server),
#                 then the service's own resource, then the rest. It prints each thing it
#                 removes. A lock on the group itself, or on any other resource,
#                 is not the kit's: the script refuses and leaves it. Every other
#                 guard still applies. Use it when terraform destroy cannot run,
#                 for example after a kill -9 or a lost machine. It deletes data
#                 the namespace or registry holds. A key vault is soft-deleted;
#                 nothing here purges or recovers one.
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
only=""
guard_work=""
acr_tfdir=""
guard_inputs=()
positional=()
while (($#)); do
  case $1 in
    --guarded-work)
      [[ -n ${2:-} && -n ${3:-} && -n ${4:-} ]] || exit 2
      guard_work=$2
      preflight=$3
      checkov=$4
      shift 3
      ;;
    --acr-receipts)
      [[ -n ${2:-} && ${3:-} =~ ^[a-f0-9]{64}$ && ${4:-} =~ ^[a-f0-9]{64}$ ]] || exit 2
      acr_tfdir=$2
      acr_prepared=$3
      acr_original=$4
      shift 3
      ;;
    --guard-input)
      [[ $# -ge 2 ]] || exit 2
      guard_inputs+=("$2")
      shift
      ;;
    --keep-group) keep_group=1 ;;
    --remove-leftovers) leftovers=1 ;;
    --only)
      [[ -n ${2:-} ]] || { echo "--only needs a resource ID." >&2; exit 2; }
      only=$2
      shift
      ;;
    *) positional+=("$1") ;;
  esac
  shift
done
if ((leftovers)) && [[ -n $only ]]; then echo "Use --remove-leftovers or --only, not both." >&2; exit 2; fi
set -- "${positional[@]+"${positional[@]}"}"
[[ $# -eq 4 ]] || { echo "Usage: $0 <service> <location> <suffix> <subscription> [--keep-group] [--remove-leftovers | --only <id>]" >&2; exit 2; }
service=$1
location=$2
suffix=$3
expected=$4
[[ -n ${expected// /} ]] || { echo "The subscription must not be blank." >&2; exit 2; }
[[ $location =~ ^[a-z0-9]+$ ]] || { echo "Location must be a region name such as the one in config.sh." >&2; exit 2; }
[[ $suffix =~ ^[0-9]{3}$ ]] || { echo "Suffix must be a three-digit instance such as 001." >&2; exit 2; }
require_region || exit 2
load_service || { echo "Unknown service. Use one of: $SERVICES." >&2; exit 2; }
if [[ -n $acr_tfdir ]]; then
  [[ $service == container-registry && ${AAC_ACR_PRIVATE_ENDPOINT:-0} == 1 &&
     -n $guard_work && -n $only ]] || exit 2
  SVC_OTHER_TYPES="microsoft.network/virtualnetworks microsoft.network/privatednszones microsoft.network/privatednszones/virtualnetworklinks microsoft.network/privateendpoints microsoft.network/networkinterfaces"
elif [[ $service == container-registry && ${AAC_ACR_PRIVATE_ENDPOINT:-0} == 1 ]] && ((leftovers)); then
  echo "Registry endpoint recovery needs the exact saved run scope and state." >&2
  exit 2
elif ((${#guard_inputs[@]})); then
  exit 2
fi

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

rg=$SVC_RG

# run.sh has already checked state and ownership. Recheck the exact ID
# returned by this later listing, or require an empty group before deletion.
# Standalone recovery has separate authority and is never a runner fallback.
if [[ -n $guard_work ]] && ((leftovers)); then exit 2; fi
confirm_removal() {
  local receipt
  [[ -n $guard_work ]] || return 0
  receipt=$(printf '%s\0' "$current_id" "${2:-}" ${guard_inputs[@]+"${guard_inputs[@]}"} | python3 "$KIT/../../../scripts/plan_guard.py" \
    "$1" "$service" "$guard_work" "${acr_tfdir:-$guard_work/terraform}" "$rg" "$checkov" "$preflight" \
    "${acr_prepared:-}" "${acr_original:-}" "$keep_group" "")
  [[ $receipt =~ ^[a-f0-9]{64}$ ]]
}

# Every successful exit goes through here. A service with a node group has not
# finished while that group remains. It is never deleted here: Azure made it.
finish() {
  if [[ -n ${SVC_NODE_GROUP:-} && $(az group exists --name "$SVC_NODE_GROUP" --only-show-errors 2>/dev/null) != "false" ]]; then
    echo "The node resource group $SVC_NODE_GROUP still exists or cannot be checked. This script does not delete it." >&2
    exit 1
  fi
  exit 0
}

if [[ $(az group exists --name "$rg" --only-show-errors) != "true" ]]; then
  echo "Resource group $rg does not exist. Nothing to delete." >&2
  finish
fi

marker=$(az group show --name "$rg" --query "tags.\"created-by\"" -o tsv --only-show-errors)
if [[ $marker != "$SVC_MARKER" ]]; then
  echo "$rg lacks the tag created-by=$SVC_MARKER, so this kit did not create it. Refusing to delete it." >&2
  exit 1
fi

# Read each list into a variable first. A failed list inside process
# substitution would not stop set -e, and the type check would see nothing.
listing=$(az resource list -g "$rg" --query "[].{type:type,name:name}" -o tsv --only-show-errors)
types=$(az resource list -g "$rg" --query "[].type" -o tsv --only-show-errors)
echo "Resources in $rg:" >&2
[[ -z $listing ]] || printf '%s\n' "$listing" >&2
allowed=$SVC_OTHER_TYPES
primary_lower=$(printf '%s' "$SVC_PRIMARY_TYPE" | tr '[:upper:]' '[:lower:]')
# The service's own type is one the kit creates, so it passes this check. The
# next check refuses it unless --remove-leftovers or --only was given, and says
# to run terraform destroy first. Refusing it here would wrongly say the kit did
# not create it.
allowed="$allowed $primary_lower"
while IFS= read -r type; do
  [[ -n $type ]] || continue
  lower=$(printf '%s' "$type" | tr '[:upper:]' '[:lower:]')
  if [[ " $allowed " != *" $lower "* ]]; then
    echo "$rg holds a resource of type $type, which this kit does not create. Refusing to delete it." >&2
    exit 1
  fi
done <<<"$types"

primary=$(az resource list -g "$rg" --resource-type "$SVC_PRIMARY_TYPE" --query "length(@)" -o tsv --only-show-errors)
if ((!leftovers)) && [[ -z $only && $primary != "0" ]]; then
  echo "$rg still holds $primary $SVC_PRIMARY_LABEL(s). Run terraform destroy first." >&2
  exit 1
fi

locks=$(az lock list -g "$rg" --query "length(@)" -o tsv --only-show-errors)
if ((!leftovers)) && [[ $locks != "0" ]]; then
  echo "$rg still holds $locks management lock(s). Remove them first." >&2
  exit 1
fi

if ((leftovers)); then
  # The only lock a kit makes is the one its module puts on the service's own
  # resource, so its scope is such a resource in this group. Any other lock, such as
  # one on the group placed by its owner, is not the kit's. Check all of them
  # before deleting anything.
  lock_list=$(az lock list -g "$rg" --query "[].[id,name]" -o tsv --only-show-errors)
  rg_lower=$(printf '%s' "$rg" | tr '[:upper:]' '[:lower:]')
  kit_locks=""
  foreign=""
  while IFS=$'\t' read -r id name; do
    [[ -n $id ]] || continue
    lower=$(printf '%s' "$id" | tr '[:upper:]' '[:lower:]')
    if ((SVC_HAS_LOCK)) && [[ $lower == */resourcegroups/$rg_lower/providers/$primary_lower/*/providers/microsoft.authorization/locks/* ]]; then
      kit_locks="${kit_locks}${id}"$'\t'"${name}"$'\n'
    else
      foreign="${foreign} ${name}"
    fi
  done <<<"$lock_list"
  if [[ -n $foreign ]]; then
    echo "$rg holds a lock the kit did not create$SVC_FOREIGN_LOCK:$foreign. Refusing to remove it. Ask its owner to remove it, then run this again." >&2
    exit 1
  fi
  echo "Removing leftovers in $rg." >&2
  # Locks first, because a lock blocks the deletes after it.
  while IFS=$'\t' read -r id name; do
    [[ -n $id ]] || continue
    echo "Removing lock $name" >&2
    az lock delete --ids "$id" --only-show-errors
  done <<<"$kit_locks"
  primary_list=$(az resource list -g "$rg" --resource-type "$SVC_PRIMARY_TYPE" --query "[].[id,name]" -o tsv --only-show-errors)
  while IFS=$'\t' read -r id name; do
    [[ -n $id ]] || continue
    echo "Removing $SVC_PRIMARY_LABEL $name" >&2
    az resource delete --ids "$id" --only-show-errors
  done <<<"$primary_list"
fi

if [[ -n $acr_tfdir ]]; then
  # Each deletion is checked against the saved plan, state and scoped inventory.
  # Azure removes the NIC with its endpoint and the subnet with its virtual network.
  confirm_removal group-cleanup "$only"
  endpoint_ids=$(az resource list -g "$rg" --resource-type Microsoft.Network/privateEndpoints --query '[].id' -o tsv --only-show-errors)
  if [[ -n $endpoint_ids ]]; then
    confirm_removal delete-member "$endpoint_ids"
    az resource delete --ids "$endpoint_ids" --only-show-errors
  fi
  confirm_removal delete-member "$only"
  az resource delete --ids "$only" --only-show-errors
  zone_ids=$(az resource list -g "$rg" --resource-type Microsoft.Network/privateDnsZones --query '[].id' -o tsv --only-show-errors)
  if [[ -n $zone_ids ]]; then
    if [[ $zone_ids == *$'\n'* ]]; then exit 1; fi
    link_ids=$(az network private-dns link vnet list -g "$rg" -z "${zone_ids##*/}" --query '[].id' -o tsv --only-show-errors)
    if [[ -n $link_ids ]]; then
      confirm_removal delete-member "$link_ids"
      az resource delete --ids "$link_ids" --only-show-errors
    fi
    confirm_removal delete-member "$zone_ids"
    az resource delete --ids "$zone_ids" --only-show-errors
  fi
  vnet_ids=$(az resource list -g "$rg" --resource-type Microsoft.Network/virtualNetworks --query '[].id' -o tsv --only-show-errors)
  if [[ -n $vnet_ids ]]; then
    confirm_removal delete-member "$vnet_ids"
    az resource delete --ids "$vnet_ids" --only-show-errors
  fi
elif [[ -n $only ]]; then
  ids=$(az resource list -g "$rg" --query "[].id" -o tsv --only-show-errors)
  only_lower=$(printf '%s' "$only" | tr '[:upper:]' '[:lower:]')
  mine=""
  others=""
  while IFS= read -r id; do
    [[ -n $id ]] || continue
    if [[ $(printf '%s' "$id" | tr '[:upper:]' '[:lower:]') == "$only_lower" ]]; then
      mine=$id
    else
      others="$others ${id##*/}"
    fi
  done <<<"$ids"
  if [[ -n $others ]]; then
    echo "$rg holds resources other than the one named:$others. Refusing to delete anything." >&2
    exit 1
  fi
  if [[ -n $mine ]]; then
    echo "Removing $SVC_PRIMARY_LABEL ${mine##*/}" >&2
    confirm_removal delete-member "$mine"
    az resource delete --ids "$mine" --only-show-errors
  fi
fi

if ((keep_group || leftovers)) || [[ -n $only || -n $guard_work ]]; then
  # With --only the list below finds nothing: the one resource is already gone.
  [[ -n $only ]] || echo "Deleting every resource in $rg." >&2
  # Order matters, and each service.sh lists it.
  delete_order=$SVC_DELETE_ORDER
  [[ -z $only ]] || delete_order=""
  for type in $delete_order; do
    ids=$(az resource list -g "$rg" --resource-type "$type" --query "[].id" -o tsv --only-show-errors)
    while IFS= read -r id; do
      [[ -n $id ]] || continue
      echo "Removing ${type##*/} ${id##*/}" >&2
      confirm_removal delete-member "$id"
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
    finish
  fi
fi

echo "Deleting $rg (waits until it finishes)." >&2
confirm_removal delete-empty-group
az group delete --name "$rg" --yes --only-show-errors
echo "Deleted. Confirm with: az group exists --name $rg" >&2
finish
