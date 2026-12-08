---
name: golden-pattern-delivery
description: Deliver a reusable Azure golden pattern linked to Terraform, Terragrunt and guardrail evidence.
---

# Golden pattern delivery

Use this skill when delivering a selectable, buildable Azure service pattern.
It coordinates existing design and implementation practices; it does not
replace the service guide, reference architecture or guardrail skills.

1. Identify the problem, intended consumers, applicability, exclusions and
   requirements. Link the reference architecture, selection guide, ADRs and
   applicable guardrails. Resolve material unknowns before implementation.
2. Use `template/pattern-template.md`. Specify the golden defaults, supported
   parameters, externally supplied dependencies, trade-offs and operational
   responsibilities. Separate service behaviour from workload composition.
3. Route architecture and register changes to the solution architect, and
   Terraform, Terragrunt and policy-as-code implementation to the Terraform
   engineer. Preserve flat modules and the reference landing zone as the only
   cross-domain composition location.
4. Identify a runnable deployment entrypoint, backend and versioned inputs.
   A module alone is not a deployment root. Do not assume a working Azure
   environment, valid credentials or authorisation to deploy.
5. Map each applicable guardrail's stable ID and intent to Checkov, OPA with
   unit tests, and Azure Policy. Describe exactly what each control covers and
   any unsupported, unassigned, manual or unverified requirement; a
   partial control is not complete guardrail coverage.
6. Validate compliant and non-compliant cases, parameter boundaries and the
   documented entrypoint with available tools. Report actual results,
   independent review, unresolved gaps and ownership. Keep the pattern
   planned until its readiness criteria are met; do not equate local tests
   with an Azure deployment or production readiness.
