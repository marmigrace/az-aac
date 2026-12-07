---
name: policy-as-code-check
description: Implement and reconcile shift-left and runtime Azure policy for a guardrail.
---

# Policy-as-code check

Use this skill when implementing or changing a guardrail's machine-enforced
controls.

1. Read the corresponding `architecture/guardrails/GR-xxx.md` and existing
   policy conventions first.
2. Preserve the guardrail identifier and intent across the Checkov check, OPA
   policy, OPA `*_test.rego` unit tests, and Azure Policy definition.
3. Test both compliant and non-compliant cases, including relevant boundary
   conditions. Avoid tests that only repeat a constant or implementation detail.
4. Keep policy scope and exceptions explicit. Do not broaden an exception or
   weaken a control without recording the decision in the human-readable
   guardrail.
5. Run available Checkov, Conftest/OPA, and schema or coverage validation.
   Report unavailable tools and failures plainly.
