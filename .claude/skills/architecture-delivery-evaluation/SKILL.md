---
name: architecture-delivery-evaluation
description: Evaluate readiness and traceability of a reference architecture and its golden patterns.
---

# Architecture delivery evaluation

Use this skill for a read-only evaluation of a delivered or proposed reference
architecture. Reuse `architecture-reconciler` for detailed traceability; do not
replace an independent security or product-evidence review.

1. Establish the architecture's scope, requirements, assumptions, acceptance
   criteria and target environment. Mark missing criteria as gaps.
2. Trace the platform service contract, requirements and design to patterns,
   Terraform and Terragrunt entrypoints, enterprise integration dependencies,
   owners, operational guidance and the five Well-Architected Framework
   pillars. Check versions, provenance and whether implementation matches the
   stated scope; record missing machine-readable relationships as gaps.
3. For each applicable guardrail, assess actual Checkov, OPA and unit-test,
   and Azure Policy coverage, scope and assignment evidence. Distinguish
   manual controls, partial checks and unverified Azure behaviour.
4. Inspect test, threat-model and review evidence, including versions,
   commands, results and the revision tested. Check the agreed architecture,
   security, engineering and operational acceptance gates separately.
   Record missing, failed, stale or unrun checks; never infer a pass from
   file existence or a similarly named control.
5. Report a readiness conclusion, material risks and blockers, responsible
   owners and next actions. Separate local validation from live Azure
   verification and production approval. Route fixes to the owning role.
