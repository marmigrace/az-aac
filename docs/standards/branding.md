# Branding guide

How this repository looks. Use it for README images, generated charts and
diagrams so they match. It was taken from the README hero images in
`assets/readme/`, which are the only branded artwork so far. The repository
owner has not approved it as final. Change the hero images and this page
together.

## Palette

| Name | Hex | Use |
| --- | --- | --- |
| Ink | `#14202B` | Headings and body text on light backgrounds |
| Muted | `#5B6773` | Secondary text, captions, neutral arrows |
| Azure blue | `#2B6A8F` | Main accent, build and implementation, filled bars |
| Azure tint | `#E3EEF5` | Fill behind blue elements |
| Policy green | `#276E4F` | Enforcement, Azure Policy, a passed check |
| Green tint | `#E2F2EA` | Fill behind green elements |
| Signal orange | `#C4512F` | One highlight per image, and Azure proof |
| Orange tint | `#FBE3D3` | Fill behind orange elements |
| Canvas | `#F5F7F9` | Image background |
| Neutral fill | `#EEF2F5` | Empty bar tracks and neutral boxes |
| Neutral border | `#C9D1D9` | Borders on neutral boxes |
| Frame | `#D0D7DE` | One-pixel outline around an image |

White (`#FFFFFF`) text is allowed on Azure blue, Policy green and Signal
orange. Each pairing has a contrast ratio above 4.5.

## Type

- Text: the system sans-serif stack,
  `-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif`.
- Labels and numbers: the system monospace stack,
  `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`.
- Titles are weight 800. Body text is weight 400 to 600.
- Small caps labels are monospace, upper case, with wide letter spacing.

## Shape

- A rounded frame with a 20 pixel radius, a one pixel Frame outline and a six
  pixel bar along the top. The bar is Azure blue with a short Signal orange end.
- Boxes have a 12 pixel radius and a two pixel border.
- Arrows are round-capped lines two pixels wide.

## Rules

- Never rely on colour alone. Print the number or the word as well. Use a
  symbol or a label for each state.
- Give every image a title and a description, and alt text where it is
  embedded.
- Do not recolour, crop or distort Microsoft icons. Follow the
  [icon catalogue](../../icons/README.md).
- Generated images come from data by script, so they never claim more than the
  register says. Do not draw a number by hand.
- Keep one accent per image. Orange marks the thing a reader should notice,
  such as a gap in Azure proof.

## Where it is used

| Image | Made by |
| --- | --- |
| `assets/readme/hero-light.svg`, `hero-dark.svg` | By hand |
| `assets/coverage/summary.svg`, `assets/coverage/by-domain.svg` | `python scripts/check_resource_coverage.py --write` |
