# shellcheck shell=bash
# shellcheck disable=SC2034
# Shared by run.sh, prerequisites.sh, teardown.sh and setup-groups.sh. Source it;
# do not run it. It reads the test settings from config.sh.

# shellcheck source=./config.sh
. "$(dirname "${BASH_SOURCE[0]}")/config.sh"

# shellcheck disable=SC2034
SERVICES="event-hubs virtual-network container-registry key-vault kubernetes-service postgresql-flexible-server managed-identity log-analytics-workspace hub-spoke-platform"
# Resources with no kit yet. Only setup-groups.sh reads this list, so the test
# identity has access to their groups before the kit exists. run.sh,
# prerequisites.sh and teardown.sh do not know these names and refuse them.
# When a kit is added, move the name from here to SERVICES and to load_service.
# log-analytics is the exception. Its group holds the shared observability sink,
# which no test may delete, so it stays here. The Log Analytics workspace kit
# (log-analytics-workspace in SERVICES) has its own group and name.
# shellcheck disable=SC2034
ACCESS_ONLY="log-analytics blob-storage service-bus container-apps azure-sql app-service functions api-management"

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

# Step 1 for a kit that proves its logs reach the shared workspace. It reads the
# workspace and puts its ID in TF_VAR_log_analytics_workspace_id for the example
# root. The ID stays in the environment: it holds the subscription ID, so it is
# not put on a command line or in a log. Records the step 1 FAIL itself.
# shellcheck disable=SC2154
require_diagnostic_workspace() {
  if ! export_workspace_id; then
    record 1 prerequisites FAIL "the shared Log Analytics workspace cannot be read, so diagnostics have nowhere to go."
    return 1
  fi
  export TF_VAR_log_analytics_workspace_id=$WORKSPACE_ID
}

# Step 5b for a kit that proves its logs reach the shared workspace. A kit's
# svc_diagnostics supplies the parts that differ and this waits and records:
#   $1 the table to read, for the messages
#   $2 the KQL where clause that picks this run's resource, for example
#      "_ResourceId =~ '<id>'". The query counts the matching rows and measures
#      the ingestion delay
#   $3 what the first row is timed from, for example "the first audit event"
#   $4 the name of a function that makes one event, or "" for a resource that
#      logs on its own. It runs once, then again every DIAG_RESEND_SECONDS,
#      because an event sent before the setting took effect may never be logged.
#   $5 a sentence for the PASS line about what the event was (optional)
#   $6 the table name to show in messages, when $1 is a longer query such as a
#      union of two tables (optional, default $1)
# DIAG_WAIT_SECONDS (900), DIAG_POLL_SECONDS (30) and DIAG_RESEND_SECONDS (300)
# set the timing. It fails if no row arrives in time. It only reads the shared
# workspace. It runs inside run.sh and uses its WORK, record, scrub and show_tail.
# shellcheck disable=SC2154
diagnostics_wait_for_rows() {
  local table=$1 where=$2 since=$3 event=$4 note=${5:-} label=${6:-$1}
  local wait=${DIAG_WAIT_SECONDS:-900} poll=${DIAG_POLL_SECONDS:-30} resend=${DIAG_RESEND_SECONDS:-300}
  local customer query body out rows ingest start now elapsed last_event sent=0 sent_text=""
  if ! customer=$(az monitor log-analytics workspace show -g "$LAW_GROUP" -n "$LAW_NAME" --query customerId -o tsv --only-show-errors 2>"$WORK/step5b.log") || [[ -z $customer ]]; then
    show_tail "$WORK/step5b.log"
    record 5b diagnostics FAIL "could not read the shared workspace's customer ID to query it."
    return 1
  fi
  query="$table | where $where | summarize rows=count(), ingest_seconds=datetime_diff('second', min(ingestion_time()), min(TimeGenerated))"
  body=$(jq -nc --arg q "$query" '{query: $q}')
  if [[ -n $event ]]; then
    : >"$WORK/step5b-event.log"
    if ! "$event"; then
      show_tail "$WORK/step5b-event.log"
      record 5b diagnostics FAIL "the event could not be made.${DIAG_EVENT_ERROR:+ $DIAG_EVENT_ERROR}"
      return 1
    fi
    sent=1
  fi
  start=$(date +%s)
  last_event=$start
  while :; do
    now=$(date +%s)
    elapsed=$((now - start))
    # A table that has no data yet may not exist, so a failed query means not yet.
    if out=$(az rest --method post --url "https://api.loganalytics.io/v1/workspaces/$customer/query" --resource https://api.loganalytics.io --body "$body" --only-show-errors 2>>"$WORK/step5b.log"); then
      rows=$(jq -r '.tables[0].rows[0][0] // 0' <<<"$out" 2>/dev/null)
      ingest=$(jq -r '.tables[0].rows[0][1] // "unknown"' <<<"$out" 2>/dev/null)
      if [[ $rows =~ ^[0-9]+$ ]] && ((rows > 0)); then
        ((sent > 0)) && sent_text="$sent sent, "
        record 5b diagnostics PASS "$rows $label rows. First row seen $elapsed seconds after $since (${sent_text}polled every $poll seconds). Azure's own ingestion delay was $ingest seconds.${note:+ $note}"
        return 0
      fi
    fi
    if ((elapsed >= wait)); then
      tail -n 5 "$WORK/step5b.log" | scrub >&2
      record 5b diagnostics FAIL "no $label row arrived within $elapsed seconds${event:+ ($sent events sent)}. The setting may be wrong, the table may be late, or the query may lack rights."
      return 1
    fi
    sleep "$poll"
    if [[ -n $event ]]; then
      now=$(date +%s)
      # No event once the wait is over: it could not be read back.
      if ((now - last_event >= resend && now - start < wait)); then
        "$event" && sent=$((sent + 1))
        last_event=$now
      fi
    fi
  done
}

# Set the group, marker, providers and lock for a resource in ACCESS_ONLY. It
# reads $service, $location and $suffix. It loads no kit, so a name in
# ACCESS_ONLY is still an unknown service to load_service.
# SVC_HAS_LOCK is 1 where the test will make a delete lock. The standards for
# Blob Storage, Service Bus, API Management and Azure SQL require a
# CanNotDelete lock. Container Apps, App Service and Functions have no lock
# requirement in a standard yet, so 1 is a placeholder to confirm when the kit is
# written. The log-analytics group holds the shared sink and never gets a lock role,
# so it gets 0.
# shellcheck disable=SC2034,SC2154
load_access_only() {
  SVC_HAS_LOCK=1
  case $service in
    log-analytics)
      SVC_RG="rg-aactest-law-test-${code}-${suffix}"
      SVC_PROVIDERS="Microsoft.OperationalInsights Microsoft.Insights"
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
    event-hubs | virtual-network | container-registry | key-vault | kubernetes-service | postgresql-flexible-server | managed-identity | log-analytics-workspace | hub-spoke-platform) ;;
    *) return 1 ;;
  esac
  # Set only by a service that needs them. Cleared so one service's value never
  # carries into the next when several are loaded.
  # SVC_NODE_GROUP: a second group that Azure makes and removes with the resource.
  # SVC_CLUSTER_IDENTITY: an identity setup-groups.sh makes for the resource.
  # SVC_TF_SOURCE: a Terraform root other than examples/<service>, relative to infra/terraform.
  # SVC_LOCAL_STATE: 1 where the root declares a remote backend the test cannot use.
  SVC_NODE_GROUP=""
  SVC_CLUSTER_IDENTITY=""
  SVC_TF_SOURCE=""
  SVC_LOCAL_STATE=""
  # shellcheck source=/dev/null
  . "$KIT/$service/service.sh"
}
