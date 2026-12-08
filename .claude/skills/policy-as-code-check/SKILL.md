---
name: policy-as-code-check
description: Use when adding or changing a Checkov check, OPA policy or Azure Policy definition for a guardrail.
---

# Policy-as-code check

Use this skill when implementing or changing a guardrail's machine-enforced
controls.

1. Read the corresponding `architecture/standards/all-resources/GR-xxx.md` and existing
   policy conventions first.
2. Preserve the guardrail identifier and intent across the Checkov check, OPA
   policy, OPA `*_test.rego` unit tests, and Azure Policy definition.
3. Test both compliant and non-compliant cases, including relevant boundary
   conditions. Avoid tests that only repeat a constant or implementation detail.
4. Keep policy scope and exceptions explicit. Do not broaden an exception or
   weaken a control without recording the decision in the human-readable
   guardrail.
5. Record what each control checks and misses in
   `architecture/standards/all-resources/coverage.yaml`, and update `proven_by` links in the
   resource standards. A control that does not test the guardrail's intent
   is recorded as a gap, not as coverage.
6. Run `opa test infra/policy-as-code/opa`,
   `python -m pytest -q infra/policy-as-code` and
   `python scripts/check_guardrail_coverage.py`. Report unavailable tools and
   failures plainly.
