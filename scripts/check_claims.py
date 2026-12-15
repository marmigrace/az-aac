"""Check quotations for declared documents. A match still needs independent review."""

import argparse
import hashlib
import re
from functools import lru_cache
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit

from claim_index import build_index, safe_path
from claim_retrieval import UnsupportedSource, download, validate_url
from repo_docs import ROOT, finish

URL = re.compile(r"""https?://[^\s<>()\[\]"'`|]+""", re.I)
WAF_LABEL = re.compile(r"\[(?:RE|SE|CO|OE|PE):[0-9]{2}\]\([^)]*\)")


@lru_cache(maxsize=8)
def page_text(html):
    html = re.sub(r"(?is)<!--.*?-->|<(script|style)\b.*?</\1>", " ", html)
    # Inline markup must not split a number or add a space before punctuation.
    html = re.sub(r"(?is)</?(?:a|b|code|em|i|span|strong|u)\b[^>]*>", "", html)
    text = unescape(re.sub(r"<[^>]+>", " ", html))
    return " ".join(text.replace("’", "'").split())


def quote_matches(quote, text):
    """Ignore Markdown links and whitespace. Keep word boundaries and numeric punctuation."""
    quote = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", quote)
    quote = re.sub(r"(`|\*\*)(.+?)\1", r"\2", quote)
    phrase = " ".join(quote.replace("’", "'").split()).removesuffix(".")
    if not any(c.isalnum() for c in phrase):
        return False
    left = r"(?<!\w)" if phrase[0].isalnum() else ""
    right = r"(?!\w)" if phrase[-1].isalnum() else ""
    if phrase[0].isdigit():
        left += r"(?<!\d,)(?<![-−./])"
    if phrase[-1].isdigit():
        right += r"(?![.,/]\d|%)"
    return re.search(left + re.escape(phrase) + right, text, re.I) is not None


def address(url):
    """Page key only. Fetch the original URL, including version and pivot selectors."""
    parts = urlsplit(url)
    host = parts.netloc.lower()
    path = parts.path.rstrip("/.,:;*")
    if host == "learn.microsoft.com":
        path = re.sub(r"^/[a-z]{2}-[a-z]{2}/", "/", path, flags=re.I)
    return f"{parts.scheme}://{host}{path}"


def citations(text, domains):
    found = set()
    for url in URL.findall(text):
        parts = urlsplit(url)
        if "{" in parts.path or "}" in parts.path:
            continue
        if parts.netloc.lower() in domains:
            found.add(address(url))
    return found


def missing_claims(claims, document):
    cited = citations(WAF_LABEL.sub("", document), {"learn.microsoft.com"})
    claimed = set()
    for row in claims:
        try:
            validate_url(row["url"])
        except UnsupportedSource:
            continue
        claimed.add(address(row["url"]))
    return sorted(cited - claimed)


def quotation_state(claim, fetch):
    """Only assess retrieval and the quoted text. Meaning requires a separate review."""
    try:
        validate_url(claim["url"])
        html = fetch(claim["url"])
    except UnsupportedSource:
        return "unsupported"
    except OSError:
        return "unreadable"
    text = page_text(html) if html else ""
    if not text:
        return "unreadable"
    return "matched" if quote_matches(claim["quote"], text) else "not_found"


def errors(claims, document, fetch):
    found = []
    for claim in claims:
        url, label = claim["url"], claim["id"]
        state = quotation_state(claim, fetch)
        if state == "unsupported":
            found.append(f"{label}: unsupported source or format")
        elif state == "unreadable":
            found.append(f"{label}: could not read {url}")
        elif state == "not_found":
            found.append(f"{label}: quote not found on {url}")
    return found + [f"no claim for {url}" for url in missing_claims(claims, document)]


def problems(path, root, fetch, index):
    if path in index.problems:
        return index.messages(path)
    if path not in index.rows:
        return ["no facts file declares this document"]
    try:
        document = (root / path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ["could not read document"]
    return [f"{index.owners[path]}: {issue}" for issue in errors(index.rows[path], document, fetch)]


def check_document(path, root, fetch, index=None):
    if index is None and not (root / "sources/claims").exists():
        return [f"{path}: no facts file declares this document"]
    issues = problems(str(path), root, fetch, index or build_index(root))
    return [f"{path}: {issue}" for issue in issues]


def scan(root, fetch, index=None):
    """Check each uniquely owned document once. Include every rejected declaration."""
    index = index or build_index(root)
    found = {key: index.messages(key) for key in index.problems}
    for path in sorted(index.owners):
        issues = problems(path, root, fetch, index)
        if issues:
            found[path] = issues
    return found


def write_reports(found, directory):
    """Keep one flat report per path. The weekly workflow extracts the first line."""
    if any(not safe_path(ROOT, path) for path in found):
        raise ValueError("unsafe report identifier, check facts file names")
    for path, issues in sorted(found.items()):
        report = directory / (hashlib.sha256(path.encode()).hexdigest() + ".md")
        if report.is_symlink():
            raise ValueError("unsafe report output")
        lines = "\n".join(f"- {issue}" for issue in issues)
        report.write_text(
            f"A page cited by `{path}` needs an evidence review.\n\n"
            f"{lines}\n\n"
            "An unreadable page leaves the quote unchecked. A missing quote needs investigation. "
            "Check the wording, tier and configuration independently. "
            "A person updates the document and its facts file after review. "
            "The workflow never edits either.\n",
            encoding="utf-8",
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", type=Path, metavar="REPORT_DIRECTORY")
    parser.add_argument("documents", nargs="*")
    args = parser.parse_args()
    if bool(args.all) == bool(args.documents):
        parser.error("supply document paths or --all REPORT_DIRECTORY")
    try:
        index = build_index(ROOT)
        if not index.states:
            raise ValueError("no facts files found")
        if args.all:
            if args.all.resolve() != args.all.absolute() or any(args.all.glob("*.md")):
                raise ValueError("use a fresh report directory without symlinks or Markdown files")
            args.all.mkdir(parents=True, exist_ok=True)
            changed = scan(ROOT, download, index)
            write_reports(changed, args.all)
            found = [f"{p}: {e}" for p, issues in changed.items() for e in issues]
        else:
            found = [e for p in args.documents for e in check_document(p, ROOT, download, index)]
    except (ValueError, OSError, RuntimeError) as error:
        parser.exit(2, f"claims: {error}\n")
    finish(found, "claims")


if __name__ == "__main__":
    main()
