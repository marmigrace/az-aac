# Branding

This repository uses the **Ink & Signal** brand. The guide and its tokens live
in the engineering-guide repository under `docs/brand/`:
`brand-guide.md` is the rules and `tokens.json` is the source of truth for
colour and type.

The guide stays there. This repository fetches the tokens and does not edit
them. `python scripts/fetch_brand.py` reads `tokens.json` from engineering-guide
with your GitHub sign-in and writes
[`docs/brand/tokens.json`](../brand/tokens.json), so the chart generator can
work offline. It also writes [`docs/brand/source.json`](../brand/source.json)
with the source commit.

When the guide changes, run `python scripts/fetch_brand.py`, then
`python scripts/check_resource_coverage.py --write`, and commit both.
`python scripts/fetch_brand.py --check` compares the local copy with the source.
Engineering-guide is private, so CI cannot run `--check`. A person runs it.

## What this repository adds

The guide is written for README banners. These rules cover the charts that
`scripts/coverage_charts.py` draws for [Coverage](../../COVERAGE.md) and the
README.

- Use only the tokens. The charts read them, so no colour is typed by hand.
- Accent blue is the work. Green (`ok`) is proof only, so only Tested in Azure
  is green. Warm is the human, so it appears only in the end of the top stripe.
- Every chart has a light and a dark version and is embedded with a `picture`
  element.
- Text in a chart is at least 15 pixels in the 1,200 pixel chart.
- Never rely on colour alone. Print the number or the word as well.
- A chart is drawn from the register by script. Do not draw a number by hand.
  The banner rule "no counts" does not apply to charts, which exist to show
  counts.
- Give each chart a title, a description and alt text.

## Where it is used

| Image | Made by |
| --- | --- |
| `assets/readme/hero-light.svg`, `hero-dark.svg` | By hand, from the guide |
| `assets/coverage/summary-*.svg`, `assets/coverage/by-domain-*.svg` | `python scripts/check_resource_coverage.py --write` |
