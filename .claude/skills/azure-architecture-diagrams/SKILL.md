---
name: azure-architecture-diagrams
description: Use when creating or reviewing public-safe Azure architecture diagrams using the repository diagram standard and verified icon catalogue.
---

# Azure architecture diagrams

Use this skill for a diagram that explains or reviews an Azure reference
architecture, golden pattern or deployment. It does not author or approve
Terraform, policy or architecture decisions.

1. Establish the audience, question, view, scope and authoritative architecture
   inputs. If a material boundary or relationship is unknown, identify it
   rather than inventing it. Request clarification if the diagram cannot
   answer its purpose without it.
2. Follow `architecture/diagrams/README.md`. Select the smallest useful set of
   views. Show accurate boundaries, directional flows, labels, assumptions,
   external responsibilities and proposed versus implemented status.
3. Use official icons from `icons/catalogue.csv` and follow `icons/README.md`
   and the linked publisher terms. Check for current product names and icons.
   Do not copy internal standards, unverified vendor assets, secrets, private
   addresses or organisation-specific details into public artefacts.
4. Preserve editable source in `architecture/diagrams/`. Prefer Draw.io for
   icon-based diagrams and embed icon data rather than relying on machine-local
   file paths. Link the diagram to the related architecture, pattern and
   controls, and include a text description and relevant metadata.
5. Render and visually inspect the result where tools are available. Review
   accessibility, legend, flow direction, service boundaries, source
   traceability and icon use. Report the actual checks, assumptions, gaps and
   any unavailable render or inspection. Never imply that the diagram proves
   implementation or deployment.
