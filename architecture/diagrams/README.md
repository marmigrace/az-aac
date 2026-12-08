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
  meaning is not obvious. Use sufficient contrast and do not rely on colour
  alone to convey meaning.
- Use current official product names and appropriate official icons. Follow
  the [icon catalogue and terms](../../icons/README.md): do not crop, rotate,
  flip, distort or recolour Microsoft icons, or use them as logos for another
  product. Use generic shapes for conceptual or external systems.
- Distinguish recommended, optional, external and implemented components; a
  diagram is not evidence that a control, configuration or deployment exists.
  Do not include private addresses, identifiers, secrets or organisation-specific
  details.

## Source, review and publication

Keep editable source under `architecture/diagrams/`, named for its architecture
and view, and link it from the related document. Draw.io `.drawio` is the
preferred format for icon-based diagrams; embed the icons in the source so it
does not depend on local file paths. Keep a rendered SVG or PNG alongside the
source when the diagram is published, and provide a concise text description
for accessibility.

Check the source and rendered view against the architecture, its patterns and
controls. Review labels, boundaries, arrows, accessibility and icon terms.
Record unresolved questions and disclose when a render or visual inspection
was not possible. Update the diagram when the architecture changes.
