---
name: golden-pattern-delivery
description: Use when creating or changing a reusable Azure golden pattern, its requirement inheritance, Terraform entrypoint or guardrail evidence.
---

# Golden pattern delivery

Use this skill when delivering a selectable, buildable Azure service pattern.
It coordinates existing design and implementation practices. It does not
replace the resource standard, reference architecture or guardrail skills.

1. Identify the problem, intended consumers, applicability, exclusions and
   requirements. Link the reference architecture, selection guide, ADRs and
   applicable guardrails. Resolve material unknowns before implementation.
2. Read the main resource's standard, then use `template/pattern-template.md`.
   Say what the reader gets, supplies and can lose, how to build and run it,
   and what is not covered. Separate service behaviour from workload composition.
3. Route architecture and register changes to the solution architect, and
   Terraform and policy-as-code implementation to the Terraform
   engineer. Preserve flat modules and the reference landing zone as the only
   cross-domain composition location.
4. Identify a runnable deployment entrypoint, backend and versioned inputs.
   A module alone is not a deployment root. Do not assume a working Azure
   environment, valid credentials or authorisation to deploy.
5. Map each applicable guardrail's stable ID and intent to Checkov, OPA with
   unit tests, and Azure Policy. Describe exactly what each control covers and
   any unsupported, unassigned, manual or unverified requirement. A
   partial control is not complete guardrail coverage. Record the mapping in
   `architecture/standards/all-resources/coverage.yaml` and link it from the
   pattern.
6. Validate compliant and non-compliant cases, parameter boundaries and the
   documented entrypoint with available tools. Report actual results,
   independent review, unresolved gaps and ownership. Keep `maturity: guidance`
   until code and controls exist (`buildable`) or Azure testing is recorded
   (`verified`). Do not equate local tests
   with an Azure deployment or production readiness.
7. Under `Requirement inheritance` in the pattern, account for every
   requirement ID in the main resource's standard exactly once: inherited, not
   applicable with a reason, excepted with the recorded exception, or, for a
   `should` only, not followed with why. A
   pattern may tighten a line, never loosen it. Link the standards of supporting
   resources without listing their lines. They still apply. Run
   `python scripts/check_pattern_standards.py`. It cannot tell that
   "Inherited" is true, so check that against the code. Once someone other than
   the writer has done so, run it with `--accept <pattern.md>`. It then fails
   when a requirement is added or reworded, until the pattern is read again.
8. Update `architecture/standards/all-resources/coverage.yaml`,
   `architecture/pattern-catalogue.yaml`, `architecture/resource-coverage.yaml`,
   the standard's `proven_by` links and the runbook in the same change.
   Regenerate derived pages with `python scripts/check_pattern_catalogue.py --write`
   and `python scripts/check_resource_coverage.py --write`. Set front matter
   (`type: pattern`).
9. Run `python scripts/validate_docs.py`,
   `python scripts/check_resource_standards.py`,
   `python scripts/check_resource_coverage.py`,
   `python scripts/check_pattern_catalogue.py`,
   `python scripts/check_guardrail_coverage.py` and
   `python scripts/check_links.py`.
