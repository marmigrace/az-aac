---
name: terraform-domain-module
description: Use when building or changing a flat, reusable Azure Terraform service module (pinned Azure Verified Module or azurerm).
---

# Terraform domain module

Use this skill when creating or changing a module under
`infra/terraform/modules/<domain>/<service>/`.

1. Read `AGENTS.md` and inspect nearby modules for naming, provider, and
   documentation conventions.
2. Keep the module one level deep in its Azure technical domain. Provide
   `main.tf`, `variables.tf`, `outputs.tf`, and `README.md`.
3. Prefer a pinned Azure Verified Module. Otherwise use `azurerm` resources and explicit typed inputs, validation, and outputs.
   Avoid embedded environment-specific identifiers, secrets, and state.
4. Do not call a sibling module from this module. Cross-domain composition is
   allowed only in `infra/terraform/environments/reference-landing-zone/`.
5. Document purpose, inputs, outputs, security considerations, and safe usage.
6. Run `terraform fmt` and the available validation and lint checks. Report
   commands that could not be run.
