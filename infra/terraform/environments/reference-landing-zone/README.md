# Reference landing zone

This directory is reserved for the Terraform environment that composes modules
across domains. Individual modules remain flat under
[`modules/`](../../modules/) and must not call sibling modules.

This is scaffolding only. No deployable Terraform configuration is provided
yet. Future configurations must document prerequisites, inputs, state
management, guardrails, validation, and operational responsibilities.
