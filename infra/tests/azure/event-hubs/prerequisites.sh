#!/usr/bin/env bash
# Event Hubs prerequisites through the shared script. The arguments are those of
# ../prerequisites.sh without the service name.
exec bash "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)/prerequisites.sh" event-hubs "$@"
