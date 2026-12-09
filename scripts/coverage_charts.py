"""Draw the coverage charts as SVG from the register, in the colours of docs/standards/branding.md.

Every number comes from the cells that COVERAGE.md is built from, so a chart
never says more than the register does. check_resource_coverage.py writes the
files and fails when they are out of date.
"""

from xml.sax.saxutils import escape

INK, MUTED = "#14202B", "#5B6773"
BLUE, BLUE_TINT = "#2B6A8F", "#E3EEF5"
GREEN, GREEN_TINT = "#276E4F", "#E2F2EA"
ORANGE, ORANGE_TINT = "#C4512F", "#FBE3D3"
CANVAS, NEUTRAL, BORDER, FRAME = "#F5F7F9", "#EEF2F5", "#C9D1D9", "#D0D7DE"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
WIDTH = 1200

# Cell positions are those of row_cells() in check_resource_coverage.py.
LAYERS = (
    ("Reference architecture", "Reference", "architecture", lambda c: c[1] == "✓", BLUE),
    ("Pattern", "Pattern", "", lambda c: c[2] != "–", BLUE),
    ("Resource standard", "Resource", "standard", lambda c: c[6] != "–", BLUE),
    ("Terraform module", "Terraform", "module", lambda c: c[3] != "–", BLUE),
    ("Policy checks", "Policy", "checks", lambda c: c[5] != "–", GREEN),
    ("Runbook", "Runbook", "", lambda c: c[8] != "–", BLUE),
    ("Tested in Azure", "Tested", "in Azure", lambda c: c[10] != "–", ORANGE),
)
STATUSES = (
    ("no reference architecture", "No reference architecture", ORANGE_TINT, ORANGE),
    ("reference architecture only", "Reference architecture only", NEUTRAL, BORDER),
    ("built, not tested in Azure", "Built, not tested in Azure", BLUE_TINT, BLUE),
    ("tested in Azure", "Tested in Azure", GREEN_TINT, GREEN),
)


def t(x, y, text, size, fill, weight=400, anchor="start", mono=False, spacing=None):
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(text)}</text>'
    )


def frame(height, title, description, body):
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            f'<rect width="{WIDTH}" height="{height}" rx="20" fill="{CANVAS}"/>',
            f'<clipPath id="frame"><rect width="{WIDTH}" height="{height}" rx="20"/></clipPath>',
            f'<g clip-path="url(#frame)"><rect width="1104" height="6" fill="{BLUE}"/>'
            f'<rect x="1104" width="96" height="6" fill="{ORANGE}"/></g>',
            *body,
            f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="19.5" '
            f'fill="none" stroke="{FRAME}"/>',
            "</svg>",
            "",
        ]
    )


def percent(n, total):
    return f"{round(100 * n / total)}%" if total else "0%"


def summary_description(cells, statuses):
    parts = [f"{sum(layer[3](c) for c in cells)} of {len(cells)} resources have {layer[0].lower()}"
             for layer in LAYERS]
    programme = ", ".join(f"{n} {label.lower()}" for _, label, n in statuses_with_counts(statuses) if n)
    return "; ".join(parts) + f". Programme of {len(statuses)} topics: {programme}."


def statuses_with_counts(statuses):
    return [(key, label, sum(s == key or (key == "tested in Azure" and s.startswith(key)) for s in statuses))
            for key, label, _, _ in STATUSES]


def summary_svg(cells, statuses):
    """Bars: resources with each layer. Strip: where the programme topics stand."""
    total = len(cells)
    body = [
        t(48, 52, "COVERAGE", 15, BLUE, 600, mono=True, spacing=2.4),
        t(48, 94, "What exists for each Azure resource", 32, INK, 800),
        t(48, 136, f"Resources with each layer, out of {total}", 18, MUTED),
    ]
    y = 160
    for name, _, _, has, colour in LAYERS:
        n = sum(has(c) for c in cells)
        fill_w = round(700 * n / total) if total else 0
        body += [
            t(48, y + 19, name, 17, INK, 600),
            f'<rect x="300" y="{y}" width="700" height="26" rx="13" fill="{NEUTRAL}" stroke="{BORDER}" stroke-width="1.5"/>',
        ]
        if fill_w:
            body.append(f'<rect x="300" y="{y}" width="{max(fill_w, 26)}" height="26" rx="13" fill="{colour}"/>')
        body.append(t(1020, y + 19, f"{n} of {total}  ({percent(n, total)})", 16, INK, 600, mono=True))
        y += 46
    counted = statuses_with_counts(statuses)
    topics = len(statuses)
    y += 14
    body += [
        t(48, y, f"Programme: {topics} topics by status", 18, MUTED),
    ]
    y += 22
    x = 48.0
    for _, label, tint, edge in STATUSES:
        n = next(c for k2, l2, c in counted if l2 == label)
        if not n:
            continue
        w = 1104 * n / topics
        body.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="38" fill="{tint}" stroke="{edge}" stroke-width="1.5"/>')
        body.append(t(round(x + w / 2, 1), y + 25, str(n), 17, INK, 700, "middle", mono=True))
        x += w
    y += 70
    lx = 48
    for _, label, tint, edge in STATUSES:
        n = next(c for k2, l2, c in counted if l2 == label)
        body.append(f'<rect x="{lx}" y="{y - 14}" width="18" height="18" rx="4" fill="{tint}" stroke="{edge}" stroke-width="1.5"/>')
        text = f"{label}: {n}"
        body.append(t(lx + 28, y, text, 15, INK))
        lx += 28 + 9 * len(text) + 28
    height = y + 40
    return frame(
        height,
        "Coverage by layer",
        summary_description(cells, statuses),
        body,
    )


def domain_svg(rows):
    """A grid of domains against layers. Each cell says how many resources have the layer."""
    domains = list(dict.fromkeys(d for d, _ in rows))
    body = [
        t(48, 52, "COVERAGE BY DOMAIN", 15, BLUE, 600, mono=True, spacing=2.4),
        t(48, 94, "Where each domain stands", 32, INK, 800),
    ]
    x0, col_w, top = 300, 120, 150
    body.append(t(250, top + 18, "Resources", 14, MUTED, 400, "end"))
    for i, (_, line1, line2, _, _) in enumerate(LAYERS):
        cx = x0 + i * col_w + 56
        body.append(t(cx, top, line1, 14, INK, 600, "middle"))
        if line2:
            body.append(t(cx, top + 18, line2, 14, MUTED, 400, "middle"))
    y = top + 34
    for domain in domains:
        cells = [c for d, c in rows if d == domain]
        n = len(cells)
        body.append(t(48, y + 22, domain, 17, INK, 600))
        body.append(t(250, y + 22, str(n), 15, MUTED, 400, "end", mono=True))
        for i, (_, _, _, has, _) in enumerate(LAYERS):
            k = sum(has(c) for c in cells)
            if k == 0:
                fill, edge, ink = NEUTRAL, BORDER, MUTED
            elif k * 2 < n:
                fill, edge, ink = BLUE_TINT, BLUE, INK
            else:
                fill, edge, ink = BLUE, BLUE, "#FFFFFF"
            x = x0 + i * col_w
            body.append(f'<rect x="{x}" y="{y}" width="112" height="32" rx="8" fill="{fill}" stroke="{edge}" stroke-width="1.5"/>')
            body.append(t(x + 56, y + 22, f"{k} of {n}", 15, ink, 600, "middle", mono=True))
        y += 42
    y += 14
    legend = (
        (NEUTRAL, BORDER, "None"),
        (BLUE_TINT, BLUE, "Fewer than half"),
        (BLUE, BLUE, "Half or more"),
    )
    lx = 48
    body.append(t(lx, y + 5, "Cell shading:", 15, MUTED))
    lx += 130
    for fill, edge, label in legend:
        body.append(f'<rect x="{lx}" y="{y - 10}" width="18" height="18" rx="4" fill="{fill}" stroke="{edge}" stroke-width="1.5"/>')
        body.append(t(lx + 28, y + 5, label, 15, INK))
        lx += 28 + 9 * len(label) + 28
    description = "; ".join(
        f"{d}: " + ", ".join(
            f"{sum(has(c) for _, c in rows if _ == d)} of {sum(1 for x, _ in rows if x == d)} {name.lower()}"
            for name, _, _, has, _ in LAYERS
        )
        for d in domains
    )
    return frame(y + 40, "Coverage by domain", description + ".", body)
