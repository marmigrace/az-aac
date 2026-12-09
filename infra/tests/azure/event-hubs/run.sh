#!/usr/bin/env bash
# The Event Hubs test through the shared script. The Azure test workflow calls
# this path. The arguments are those of ../run.sh without the service name.
exec bash "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)/run.sh" event-hubs "$@"
