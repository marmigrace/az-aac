---
name: requirements-register
description: Use when adding, changing, splitting or reviewing requirements in architecture/requirements/, or tracing a requirement to design, Terraform, guardrails and runbooks.
---

# Requirements register

1. One register per slice: `architecture/requirements/<slice>.yaml`, schema
   `schemas/requirements.schema.json`.
2. One testable outcome per requirement, written with "shall". Split a statement
   that joins two outcomes.
3. IDs are stable and never reused. Status is `recommended`; acceptance belongs
   to the adopting organisation, kept outside this repository.
4. `source` names the file and section the requirement comes from. Do not invent
   targets, regulations or thresholds. Values an organisation must choose (RTO,
   tag catalogue, address plan, region) are open items it supplies.
5. Each stage is a list of existing files that address the requirement, or
   `{gap: reason}`. Link a test or policy only if it would fail when the
   requirement is broken.
6. Update each pattern's `<pattern>.requirements.yaml` in the same change.
7. Run `python scripts/validate_requirements.py`.
