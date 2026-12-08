---
name: authoring-adr
description: Use when recording, changing or superseding an architecture decision under architecture/adrs/.
---

# Authoring an ADR

Use this skill when creating or updating a decision under `architecture/adrs/`.

1. Read `AGENTS.md`, the ADR frontmatter schema when present, and related
   architecture artefacts before drafting.
2. Use the repository's numbered ADR filename convention. Include valid
   frontmatter, a descriptive title, status, and date as required by the schema.
3. Explain context, decision drivers, the chosen option, alternatives considered,
   consequences, and follow-up work. Separate facts from assumptions and
   Microsoft guidance from this repository's recommended default.
4. Link related guardrails, patterns, and capability register entries using
   their stable identifiers. Record how consumers can assess alternatives or
   exceptions and what implementation, validation and operations remain.
5. Write in plain Australian English and keep Azure examples public-safe.
   Verify product-specific claims against primary Microsoft Learn sources.
   Do not describe a recommended configuration as an Azure service default
   unless that actual default is verified.
6. A repository recommendation is not a consumer's approval or evidence
   of enforcement. New decisions are Recommended; adopting organisations
   accept them on their side. Record decision history and supersession when they change.
7. Update the `adr` links in `architecture/requirements/*.yaml` and the domain
   register. An organisation's own choice stays a parameter or open item, not a
   decision made on its behalf.
8. Run `python scripts/validate_adrs.py`,
   `python scripts/validate_requirements.py` and
   `python scripts/check_domain_coverage.py`; report results accurately.
