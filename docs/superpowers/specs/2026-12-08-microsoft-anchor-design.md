# Design: Microsoft recommendations as the anchor

**Historical snapshot (8 December 2026, superseded):** Microsoft recommendations were instead integrated into `architecture/standards/<slug>.yaml` and validated by `scripts/check_resource_standards.py`. The `architecture/recommendations/<service>.yaml` layout below was not adopted.

## Intent

Show, for each Azure service, what Microsoft recommends and what this
repository does about it. Readers are people in the Azure community who want
designs and code aligned with the Well-Architected Framework (WAF).

## Goals and non-goals

- Goal: every recommendation in the service guide has one row, including those
  we do not cover.
- Goal: each row traces to code, a check, a runbook step or a stated gap.
- Non-goal: rewriting Microsoft pages. A row summarises in one line and links.
- Non-goal: any organisation's rules.
- Failure: a table that shows only what we already do.

## Approaches

| Approach | Trade-off |
| --- | --- |
| **Chosen:** a YAML register per service, a generated Markdown table and a validator | A small script to maintain; the table cannot drift from the data |
| Hand-written Markdown tables | No script; links and statuses drift unnoticed |
| Keep repository requirements and add WAF links | Least work; recommendations we missed stay invisible |

## Design

One file per service, `architecture/recommendations/<service>.yaml`:

| Field | Meaning |
| --- | --- |
| `id` | Stable, never reused, for example `VNET-MS-001` |
| `pillar` | WAF pillar |
| `section` | Checklist or configuration recommendation |
| `summary` | One line in our words |
| `answer` | `in-code`, `you-do-it` or `not-covered` |
| `evidence` | Links to code, checks or runbook; required unless `not-covered` |
| `note` | What is partial; required for `not-covered` |
| `requirements` | Existing requirement IDs this row is met by, if any |

The file also records the source URL and `sources_checked`. The generated table
carries them, so the weekly guidance check reports when the guide changes.

The validator fails on a missing field, a broken link, an unknown requirement
ID or a table that does not match its register. It cannot detect a
recommendation we never copied; that is a review step against the source page.

Existing requirement registers stay. A requirement that meets no Microsoft
recommendation is labelled as this repository's own choice. The four mandatory
tag keys are an example, not Microsoft guidance.

Where no service guide exists, the register names the Microsoft pages used
instead and says there is no service guide.

## First slice

Virtual Network only. Its
[service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network)
had about 54 checklist items and configuration recommendations when read on
2026-12-08. Review the result before repeating it for other services.
