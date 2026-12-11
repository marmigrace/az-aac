# Terraform orchestration

This repository uses plain Terraform as its only orchestration tool. Each
deployable folder is a Terraform root. A root takes its backend settings with
`terraform init -backend-config`, and
[`scripts/check_backend.py`](../../scripts/check_backend.py) stops a run that
would use local state or a storage key. The container registry example shows
the steps in its
[README](../../infra/terraform/examples/container-registry/README.md).

An earlier version used a Terragrunt unit for the one example. It was removed
because a single root did not need a second tool, its CI job or its pinned
binary. `scripts/check_no_terragrunt.py` fails if the word appears in
`architecture/`, `template/`, `.claude/`, `infra/` or `.github/`, so guidance
does not drift back to an option nobody maintains.

## When to revisit

Revisit this choice if the repository has three or more environments, or roots
that must apply in order. Until then, document the order in each root's README.
A person decides, and records the decision in an ADR.
