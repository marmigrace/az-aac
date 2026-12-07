---
name: authoring-adr
description: Create a concise, traceable architecture decision record for this repository.
---

# Authoring an ADR

Use this skill when creating or updating a decision under `architecture/adrs/`.

1. Read `AGENTS.md`, the ADR frontmatter schema when present, and related
   architecture artefacts before drafting.
2. Use the repository's numbered ADR filename convention. Include valid
   frontmatter, a descriptive title, status, and date as required by the schema.
3. Explain context, decision drivers, the chosen option, alternatives considered,
   consequences, and follow-up work. Separate facts from assumptions.
4. Link related guardrails, patterns, and capability register entries using
   their stable identifiers.
5. Write in plain Australian English and keep Azure examples public-safe.
   Verify product-specific claims against primary Microsoft Learn sources.
6. Run the ADR validator when it exists and report its result accurately.
