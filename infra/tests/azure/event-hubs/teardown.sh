#!/usr/bin/env bash
# Event Hubs teardown through the shared script. The Azure test workflow calls
# this path. The arguments are those of ../teardown.sh without the service name.
exec bash "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)/teardown.sh" event-hubs "$@"
