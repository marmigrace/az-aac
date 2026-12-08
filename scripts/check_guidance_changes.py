"""Report Microsoft pages that changed after a document's sources were checked.

Prints a Markdown report. Exits 0 either way: a change raises an issue for
review, it never edits documents or fails an unrelated pull request.
"""

import concurrent.futures
import re
import urllib.error
import urllib.request

from check_links import FENCE
from repo_docs import ROOT, front_matter
from validate_docs import documents

UPDATED = re.compile(r'<meta name="updated_at" content="(\d{4}-\d{2}-\d{2})')
LEARN = re.compile(r"https://learn\.microsoft\.com/[^\s<>()\[\]\"'`|]+")


def updated_on(html):
    match = UPDATED.search(html)
    return match.group(1) if match else None


def normalise(url):
    url = url.split("#")[0].rstrip(".,;:*")
    return re.sub(r"(\.com)/[a-z]{2}-[a-z]{2}/", r"\1/", url)


def affected(cited, pages):
    """cited: url -> [(document, sources_checked)]; pages: url -> updated date."""
    return sorted(
        (document, url, pages[url], checked)
        for url, documents_citing in cited.items()
        if pages.get(url)
        for document, checked in documents_citing
        if checked is None or checked < pages[url]
    )


def citations():
    cited = {}
    for path, _ in documents():
        checked = (front_matter(path) or {}).get("sources_checked")
        text = FENCE.sub("", path.read_text(encoding="utf-8"))
        for url in {normalise(u) for u in LEARN.findall(text)}:
            cited.setdefault(url, []).append((str(path.relative_to(ROOT)), checked))
    return cited


def fetch(url):
    """Return (updated date or None, problem or None)."""
    request = urllib.request.Request(
        url.replace(".com/", ".com/en-us/", 1), headers={"User-Agent": "guidance-check"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            date = updated_on(response.read().decode("utf-8", errors="ignore"))
            return date, None if date else "no update date on the page"
    except urllib.error.HTTPError as error:
        return None, f"HTTP {error.code}"
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return None, "unreachable"


def render(changes, problems):
    lines = []
    if changes:
        lines += [
            f"## Pages changed since sources were checked ({len(changes)})",
            "",
            "A newer page is not proof that the document is wrong. Review it with the",
            "`source-review` skill, then update `sources_checked`.",
            "",
            "| Document | Page | Page updated | Sources checked |",
            "| --- | --- | --- | --- |",
        ]
        lines += [
            f"| `{d}` | {url} | {updated} | {checked or 'never'} |"
            for d, url, updated, checked in changes
        ]
    if problems:
        lines += ["", f"## Pages that could not be compared ({len(problems)})", ""]
        lines += [f"- {url}: {why}" for url, why in sorted(problems.items())]
    return "\n".join(lines)


def main():
    cited = citations()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = dict(zip(cited, pool.map(fetch, cited)))
    pages = {url: date for url, (date, _) in results.items()}
    problems = {url: why for url, (_, why) in results.items() if why}
    report = render(affected(cited, pages), problems)
    # A GitHub issue body is limited to 65,536 characters.
    if len(report) > 60000:
        report = report[:60000].rsplit("\n", 1)[0] + "\n\nList truncated. Run the script locally."
    print(report)


if __name__ == "__main__":
    main()
