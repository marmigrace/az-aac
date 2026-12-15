---
name: technology-selection-guide
description: Use when creating or updating a guide that helps choose between Azure services, under architecture/tech-select-guide/.
---

# Technology selection guide

1. Start from `architecture/tech-select-guide/technology-selection-guide-template.md`.
2. State the decision, who makes it, what is in and out of scope, and the
   options, including non-Microsoft or "do not build" options where real.
3. Give ordered questions with observable answers that lead to one candidate or
   to an explicit exception. Keep the guide's text decision tree in step with
   its criteria (and update
   `docs/diagrams/technology-selection-guide-workflow.drawio.svg` only if the
   overall selection workflow changes).
4. Compare only criteria that change the choice. Cite Microsoft Learn for each
   product claim, and mark the rest unverified.
5. Follow the Azure Architecture Center decision guidance where it exists.
   Record any deviation and its trade-off.
6. Link each outcome to its reference architecture, or say none exists. Update
   the coverage table in the folder's `README.md`.
7. Keep it usable by any organisation: preferences and approvals are inputs the
   reader supplies, not facts in the guide.
8. Set front matter (`type: selection-guide`) and run
   `python scripts/validate_docs.py` and `python scripts/check_links.py`.
9. Follow the plain-writing skill. Have `design-reviewer` check
   that a new reader can follow it and `evidence-verifier` check the product
   claims. Fix or record each finding.
