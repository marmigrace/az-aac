#!/usr/bin/env bash
# Create the test prerequisites for the Event Hubs example: a resource group, a
# virtual network with one private endpoint subnet, the
# privatelink.servicebus.windows.net private DNS zone and its network link.
# Safe to run again: it creates only what is missing. A group that already
# exists with the tag is used as it is.
#
# Usage: ./prerequisites.sh <location> <suffix> <subscription>
#   location  Azure region name, for example australiaeast
#   suffix    1 to 6 lower-case letters or digits, for example 001
#   subscription  Name or ID of the test subscription you expect to be signed in to.
#             The script stops if `az account show` does not match it.
#
# The resource group is tagged created-by=aac-event-hubs-test. If the group
# already exists without that tag, the script stops, because teardown.sh would
# later delete it.
#
# Sign in first. Set AZURE_CONFIG_DIR yourself if you keep a separate profile.
# Progress goes to stderr. Stdout is three export lines, so you can run:
#   eval "$(./prerequisites.sh australiaeast 001 "$SUBSCRIPTION")"
set -euo pipefail

usage() {
  echo "Usage: $0 <location> <suffix> <subscription>" >&2
  exit 2
}

[[ $# -eq 3 ]] || usage
location=$1
suffix=$2
expected=$3
[[ -n ${expected// /} ]] || usage
[[ $location =~ ^[a-z0-9]+$ ]] || { echo "Location must be a region name such as australiaeast." >&2; exit 2; }
[[ $suffix =~ ^[a-z0-9]{1,6}$ ]] || { echo "Suffix must be 1 to 6 lower-case letters or digits." >&2; exit 2; }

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

# Keep these names in step with teardown.sh and the README.
rg="rg-aactest-evh-test-${suffix}"
vnet="vnet-aactest-evh-test-${location}-${suffix}"
subnet="snet-aactest-evh-test-${location}-${suffix}"
zone="privatelink.servicebus.windows.net"
link="link-${vnet}"
tags=(cost_centre=test owner=test environment=test data_classification=public)
marker_key="created-by"
marker_value="aac-event-hubs-test"

for provider in Microsoft.EventHub Microsoft.Network Microsoft.Authorization; do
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
  if [[ $marker != "$marker_value" ]]; then
    echo "Resource group $rg already exists and lacks the tag $marker_key=$marker_value." >&2
    echo "This script did not create it, and teardown.sh would delete it. Pick another suffix. Stopping." >&2
    exit 1
  fi
else
  echo "Resource group $rg" >&2
  az group create --name "$rg" --location "$location" --tags "${tags[@]}" "$marker_key=$marker_value" --only-show-errors -o none
fi

if ! az network vnet show -g "$rg" -n "$vnet" --only-show-errors >/dev/null 2>&1; then
  echo "Virtual network $vnet" >&2
  az network vnet create -g "$rg" -n "$vnet" --location "$location" \
    --address-prefixes 192.0.2.0/24 --tags "${tags[@]}" --only-show-errors -o none
fi

if ! az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --only-show-errors >/dev/null 2>&1; then
  echo "Subnet $subnet" >&2
  az network vnet subnet create -g "$rg" --vnet-name "$vnet" -n "$subnet" \
    --address-prefixes 192.0.2.0/27 --only-show-errors -o none
fi

if ! az network private-dns zone show -g "$rg" -n "$zone" --only-show-errors >/dev/null 2>&1; then
  echo "Private DNS zone $zone" >&2
  az network private-dns zone create -g "$rg" -n "$zone" --tags "${tags[@]}" --only-show-errors -o none
fi

if ! az network private-dns link vnet show -g "$rg" -z "$zone" -n "$link" --only-show-errors >/dev/null 2>&1; then
  echo "DNS zone link $link" >&2
  vnet_id=$(az network vnet show -g "$rg" -n "$vnet" --query id -o tsv --only-show-errors)
  az network private-dns link vnet create -g "$rg" -z "$zone" -n "$link" \
    --virtual-network "$vnet_id" --registration-enabled false --only-show-errors -o none
fi

subnet_id=$(az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --query id -o tsv --only-show-errors)
zone_id=$(az network private-dns zone show -g "$rg" -n "$zone" --query id -o tsv --only-show-errors)

echo "Prerequisites are ready." >&2
printf 'export RG_NAME=%q\n' "$rg"
printf 'export SUBNET_ID=%q\n' "$subnet_id"
printf 'export DNS_ZONE_ID=%q\n' "$zone_id"
