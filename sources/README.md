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

## Check coverage offline

Run the inventory before requesting a review. Use the same date for both
checkouts so a deadline passing cannot look like a code change.

```sh
python3 scripts/check_source_inventory.py --as-of 2026-12-13
python3 scripts/check_source_inventory.py --as-of 2026-12-13 --baseline ../base
```

Use `--root` to inspect another checkout. The command prints JSON and leaves
both checkouts unchanged. It runs separately from `scripts/check.py`.

- `documents` maps each repository-relative Markdown path to one facts file.
  Only the declared `document` selects a page. A claim ID is local to that file.
- `mapped`, `ambiguous`, `missing` and `malformed` count files. Two owners of
  one document count as two ambiguous files. Neither supplies evidence.
- `unchecked` counts rows in readable claim lists. The inventory opens no
  external pages. It counts authors' unverified notes and outline errors separately.
- `unmatched` lists Markdown files with source links and no usable owner.
  Review these before requesting new facts files. Some are indexes or examples.
- `findings` lists register gaps by page and file. Check missing associations
  and obsolete links in both directions. Review dates fall due on the date shown.
  `listed_sources` counts register entries, without certifying the approval.

The inventory scans literal links in tracked and non-ignored Markdown and YAML
files, excluding the register itself. Examples and quoted links can appear in
the results. It reports associations in other formats as unchecked.
Page keys omit the Learn locale, query, fragment and trailing slash.
Path case stays significant. Inspect version and configuration selectors
in the original URL before relying on a match.

With a baseline, exit 1 means a new finding or newly unmatched page.
Compare `new`, `inherited` and `resolved` by identity. Without a baseline,
exit 1 reports all findings. Exit 0 means no findings in that scope.
Exit 2 means the inventory could not run.

## Review a quotation

Use `python3 scripts/check_claims.py <document.md>` for an explicit online
check. The scheduled command uses `--all reports` with a fresh directory.
Both use the same mapping. Each report filename hashes the full document
path. The first line identifies the document for the weekly workflow.

| Result | What the reviewer does |
| --- | --- |
| `matched` | Read the surrounding text and check the meaning, tier and network conditions. |
| `not_found` | Check whether the wording, page or formatting changed. |
| `unreadable` | Retry the page. Its contents remain unknown. |
| `unsupported` | Check the destination, redirect or format. The checker only reads HTML from allowed HTTPS hosts. |
| No claim | Find evidence for the cited page or correct the reference. |

Exit 0 covers quotation and citation checks only. Exit 1 reports findings.
Exit 2 stops the job on a setup or output failure. The checker never updates
approval fields or review dates.

### Example of a tier mismatch

Use [Service Bus claim C1](claims/service-bus.yaml) as an offline example.
Suppose a test page repeats the stored quotation about Premium namespaces
exactly, but a proposed design places the private endpoint on Standard.
The quotation matches. It gives no support for that Standard configuration.

An independent reviewer must check the current source and the proposed tier.
The [repository standard](../architecture/standards/service-bus.md) records
the design choice separately. A text match cannot approve the source,
accept an exception or prove the configuration works.
