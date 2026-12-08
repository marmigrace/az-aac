---
name: source-review
description: Use when a source review is due, a "review due" issue appears, an Azure product claim looks stale, or before setting sources_checked on a document.
---

# Source review

Confirms that cited Microsoft sources still support what a document says.

1. List due documents with `python scripts/check_reviews.py`. Work one Azure
   domain at a time.
2. Delegate read-only checking to `evidence-verifier`. It opens each cited URL
   and looks for retirements, changed defaults and renamed products that affect
   the document.
3. Give each document one verdict: `VERIFIED` (every cited source opened and
   supports its claim), `PARTIAL` or `NOT CHECKED`.
4. Hand corrections to the owner of the document. Where Microsoft's
   recommendation differs from the repository default, either follow it as a
   proposed change or record the deviation and ask the accountable owner.
5. Set `sources_checked` to today only for `VERIFIED` documents, with
   `review_by` six months later. Otherwise leave the old date.
6. Check selection guides and patterns that repeat a corrected claim;
   `cited_in` in `sources/registry.yaml` lists the files that use each page.
7. Set `checked_on` in the register for each page actually opened. Never move a
   page to `sources`; only a person who has read it approves it.

A checked date means the sources were read. It is not approval, testing or
Azure verification.
