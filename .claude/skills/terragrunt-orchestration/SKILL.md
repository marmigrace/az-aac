---
name: terragrunt-orchestration
description: Create or change Terragrunt units that orchestrate Azure Terraform roots with safe state handling.
---

# Terragrunt orchestration

Use this skill for Terragrunt configuration, orchestration, state and
validation. For service module or policy implementation, also use the
corresponding project skill.

1. Read `AGENTS.md`, the target Terraform root, existing Terragrunt units and
   state documentation. Establish the intended scope, inputs, owners and
   whether existing state or workspaces must be migrated.
2. Keep `azurerm` modules flat; do not call sibling modules. Compose across
   domains only in `infra/terraform/environments/reference-landing-zone/`.
   A Terragrunt unit must not bypass that boundary.
3. Use an existing approved backend and external authentication. Never commit
   credentials, environment identifiers, state, plans or cache. Document
   backend ownership, least privilege, encryption, locking, recovery and
   state migration. Do not silently fall back to local or empty state.
4. Document source and version selection, required inputs and exact working
   directory. Check that copied roots can resolve their modules and provider
   lockfile. Treat environment and backend changes as migration decisions.
5. Run the narrowest available formatting, configuration, Terraform validation
   and mock or offline tests, including a failure case for missing configuration.
   Record commands, versions, results and any checks not run. Do not treat
   offline validation as evidence of Azure connectivity or backend access.
6. Never apply, destroy, migrate state or provision a backend without explicit
   authorisation. Report unverified live behaviour and obtain the required
   approval before any cloud-side operation.
