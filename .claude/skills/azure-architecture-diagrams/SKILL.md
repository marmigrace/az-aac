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
2. Follow `architecture/diagrams/README.md` and
   [Azure Well-Architected design diagrams](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams)
   ([MicrosoftDocs/well-architected](https://github.com/MicrosoftDocs/well-architected)).
   Select the smallest useful set of views using progressive disclosure. Show
   accurate boundaries, single-headed directional flows from initiator to
   dependency, labels, assumptions, external responsibilities and proposed
   versus implemented status. Keep PaaS services outside a subnet when reached
   via a private endpoint.
3. Use official icons from `icons/catalogue.csv` and follow `icons/README.md`
   and the linked publisher terms (including
   [Azure](https://learn.microsoft.com/azure/architecture/icons),
   [Microsoft Entra](https://learn.microsoft.com/entra/architecture/architecture-icons),
   [Microsoft 365](https://learn.microsoft.com/microsoft-365/solutions/architecture-icons-templates),
   [Microsoft Fabric](https://learn.microsoft.com/fabric/fundamentals/icons),
   [Power Platform](https://learn.microsoft.com/power-platform/guidance/icons)
   and
   [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons)).
   Check for current product names and icons. Do not copy internal standards,
   unverified vendor assets, secrets, private addresses or
   organisation-specific details into public artefacts.
4. Preserve editable source in `architecture/diagrams/`. Prefer Draw.io for
   icon-based diagrams and embed icon data rather than relying on machine-local
   file paths. Pair each architecture diagram with numbered workflow or dataflow
   steps per
   [Azure Architecture Center](https://github.com/MicrosoftDocs/architecture-center)
   and concise alt text (150 characters or fewer, without "Image of" or
   "Diagram of" prefixes) per
   [Microsoft Writing Style Guide art rules](https://learn.microsoft.com/style-guide/art).
   Link the diagram to the related architecture, pattern and controls.
5. Render and visually inspect the result where tools are available. Review
   accessibility, contrast and non-colour cues
   ([Colors and patterns](https://learn.microsoft.com/style-guide/color-patterns-text-graphics)),
   legend, flow direction, service boundaries, source traceability and icon
   use. Report the actual checks, assumptions, gaps and any unavailable render
   or inspection. Never imply that the diagram proves implementation or
   deployment.
