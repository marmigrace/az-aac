# Architecture diagram standard

Use diagrams to answer a specific question for a named audience. This
repository's standard adapts Microsoft's public
[architecture design diagram guidance](https://learn.microsoft.com/azure/well-architected/architect-role/design-diagrams);
the repository-specific rules below are recommendations for consistent,
reviewable artefacts.

## Choose the view

Start with a context view when the system boundary or external interactions
are unclear. Add only the focused views needed, such as a logical component,
deployment, network, data-flow or sequence view. Avoid combining every concern
in a single diagram.

## Draw consistently

- Show a clear title, purpose, scope, maturity, author or owner, version, last
  updated date and links to the related architecture and decisions. Identify
  assumptions and external dependencies alongside the diagram.
- Label systems, services, boundaries and meaningful relationships. Use
  single-ended arrows in the direction of initiation or flow; label the
  protocol or interaction when necessary. Use two labelled arrows for
  request and response where the distinction matters.
- Show workload, trust, network and responsibility boundaries where relevant.
  Do not place an Azure PaaS service inside a subnet merely because its
  private endpoint is there.
- Use consistent shape, line and border meanings. Include a legend when their
  meaning is not obvious. Use sufficient contrast, pair colour with labels or
  patterns and follow
  [Microsoft Colors and patterns](https://learn.microsoft.com/style-guide/color-patterns-text-graphics)
  and the [Fluent 2 Design System](https://fluent2.microsoft.design).
- Use current official product names and appropriate official icons. Follow
  the [icon catalogue and terms](../../icons/README.md) across
  [Azure](https://learn.microsoft.com/azure/architecture/icons),
  [Microsoft Entra](https://learn.microsoft.com/entra/architecture/architecture-icons),
  [Microsoft 365](https://learn.microsoft.com/microsoft-365/solutions/architecture-icons-templates),
  [Microsoft Fabric](https://learn.microsoft.com/fabric/fundamentals/icons),
  [Power Platform](https://learn.microsoft.com/power-platform/guidance/icons)
  and [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons):
  do not crop, rotate, flip, distort or recolour Microsoft icons, or use them
  as logos for another product. Use generic shapes for conceptual or external
  systems.
- Distinguish recommended, optional, external and implemented components; a
  diagram is not evidence that a control, configuration or deployment exists.
  Do not include private addresses, identifiers, secrets or organisation-specific
  details.

## Source, review and publication

Keep editable source under `architecture/diagrams/`, named for its architecture
and view, and link it from the related document. Draw.io `.drawio` is the
preferred format for icon-based diagrams; embed the icons in the source so it
does not depend on local file paths. Keep a rendered SVG or PNG alongside the
source when the diagram is published, pair each architecture diagram with
numbered workflow steps per
[Azure Architecture Center](https://github.com/MicrosoftDocs/architecture-center)
and provide concise alt text (150 characters or fewer, without "Image of" or
"Diagram of" prefixes) per
[Microsoft Writing Style Guide: Art](https://learn.microsoft.com/style-guide/art).

Check the source and rendered view against the architecture, its patterns and
controls. Review labels, boundaries, arrows, accessibility and icon terms.
Record unresolved questions and disclose when a render or visual inspection
was not possible. Update the diagram when the architecture changes.
