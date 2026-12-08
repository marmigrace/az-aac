# shellcheck shell=bash
# Shared by run.sh and teardown.sh. Source it; do not run it.

# Replace subscription paths and GUIDs before anything from an az or Terraform
# error reaches the terminal or a CI log.
scrub() {
  sed -E -e 's#/subscriptions/[^[:space:]"]*#/subscriptions/<sub>#g' \
    -e 's/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}/<guid>/g'
}
