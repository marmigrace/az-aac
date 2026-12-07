# Project-wide guidance

## Purpose and boundaries

This repository provides public-safe Azure architecture guidance and Terraform
examples. Keep all examples generic: never add credentials, subscription or
tenant identifiers, private endpoints or addresses, employer-specific names, or
internal project codes.

Use Terraform with the `azurerm` provider for infrastructure. Keep Terraform
modules flat beneath `infra/terraform/modules/<domain>/<service>/`. Modules
must not call sibling modules. Compose across domains only in
`infra/terraform/environments/reference-landing-zone/`.

Treat architecture guardrails as a complete lifecycle: each
`architecture/guardrails/GR-xxx.md` must have a matching Checkov check, OPA
policy and `*_test.rego` unit tests, and Azure Policy definition. Keep their
identifiers and intent aligned.

## Language and documentation

- Write in plain Australian English. Use Australian spelling, clear headings,
  and direct language.
- Prefer primary Microsoft Learn documentation for Azure product claims. Link
  to the relevant source and distinguish verified behaviour from design
  recommendations.
- State assumptions, limitations, and operational responsibilities. Do not
  imply an example is production-ready without documenting what operators must
  configure and verify.
- Use Markdown for human guidance, YAML for registers, JSON Schema for
  validation contracts, and Terraform for infrastructure definitions.

## Engineering practices

- Make small, reviewable changes and follow existing repository conventions.
- Validate changes with the narrowest relevant repository check. Do not claim a
  check passed unless it was run successfully.
- Keep secrets, state files, local settings, generated output, and environment-
  specific values out of version control.
- Do not silently weaken a guardrail or convert a validation failure into a
  success-shaped result. Explain any unavoidable gap.

## Role boundaries

- The solution architect owns architecture documents, ADRs, and YAML registers.
- The Terraform engineer owns Terraform and policy-as-code implementation.
- The security policy reviewer is read-only and reports findings; it does not
  modify files.
- The evidence verifier checks Azure product claims against primary Microsoft
  Learn sources and reports citations and uncertainty.
- Keep each task within its assigned area. Coordinate cross-area changes through
  the repository owner rather than editing another role's artefacts.
