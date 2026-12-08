"""List architecture documents whose review date has arrived.

Prints a Markdown report. Exits 0 either way: a due review raises an issue,
it never fails an unrelated pull request.
"""

import datetime

from repo_docs import ROOT, front_matter
from validate_docs import documents


def due(docs, today):
    return sorted(
        (data["review_by"], label, data.get("sources_checked"))
        for label, data in docs
        if data and data["review_by"] <= today
    )


def report(rows):
    if not rows:
        return ""
    lines = [
        "Documents due for source review.",
        "",
        "| Review by | Document | Sources last checked |",
        "| --- | --- | --- |",
    ]
    lines += [f"| {by} | `{label}` | {checked or 'never'} |" for by, label, checked in rows]
    return "\n".join(lines)


def main():
    docs = [(str(p.relative_to(ROOT)), front_matter(p)) for p, _ in documents()]
    print(report(due(docs, datetime.date.today().isoformat())))


if __name__ == "__main__":
    main()
