"""Draw the coverage charts as SVG from the register, in the Ink & Signal brand.

Colours come from docs/brand/tokens.json. Every number comes from the cells that
COVERAGE.md is built from, so a chart never says more than the register does.
check_resource_coverage.py writes the files and fails when they are out of date.
Each chart has a light and a dark version, chosen with a picture element.

Colour rules from the brand guide: accent blue is the work, green (ok) is proof
only, and warm is the human. Here warm appears only in the stripe end.
"""

import json
from pathlib import Path
from xml.sax.saxutils import escape

TOKENS = json.loads((Path(__file__).resolve().parents[1] / "docs/brand/tokens.json").read_text(encoding="utf-8"))
SANS = TOKENS["typography"]["sans"]
MONO = TOKENS["typography"]["mono"]
WIDTH = 1200
MODES = ("light", "dark")

# Cell positions are those of row_cells() in check_resource_coverage.py.
# The last item says whether the layer is proof, which is the only use of green.
LAYERS = (
    ("Reference architecture", "Reference", "architecture", lambda c: c[1] == "✓", False),
    ("Pattern", "Pattern", "", lambda c: c[2] != "–", False),
    ("Resource standard", "Resource", "standard", lambda c: c[6] != "–", False),
    ("Terraform implementation", "Terraform", "code", lambda c: c[3] != "–", False),
    ("Policy checks", "Policy", "checks", lambda c: c[5] != "–", False),
    ("Runbook", "Runbook", "", lambda c: c[8] != "–", False),
    ("Tested in Azure", "Tested", "in Azure", lambda c: c[10] != "–", True),
)
# key, label, fill token, edge token
STATUSES = (
    ("no reference architecture", "No reference architecture", "panel", "stroke"),
    ("reference architecture only", "Reference architecture only", "step", "stroke"),
    ("pattern guidance, no dedicated module", "Guidance only", "step", "muted"),
    ("supporting component only, no service proof", "Component only", "panel", "accent"),
    ("built, not tested in Azure", "Built, not tested in Azure", "accent_fill", "accent"),
    ("tested in Azure", "Tested in Azure", "ok_fill", "ok"),
)


class Palette:
    """The tokens for one mode, read as attributes: Palette("dark").accent."""

    def __init__(self, mode):
        self.c = TOKENS[mode]

    def __getattr__(self, name):
        try:
            return self.c[name]
        except KeyError:
            raise AttributeError(name) from None


def t(x, y, text, size, fill, weight=400, anchor="start", mono=False, spacing=None):
    extra = f' letter-spacing="{spacing}"' if spacing is not None else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(text)}</text>'
    )


def frame(pal, height, title, description, body):
    """The card: stripe (rule colour, warm for the last 96 pixels), body and 1 pixel frame."""
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            f'<rect width="{WIDTH}" height="{height}" rx="20" fill="{pal.bg}"/>',
            f'<clipPath id="frame"><rect width="{WIDTH}" height="{height}" rx="20"/></clipPath>',
            f'<g clip-path="url(#frame)"><rect width="{WIDTH - 96}" height="6" fill="{pal.rule}"/>'
            f'<rect x="{WIDTH - 96}" width="96" height="6" fill="{pal.warm}"/></g>',
            *body,
            f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="19.5" '
            f'fill="none" stroke="{pal.frame}"/>',
            "</svg>",
            "",
        ]
    )


def heading(pal, label, title):
    return [
        t(48, 52, label, 15, pal.accent, 600, mono=True, spacing=2.4),
        t(48, 94, title, 32, pal.ink, 800, spacing=-1),
    ]


def percent(n, total):
    return f"{round(100 * n / total)}%" if total else "0%"


def status_counts(statuses):
    """(label, fill token, edge token, count) for each status, in STATUSES order."""
    return [
        (label, fill, edge, sum(s == key or (key == "tested in Azure" and s.startswith(key)) for s in statuses))
        for key, label, fill, edge in STATUSES
    ]


def summary_description(cells, statuses):
    layers = "; ".join(
        f"{sum(has(c) for c in cells)} of {len(cells)} resources have {name.lower()}"
        for name, _, _, has, _ in LAYERS
    )
    programme = ", ".join(f"{n} {label.lower()}" for label, _, _, n in status_counts(statuses) if n)
    return f"{layers}. Programme of {len(statuses)} topics: {programme}."


def summary_svg(cells, statuses, mode="light"):
    """Bars: resources with each layer. Strip: where the programme topics stand."""
    pal = Palette(mode)
    total = len(cells)
    body = heading(pal, "COVERAGE", "What exists for each Azure resource")
    body.append(t(48, 136, f"Resources with each layer, out of {total}", 18, pal.muted))
    y = 160
    for name, _, _, has, is_proof in LAYERS:
        n = sum(has(c) for c in cells)
        fill_w = round(700 * n / total) if total else 0
        colour = pal.ok if is_proof else pal.accent
        body += [
            t(48, y + 19, name, 17, pal.ink, 600),
            f'<rect x="300" y="{y}" width="700" height="26" rx="13" fill="{pal.step}" stroke="{pal.stroke}" stroke-width="1.5"/>',
        ]
        if fill_w:
            body.append(f'<rect x="300" y="{y}" width="{max(fill_w, 26)}" height="26" rx="13" fill="{colour}"/>')
        body.append(t(1020, y + 19, f"{n} of {total}  ({percent(n, total)})", 16, pal.ink, 600, mono=True))
        y += 46
    counted = status_counts(statuses)
    topics = len(statuses)
    y += 14
    body.append(t(48, y, f"Programme: {topics} topics by status", 18, pal.muted))
    y += 22
    x = 48.0
    for _, fill, edge, n in counted:
        if not n:
            continue
        w = 1104 * n / topics
        body.append(
            f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="38" fill="{getattr(pal, fill)}" '
            f'stroke="{getattr(pal, edge)}" stroke-width="1.5"/>'
        )
        body.append(t(round(x + w / 2, 1), y + 25, str(n), 17, pal.ink, 700, "middle", mono=True))
        x += w
    y += 70
    lx = 48
    for label, fill, edge, n in counted:
        text = f"{label}: {n}"
        if lx + 28 + 9 * len(text) > WIDTH - 48:
            y += 32
            lx = 48
        body.append(
            f'<rect x="{lx}" y="{y - 14}" width="18" height="18" rx="4" fill="{getattr(pal, fill)}" '
            f'stroke="{getattr(pal, edge)}" stroke-width="1.5"/>'
        )
        body.append(t(lx + 28, y, text, 15, pal.ink))
        lx += 28 + 9 * len(text) + 28
    return frame(pal, y + 40, "Coverage by layer", summary_description(cells, statuses), body)


def domain_description(rows, domains):
    return (
        "; ".join(
            f"{d}: "
            + ", ".join(
                f"{sum(has(c) for x, c in rows if x == d)} of {sum(1 for x, _ in rows if x == d)} {name.lower()}"
                for name, _, _, has, _ in LAYERS
            )
            for d in domains
        )
        + "."
    )


def domain_svg(rows, mode="light"):
    """A grid of domains against layers. Each cell says how many resources have the layer."""
    pal = Palette(mode)
    domains = list(dict.fromkeys(d for d, _ in rows))
    body = heading(pal, "COVERAGE BY DOMAIN", "Where each domain stands")
    x0, col_w, top = 300, 120, 150
    body.append(t(250, top + 18, "Resources", 15, pal.muted, 400, "end"))
    for i, (_, line1, line2, _, _) in enumerate(LAYERS):
        cx = x0 + i * col_w + 56
        body.append(t(cx, top, line1, 15, pal.ink, 600, "middle"))
        if line2:
            body.append(t(cx, top + 18, line2, 15, pal.muted, 400, "middle"))
    y = top + 34
    for domain in domains:
        cells = [c for d, c in rows if d == domain]
        n = len(cells)
        body.append(t(48, y + 22, domain, 17, pal.ink, 600))
        body.append(t(250, y + 22, str(n), 15, pal.muted, 400, "end", mono=True))
        for i, (_, _, _, has, is_proof) in enumerate(LAYERS):
            k = sum(has(c) for c in cells)
            strong, tint = (pal.ok, pal.ok_fill) if is_proof else (pal.accent, pal.accent_fill)
            if k == 0:
                fill, edge, ink = pal.step, pal.stroke, pal.muted
            elif k * 2 < n:
                fill, edge, ink = tint, strong, pal.ink
            else:
                fill, edge, ink = strong, strong, pal.check
            x = x0 + i * col_w
            body.append(f'<rect x="{x}" y="{y}" width="112" height="32" rx="8" fill="{fill}" stroke="{edge}" stroke-width="1.5"/>')
            body.append(t(x + 56, y + 22, f"{k} of {n}", 15, ink, 600, "middle", mono=True))
        y += 42
    y += 14
    legend = (
        (pal.step, pal.stroke, "None"),
        (pal.accent_fill, pal.accent, "Fewer than half"),
        (pal.accent, pal.accent, "Half or more"),
    )
    lx = 48
    body.append(t(lx, y + 5, "Cell shading:", 15, pal.muted))
    lx += 130
    for fill, edge, label in legend:
        body.append(f'<rect x="{lx}" y="{y - 10}" width="18" height="18" rx="4" fill="{fill}" stroke="{edge}" stroke-width="1.5"/>')
        body.append(t(lx + 28, y + 5, label, 15, pal.ink))
        lx += 28 + 9 * len(label) + 28
    body.append(t(lx, y + 5, "Tested in Azure is green because it is proof.", 15, pal.muted))
    return frame(pal, y + 40, "Coverage by domain", domain_description(rows, domains), body)
