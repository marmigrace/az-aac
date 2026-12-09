# shellcheck shell=bash
# shellcheck disable=SC2034
# Shared by run.sh, prerequisites.sh, teardown.sh and setup-groups.sh. Source it;
# do not run it. It reads the test settings from config.sh.

# shellcheck source=./config.sh
. "$(dirname "${BASH_SOURCE[0]}")/config.sh"

# shellcheck disable=SC2034
SERVICES="event-hubs virtual-network container-registry key-vault kubernetes-service postgresql-flexible-server log-analytics-workspace"
# Resources with no kit yet. Only setup-groups.sh reads this list, so the test
# identity has access to their groups before the kit exists. run.sh,
# prerequisites.sh and teardown.sh do not know these names and refuse them.
# When a kit is added, move the name from here to SERVICES and to load_service.
# log-analytics is the exception. Its group holds the shared observability sink,
# which no test may delete, so it stays here. The Log Analytics workspace kit
# (log-analytics-workspace in SERVICES) has its own group and name.
# shellcheck disable=SC2034
ACCESS_ONLY="log-analytics managed-identity blob-storage service-bus container-apps azure-sql app-service functions api-management"

# Set $code from $location, or say why not and return 1. Names use the code,
# never the region word. A location that config.sh does not list is refused.
# shellcheck disable=SC2154
require_region() {
  if ! code=$(region_code "$location" 2>/dev/null); then
    echo "Location $location is not in config.sh. Add its Microsoft Cloud Adoption Framework region code there. Nothing was changed." >&2
    return 1
  fi
}

# Replace subscription paths and GUIDs before anything from an az or Terraform
# error reaches the terminal or a CI log.
scrub() {
  sed -E -e 's#/subscriptions/[^[:space:]"]*#/subscriptions/<sub>#g' \
    -e 's/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/<guid>/g'
}

# Print the resource ID of the shared Log Analytics workspace (LAW_* in config.sh).
# It only reads. The ID holds the subscription ID, so it goes to stdout for the
# caller to keep in a variable, never to a log.
workspace_id() {
  local out
  # shellcheck disable=SC2154
  if ! out=$(az monitor log-analytics workspace show -g "$LAW_GROUP" -n "$LAW_NAME" --query id -o tsv --only-show-errors 2>&1); then
    printf '%s\n' "$out" | scrub >&2
    echo "Cannot read the shared workspace $LAW_NAME. Run setup-groups.sh first." >&2
    return 1
  fi
  printf '%s\n' "${out##*$'\n'}"
}

# Set WORKSPACE_ID, exported, for a kit to pass to a module's diagnostic_settings.
# On failure WORKSPACE_ID is empty and the return code is 1.
export_workspace_id() {
  WORKSPACE_ID=$(workspace_id) || return 1
  export WORKSPACE_ID
}

# Set the group, marker, providers and lock for a resource in ACCESS_ONLY. It
# reads $service, $location and $suffix. It loads no kit, so a name in
# ACCESS_ONLY is still an unknown service to load_service.
# SVC_HAS_LOCK is 1 where the test will make a delete lock. The standards for
# Blob Storage, Service Bus, API Management and Azure SQL require a
# CanNotDelete lock. Container Apps, App Service and Functions have no lock
# requirement in a standard yet, so 1 is a placeholder to confirm when the kit is
# written. The log-analytics group holds the shared sink and never gets a lock role,
# so it gets 0. Managed identity has no standard, so it gets 0 too.
# PostgreSQL also gets 0: its standard requires a CanNotDelete lock (PG-STD-007),
# the module leaves it off by default, and this kit does not yet make or test one.
# shellcheck disable=SC2034,SC2154
load_access_only() {
  SVC_HAS_LOCK=1
  case $service in
    log-analytics)
      SVC_RG="rg-aactest-law-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.OperationalInsights Microsoft.Insights"
      SVC_HAS_LOCK=0 ;;
    managed-identity)
      SVC_RG="rg-aactest-mi-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.ManagedIdentity Microsoft.Authorization"
      SVC_HAS_LOCK=0 ;;
    blob-storage)
      SVC_RG="rg-aactest-blob-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.Storage Microsoft.Network Microsoft.Authorization" ;;
    service-bus)
      SVC_RG="rg-aactest-sb-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.ServiceBus Microsoft.Network Microsoft.Authorization" ;;
    container-apps)
      SVC_RG="rg-aactest-ca-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.App Microsoft.OperationalInsights Microsoft.Network" ;;
    azure-sql)
      SVC_RG="rg-aactest-sql-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.Sql Microsoft.Network Microsoft.Authorization" ;;
    app-service)
      SVC_RG="rg-aactest-app-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.Web Microsoft.Storage Microsoft.Network Microsoft.Authorization" ;;
    functions)
      SVC_RG="rg-aactest-fn-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.Web Microsoft.Storage Microsoft.Network Microsoft.Authorization" ;;
    api-management)
      SVC_RG="rg-aactest-apim-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.ApiManagement Microsoft.Network Microsoft.Authorization" ;;
    *) return 1 ;;
  esac
  SVC_MARKER="aac-${service}-test"
  SVC_CLUSTER_IDENTITY=""
}

# Load <service>/service.sh. It reads $service, $location, $suffix and $KIT.
load_service() {
  # shellcheck disable=SC2154
  case $service in
    event-hubs | virtual-network | container-registry | key-vault | kubernetes-service | postgresql-flexible-server | log-analytics-workspace) ;;
    *) return 1 ;;
  esac
  # Set only by a service that needs them. Cleared so one service's value never
  # carries into the next when several are loaded.
  # SVC_NODE_GROUP: a second group that Azure makes and removes with the resource.
  # SVC_CLUSTER_IDENTITY: an identity setup-groups.sh makes for the resource.
  SVC_NODE_GROUP=""
  SVC_CLUSTER_IDENTITY=""
  # shellcheck source=/dev/null
  . "$KIT/$service/service.sh"
}
