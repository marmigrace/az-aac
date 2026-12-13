---
name: authoring-adr
description: Use when recording, changing or superseding an architecture decision under architecture/standards/decisions/.
---

# Authoring an ADR

Use this skill when creating or updating a decision under `architecture/standards/decisions/`.

1. Read `AGENTS.md`, `schemas/adr-frontmatter.schema.json`,
   `architecture/standards/decisions/0000-adr-template.md`, and related
   architecture artefacts before drafting.
2. Use the repository's numbered ADR filename convention. Include valid
   frontmatter, a descriptive title, status, and date as required by the schema.
3. Explain context, decision drivers, the chosen option, alternatives considered,
   consequences, and follow-up work. Separate facts from assumptions and
   Microsoft guidance from this repository's recommended default.
4. Link related guardrails and patterns using
   their stable identifiers. Record how consumers can assess alternatives or
   exceptions and what implementation, validation and operations remain.
5. Write in plain Australian English and keep Azure examples public-safe.
   Verify product-specific claims against primary Microsoft Learn sources.
   Do not describe a recommended configuration as an Azure service default
   unless that actual default is verified.
6. A repository recommendation is not a consumer's approval or evidence
   of enforcement. New decisions are Recommended. Adopting organisations
   accept them on their side. Record decision history and supersession when they change.
7. Update `architecture/standards/decisions/README.md` and the `adrs` links in
   `architecture/resource-coverage.yaml`. An organisation's own choice stays a
   parameter or open item, not a decision made on its behalf.
8. Run `python scripts/validate_adrs.py`,
   `python scripts/check_resource_standards.py` and
   `python scripts/check_resource_coverage.py`. Report results accurately.
9. Follow the plain-writing skill. Have `design-reviewer` check
   that a new reader can follow it and `evidence-verifier` check the product
   claims. Fix or record each finding.
