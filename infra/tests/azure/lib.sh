# shellcheck shell=bash
# Shared by run.sh, prerequisites.sh, teardown.sh and setup-groups.sh. Source it;
# do not run it.

# shellcheck disable=SC2034
SERVICES="event-hubs virtual-network container-registry key-vault kubernetes-service postgresql-flexible-server"
# Tags for the test resource groups and for what the kit itself creates.
# shellcheck disable=SC2034
TEST_TAGS=(cost_centre=test owner=test environment=test data_classification=public)

# Replace subscription paths and GUIDs before anything from an az or Terraform
# error reaches the terminal or a CI log.
scrub() {
  sed -E -e 's#/subscriptions/[^[:space:]"]*#/subscriptions/<sub>#g' \
    -e 's/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/<guid>/g'
}

# Load <service>/service.sh. It reads $service, $location, $suffix and $KIT.
load_service() {
  # shellcheck disable=SC2154
  case $service in
    event-hubs | virtual-network | container-registry | key-vault | kubernetes-service | postgresql-flexible-server) ;;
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
