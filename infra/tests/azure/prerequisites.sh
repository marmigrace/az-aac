#!/usr/bin/env bash
# Create what one service's test needs before Terraform runs: the tagged resource
# group, plus anything in <service>/service.sh (Event Hubs and Key Vault also
# need a network and a private DNS zone). Safe to run again: it creates only what is missing. A
# group that already exists with the tag is used as it is.
#
# Usage: ./prerequisites.sh <service> <location> <suffix> <subscription>
#   service   event-hubs, virtual-network, container-registry, key-vault,
#             kubernetes-service, postgresql-flexible-server or managed-identity
#   location  Azure region name. Use TEST_LOCATION from config.sh, which must list it
#   suffix    three-digit instance. Use TEST_SUFFIX from config.sh
#   subscription  Name or ID of the test subscription you expect to be signed in to.
#             The script stops if `az account show` does not match it.
#
# The resource group is tagged created-by=<the kit's marker>. If the group
# already exists without that tag, the script stops, because teardown.sh would
# later delete it.
#
# Sign in first. Set AZURE_CONFIG_DIR yourself if you keep a separate profile.
# Progress goes to stderr. Stdout is export lines, so you can run:
#   eval "$(./prerequisites.sh event-hubs "$TEST_LOCATION" "$TEST_SUFFIX" "$SUBSCRIPTION")"
set -euo pipefail

KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=./lib.sh
. "$KIT/lib.sh"

usage() {
  echo "Usage: $0 <service> <location> <suffix> <subscription>" >&2
  exit 2
}

[[ $# -eq 4 ]] || usage
service=$1
location=$2
suffix=$3
expected=$4
[[ -n ${expected// /} ]] || usage
[[ $location =~ ^[a-z0-9]+$ ]] || { echo "Location must be a region name such as the one in config.sh." >&2; exit 2; }
[[ $suffix =~ ^[0-9]{3}$ ]] || { echo "Suffix must be a three-digit instance such as 001." >&2; exit 2; }
require_region || exit 2
load_service || { echo "Unknown service. Use one of: $SERVICES." >&2; exit 2; }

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
marker_key="created-by"

for provider in $SVC_PROVIDERS; do
  if ! state=$(az provider show --namespace "$provider" --query registrationState -o tsv --only-show-errors 2>/dev/null) || [[ -z $state ]]; then
    echo "Warning: cannot read the registration of $provider (the identity may lack the right). Carrying on." >&2
    continue
  fi
  if [[ $state != "Registered" ]]; then
    echo "Resource provider $provider is $state. Register it yourself, then run this again." >&2
    exit 1
  fi
done

if [[ $(az group exists --name "$rg" --only-show-errors) == "true" ]]; then
  marker=$(az group show --name "$rg" --query "tags.\"$marker_key\"" -o tsv --only-show-errors)
  if [[ $marker != "$SVC_MARKER" ]]; then
    echo "Resource group $rg already exists and lacks the tag $marker_key=$SVC_MARKER." >&2
    echo "This script did not create it, and teardown.sh would delete it. Pick another suffix. Stopping." >&2
    exit 1
  fi
else
  echo "Resource group $rg" >&2
  az group create --name "$rg" --location "$location" --tags "${TEST_TAGS[@]}" "$marker_key=$SVC_MARKER" --only-show-errors -o none
fi

# svc_prerequisites adds any further export lines to EXPORTS.
EXPORTS=""
svc_prerequisites

echo "Prerequisites are ready." >&2
printf 'export RG_NAME=%q\n' "$rg"
printf '%s' "$EXPORTS"
