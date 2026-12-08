# Source register

The external pages that reference architectures, patterns and other documents
here rely on. Use it to ground new writing and to find every document affected
when a page changes.

## What's here

| Item | What it holds |
| --- | --- |
| `registry.yaml` | Every cited page on a source domain, with the files that cite it |
| [notes/](notes/README.md) | Short notes in our own words, only where a reader needs them |

## The register

- `source_domains`: a URL on one of these must be in the register. Any other
  link is a reference, not a source.
- `candidates`: cited, but not yet read and approved by a person.
- `sources`: approved. Each has `url`, `approved_by`, `approved_on`,
  `review_by` and `cited_in`.
- `checked_on`, on either list: the date an assisted source check opened the
  page. It is not approval.

## Rules

- Before writing about a product, look in the register for a page that already
  covers it, open it, and cite its URL.
- A page not in the register can be cited; add it as a candidate in the same
  change.
- Only a person who has read a page moves it to `sources`. Assistants and
  scripts never approve or remove an entry.
- Set `review_by` six months after approval for Microsoft, GitHub and
  HashiCorp pages.
- Keep links and notes, not copies of pages.
- Nothing is blocked on approval yet.

## Limitations

The register is not yet synchronised or checked automatically. Add new pages
and remove stale `cited_in` entries by hand until a check exists.
