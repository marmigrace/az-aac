# shellcheck shell=bash
# What differs for PostgreSQL. Sourced by lib.sh. The functions run inside run.sh
# or prerequisites.sh and use their variables.
#
# The server uses Microsoft Entra authentication only, so the kit makes no
# password and writes none to a file or log. It connects to no database. A
# deleted server frees its name at once, and the kit makes a new name each run
# anyway because server names are unique across Azure.
# shellcheck disable=SC2034,SC2154

SVC_TITLE="PostgreSQL"
SVC_RG="rg-aactest-postgresql-test-${code}-${suffix}"
SVC_POLICY_DIR=postgresql
SVC_MARKER=aac-postgresql-test
SVC_PROVIDERS="Microsoft.DBforPostgreSQL Microsoft.Network Microsoft.Authorization"
SVC_MODULE=data/postgresql-flexible-server
# The example also calls the diagnostic-setting module (PG-STD-006).
SVC_PLAN_TYPES="azurerm_postgresql_flexible_server azurerm_postgresql_flexible_server_configuration azurerm_postgresql_flexible_server_active_directory_administrator azurerm_private_endpoint azurerm_management_lock azurerm_monitor_diagnostic_setting"
SVC_OUTPUTS="id name fqdn"
# One resource at a time. The module makes several server configuration
# resources, and a server takes one change at a time. A first real run applied
# in parallel and failed once with ServerIsBusy. The cause is not confirmed.
SVC_APPLY_ARGS=(-parallelism=1)
# Teardown: the resource under test, then what else the kit may find in the group.
SVC_PRIMARY_TYPE=Microsoft.DBforPostgreSQL/flexibleServers
SVC_PRIMARY_LABEL="PostgreSQL server"
SVC_OTHER_TYPES="microsoft.network/virtualnetworks microsoft.network/privatednszones microsoft.network/privatednszones/virtualnetworklinks microsoft.network/privateendpoints microsoft.network/networkinterfaces"
SVC_DELETE_ORDER="Microsoft.Network/privateEndpoints Microsoft.Network/privateDnsZones/virtualNetworkLinks Microsoft.Network/privateDnsZones Microsoft.Network/virtualNetworks"
# The kit makes the CanNotDelete lock (PG-STD-007). run.sh removes it with its own
# plan before the destroy, because a locked server cannot be destroyed.
SVC_HAS_LOCK=1
SVC_TF_DESTROY=1
SVC_FOREIGN_LOCK=", not on a PostgreSQL server"
SVC_DRIFT_WHAT="turn off required secure transport"
SVC_DRIFT_VALUE=off
SVC_DRIFT_ATTRIBUTE=require_secure_transport
SVC_DRIFT_REQUIREMENT=PG-STD-003

# Azure stores an administrator name of at most 63 characters, observed in one
# real run and not checked against Microsoft Learn. A longer name, such as a
# guest user's #EXT# sign-in name, is stored cut short, so the next plan sees a
# changed name and replaces the administrator. Stop here instead of cutting the
# name. An identity that cannot be read is left to the later step that needs it.
pg_check_admin_name() {
  local admin name
  admin=$(pg_entra_administrator) || return 0
  name=$(jq -r '.principal_name' <<<"$admin")
  if ((${#name} > 63)); then
    echo "The Microsoft Entra administrator name is ${#name} characters long, over the 63 Azure stores. Azure would store it cut short and Terraform would plan to replace the administrator. Set PG_ENTRA_ADMIN_NAME, PG_ENTRA_ADMIN_OBJECT_ID and PG_ENTRA_ADMIN_TYPE (User, ServicePrincipal or Group) to a shorter name, such as a managed identity or a group. Stopping before the test network is made." >&2
    return 1
  fi
}

svc_prerequisites() {
  pg_check_admin_name || exit 1
  local vnet="vnet-aactest-postgresql-test-${code}-${suffix}"
  local subnet="snet-aactest-postgresql-test-${code}-${suffix}"
  local zone="privatelink.postgres.database.azure.com"
  local link="link-${vnet}" vnet_id subnet_id zone_id

  if ! az network vnet show -g "$rg" -n "$vnet" --only-show-errors >/dev/null 2>&1; then
    echo "Virtual network $vnet" >&2
    az network vnet create -g "$rg" -n "$vnet" --location "$location" \
      --address-prefixes 198.51.100.0/24 --tags "${TEST_TAGS[@]}" --only-show-errors -o none
  fi

  if ! az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --only-show-errors >/dev/null 2>&1; then
    echo "Subnet $subnet" >&2
    az network vnet subnet create -g "$rg" --vnet-name "$vnet" -n "$subnet" \
      --address-prefixes 198.51.100.0/27 --only-show-errors -o none
  fi

  if ! az network private-dns zone show -g "$rg" -n "$zone" --only-show-errors >/dev/null 2>&1; then
    echo "Private DNS zone $zone" >&2
    az network private-dns zone create -g "$rg" -n "$zone" --tags "${TEST_TAGS[@]}" --only-show-errors -o none
  fi

  if ! az network private-dns link vnet show -g "$rg" -z "$zone" -n "$link" --only-show-errors >/dev/null 2>&1; then
    echo "DNS zone link $link" >&2
    vnet_id=$(az network vnet show -g "$rg" -n "$vnet" --query id -o tsv --only-show-errors)
    az network private-dns link vnet create -g "$rg" -z "$zone" -n "$link" \
      --virtual-network "$vnet_id" --registration-enabled false --only-show-errors -o none
  fi

  subnet_id=$(az network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$subnet" --query id -o tsv --only-show-errors)
  zone_id=$(az network private-dns zone show -g "$rg" -n "$zone" --query id -o tsv --only-show-errors)
  EXPORTS=$(printf 'export SUBNET_ID=%q\nexport DNS_ZONE_ID=%q' "$subnet_id" "$zone_id")$'\n'
}

svc_check_prerequisites() {
  if [[ -z ${RG_NAME:-} || -z ${SUBNET_ID:-} || -z ${DNS_ZONE_ID:-} ]]; then
    record 1 prerequisites FAIL "RG_NAME, SUBNET_ID or DNS_ZONE_ID is empty."
    return 1
  fi
  if [[ $SUBNET_ID != */subnets/snet-aactest-postgresql-test-$code-$suffix || $DNS_ZONE_ID != */privateDnsZones/privatelink.postgres.database.azure.com ]]; then
    record 1 prerequisites FAIL "the subnet or DNS zone ID does not end as expected."
    return 1
  fi
  # The shared workspace is read, never changed.
  require_diagnostic_workspace || return 1
  record 1 prerequisites PASS "resource group, network, subnet, DNS zone and the shared workspace are ready."
}

# A new name each run: eight random hex characters, 23 characters in all. With
# no random part the name is left empty, so the plan fails instead of reusing one.
pg_new_name() {
  local token
  token=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')
  [[ $token =~ ^[0-9a-f]{8}$ ]] || return 1
  printf 'pg-%s-test-%s' "aac$token" "$suffix"
}

# The Microsoft Entra administrator is whoever is signed in, so the test needs no
# stored identity. A pipeline that cannot read its own identity from the
# directory sets PG_ENTRA_ADMIN_OBJECT_ID, PG_ENTRA_ADMIN_NAME and, for anything
# but a group, PG_ENTRA_ADMIN_TYPE (User or ServicePrincipal). Prints a JSON
# object for the module. It prints nothing and fails if no identity can be found.
pg_entra_administrator() {
  local tenant object name type client
  tenant=$(az account show --query tenantId -o tsv --only-show-errors 2>/dev/null) || return 1
  if [[ -n ${PG_ENTRA_ADMIN_OBJECT_ID:-} && -n ${PG_ENTRA_ADMIN_NAME:-} ]]; then
    object=$PG_ENTRA_ADMIN_OBJECT_ID
    name=$PG_ENTRA_ADMIN_NAME
    type=${PG_ENTRA_ADMIN_TYPE:-Group}
  elif object=$(az ad signed-in-user show --query id -o tsv --only-show-errors 2>/dev/null) && [[ -n $object ]]; then
    name=$(az ad signed-in-user show --query userPrincipalName -o tsv --only-show-errors 2>/dev/null)
    type=User
  else
    client=$(az account show --query user.name -o tsv --only-show-errors 2>/dev/null)
    object=$(az ad sp show --id "$client" --query id -o tsv --only-show-errors 2>/dev/null)
    name=$(az ad sp show --id "$client" --query displayName -o tsv --only-show-errors 2>/dev/null)
    type=ServicePrincipal
  fi
  [[ -n $tenant && -n $object && -n $name ]] || return 1
  jq -cn --arg t "$tenant" --arg o "$object" --arg n "$name" --arg y "$type" \
    '{tenant_id: $t, object_id: $o, principal_name: $n, principal_type: $y}'
}

# AAC_PG_SERVER_NAME fixes the name for a reviewed run, so a plan scope written
# beforehand can match it. Unset or empty keeps the random name, which the plan
# guard refuses. It must look like pg-aactest-<word>-test-001. Server names are
# unique across Azure, so choose a new word for each reviewed run.
pg_fixed_name() {
  [[ ${#AAC_PG_SERVER_NAME} -le 58 && $AAC_PG_SERVER_NAME =~ ^(pg)-aactest-[a-z0-9]+(-[a-z0-9]+)*-test-"$suffix"$ ]] && printf '%s' "$AAC_PG_SERVER_NAME"
}

svc_vars() {
  if [[ -n ${AAC_PG_SERVER_NAME:-} ]]; then
    PG_NAME=$(pg_fixed_name) || {
      echo "AAC_PG_SERVER_NAME must look like pg-aactest-<word>-test-$suffix (lower case, at most 58 characters)." >&2
      return 1
    }
  else
    PG_NAME=$(pg_new_name) || PG_NAME=""
  fi
  # The module's own setting points straight at the server, which the plan guard can prove.
  # Server logs only, to a resource-specific table. The workspace ID stays in the environment.
  TF_VAR_diagnostic_settings=$(jq -cn --arg w "${WORKSPACE_ID:-}" --arg n "diag-$PG_NAME" \
    'if $w == "" then {} else {server_logs: {name: $n, log_categories: ["PostgreSQLLogs"], log_groups: [], metric_categories: [], workspace_resource_id: $w}} end')
  export TF_VAR_diagnostic_settings
  if TF_VAR_entra_administrator=$(pg_entra_administrator); then
    export TF_VAR_entra_administrator
  else
    unset TF_VAR_entra_administrator
    echo "Cannot find a Microsoft Entra administrator. Sign in as a user, let the identity read its own service principal, or set PG_ENTRA_ADMIN_OBJECT_ID and PG_ENTRA_ADMIN_NAME." >&2
  fi
  VARS=(
    -var-file="$KIT/postgresql-flexible-server/postgresql-flexible-server.tfvars.json"
    -var "location=$location"
    -var "resource_group_name=$RG_NAME"
    -var "name=$PG_NAME"
    -var "private_endpoint_subnet_id=$SUBNET_ID"
    -var "private_dns_zone_id=$DNS_ZONE_ID"
  )
}

# Azure refuses most calls on a server while it is busy (state other than Ready),
# for example right after create or a parameter change, and again after a failed
# delete. Wait until the state reads Ready. The wait is bounded: PG_WAIT_SECONDS
# (default 600) and PG_WAIT_INTERVAL seconds between reads (default 15). Returns 1
# and records a FAIL for step $1 (default 6) if the server is not Ready in time.
# It never reports success without reading Ready.
pg_wait_ready() {
  pg_state_wait && return 0
  record "${1:-6}" "${2:-public-access-disabled}" FAIL "$PG_NOT_READY"
  return 1
}

# The same bounded wait with no record. On failure PG_NOT_READY says why.
pg_state_wait() {
  local limit=${PG_WAIT_SECONDS:-600} every=${PG_WAIT_INTERVAL:-15} start=$SECONDS state=""
  while :; do
    state=$(pg_bounded az postgres flexible-server show --resource-group "$RG_NAME" --name "$PG_NAME" --query state -o tsv --only-show-errors 2>/dev/null) || state=""
    [[ $state == "Ready" ]] && return 0
    ((SECONDS - start >= limit)) && break
    sleep "$every"
  done
  PG_NOT_READY="the server was not Ready after $limit seconds (last state: ${state:-unreadable})."
  return 1
}

# Run a command, cut off after PG_AZ_TIMEOUT seconds (default 600). az has no
# timeout option, and macOS has no timeout command.
pg_bounded() {
  perl -e 'alarm shift; exec @ARGV or exit 127' "${PG_AZ_TIMEOUT:-600}" "$@"
}

# run.sh calls this before the destroy and again if the destroy fails. A run whose
# apply never made the server has nothing to wait for, so it returns at once.
svc_wait_ready() {
  if ! tf state list 2>/dev/null | grep -q 'azurerm_postgresql_flexible_server\.'; then return 0; fi
  pg_wait_ready "$@"
}

# PG-STD-001: public network access is off and there are no firewall rules.
# as-built.yaml reads both through the REST API. This reads them again through
# the CLI, a second path, and changes nothing.
#   1. Read the public network access setting. It must read Disabled.
#   2. Try to list the firewall rules. Azure refuses the list on a server without
#      public access, so that refusal is accepted only after step 1 read
#      Disabled, and the PASS says the list was not proven empty. A list that
#      works must be empty. Any other error is a FAIL.
svc_step6() {
  local access count err="$WORK/step6-firewall-rules.err" refusal
  refusal="Firewall rule operations are not supported for a server without public access enabled"
  pg_wait_ready || return 1
  if ! access=$(az postgres flexible-server show --resource-group "$RG_NAME" --name "$PG_NAME" --query network.publicNetworkAccess -o tsv --only-show-errors 2>"$err") || [[ -z $access ]]; then
    scrub <"$err" >&2
    record 6 public-access-disabled FAIL "the CLI could not read the public network access setting. Its error is above."
    return 1
  fi
  if [[ $access != "Disabled" ]]; then
    SKIP_PROOF=1
    record 6 public-access-disabled FINDING "PG-STD-001 failed on real Azure: public network access reads $access, not Disabled."
    return 1
  fi
  if ! count=$(az postgres flexible-server firewall-rule list --resource-group "$RG_NAME" --name "$PG_NAME" --query "length(@)" -o tsv --only-show-errors 2>"$err"); then
    if grep -qF "$refusal" "$err"; then
      record 6 public-access-disabled PASS "public network access reads Disabled. Azure refused to list the firewall rules for a server without public access, so the list was not proven empty here. The as-built step reads the rules through the REST API."
      return 0
    fi
    # Show the CLI's own error, with IDs scrubbed, so the cause is not lost.
    scrub <"$err" >&2
    record 6 public-access-disabled FAIL "public network access reads Disabled, but the firewall rule list failed with an error other than the expected refusal. Its error is above."
    return 1
  fi
  if [[ $count != "0" ]]; then
    SKIP_PROOF=1
    record 6 public-access-disabled FINDING "PG-STD-001 failed on real Azure: the server has $count firewall rule(s)."
    return 1
  fi
  record 6 public-access-disabled PASS "public network access reads Disabled and the CLI lists no firewall rules."
}

# Prints the value Azure stored. The parameter is dynamic, so no restart is needed.
svc_drift_change() {
  az postgres flexible-server parameter set --resource-group "$RG_NAME" --server-name "$PG_NAME" \
    --name require_secure_transport --value off --query value -o tsv --only-show-errors
}

svc_destroy_proof() { :; }

# Step 5b. Server logs reach the shared workspace (issue 156, PG-STD-006). An idle
# server wrote no row on 12 and 15 December 2026, so the kit makes one
# management-plane event after the setting exists: a restart, then a wait for
# Ready. The kit has no client and no database role, so it makes no connection.
# The poll reads PGSQLServerLogs and, in case the setting did not use resource-specific tables,
# AzureDiagnostics with Category PostgreSQLLogs. The event is repeated only every
# DIAG_RESEND_SECONDS (default 600), because each restart takes minutes. The wait is
# DIAG_WAIT_SECONDS (default 1200). At most two restarts, and none after the wait ends. The query
# counts only rows from after the first restart was asked for. The shared
# diagnostics_wait_for_rows in lib.sh does the waiting and records the one result.
pg_restart_event() {
  DIAG_EVENT_ERROR=""
  ((PG_RESTARTS < 2)) || return 1
  if ! pg_state_wait; then DIAG_EVENT_ERROR=$PG_NOT_READY; return 1; fi
  PG_RESTARTS=$((PG_RESTARTS + 1))
  pg_bounded az postgres flexible-server restart --resource-group "$RG_NAME" --name "$PG_NAME" --only-show-errors -o none 2>>"$WORK/step5b-event.log" || return 1
  if ! pg_state_wait; then DIAG_EVENT_ERROR=$PG_NOT_READY; return 1; fi
}

svc_diagnostics() {
  local server_id since
  if ! server_id=$(tf output -raw id 2>"$WORK/step5b.log") || [[ -z $server_id ]]; then
    record 5b diagnostics FAIL "terraform output did not give the server ID."
    return 1
  fi
  pg_wait_ready 5b diagnostics || return 1
  PG_RESTARTS=0
  since=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  DIAG_WAIT_SECONDS=${DIAG_WAIT_SECONDS:-1200} DIAG_RESEND_SECONDS=${DIAG_RESEND_SECONDS:-600} \
    diagnostics_wait_for_rows "union isfuzzy=true PGSQLServerLogs, AzureDiagnostics" \
    "_ResourceId =~ '$server_id' and TimeGenerated >= datetime($since) and (Type == 'PGSQLServerLogs' or column_ifexists('Category', '') == 'PostgreSQLLogs')" \
    "the server was Ready after the restart" pg_restart_event \
    "The event was a server restart, because the kit gives no client or database role." \
    "PostgreSQL server log (PGSQLServerLogs or AzureDiagnostics)"
}
