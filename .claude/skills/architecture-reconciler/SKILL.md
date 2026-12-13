---
name: architecture-reconciler
description: Use when checking consistency between architecture artefacts, Terraform, and policy controls.
---

# Architecture reconciler

Use this skill when checking that architecture decisions are reflected by
implementation and governance artefacts.

1. Establish the scope and identify linked ADRs, `architecture/resource-coverage.yaml`
   rows, resource standards (`architecture/standards/<slug>.yaml`), reference
   architectures, patterns, and guardrails before comparing implementation.
2. Trace stable identifiers and requirements into Terraform, Checkov, OPA and
   its unit tests, and Azure Policy definitions.
3. Report missing, conflicting, or untraceable requirements with file and line
   references. Separate verified gaps from uncertain claims.
4. For each guardrail, verify the intended 1:1 mapping without assuming that
   similarly named files implement equivalent behaviour.
5. Keep review read-only unless explicitly assigned an authoring role. Route
   changes to the responsible architecture or Terraform owner.
