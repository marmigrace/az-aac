"""Check that quoted evidence for product claims is really on the cited page."""


import re
import sys
import urllib.request
from functools import cache
from html import unescape
from pathlib import Path

from repo_docs import ROOT, finish, load_yaml


def fold(text):
    """Letters and digits only, so spacing and punctuation cannot fail a true quote."""
    return re.sub(r"[^0-9a-z]+", "", text.lower())


def errors(claims, document, fetch):
    found = []
    for claim in claims:
        html = fetch(claim["url"])
        quote = re.sub(r"\]\([^)]*\)", "]", claim["quote"])
        if html is None:
            found.append(f"{claim['id']}: could not read {claim['url']}")
        elif fold(quote) not in fold(page_text(html)):
            found.append(f"{claim['id']}: quote not found on {claim['url']}")
    claimed = {address(claim["url"]) for claim in claims}
    # A Well-Architected code such as [SE:06](...) labels a line; it states no product fact.
    document = re.sub(r"\[(?:RE|SE|CO|OE|PE):[0-9]{2}\]\([^)]*\)", "", document)
    cited = re.findall(r"https://learn\.microsoft\.com[^)\s>\"|`]*", document)
    missing = sorted({address(url) for url in cited} - claimed)
    return found + [f"no claim for {url}" for url in missing]


def address(url):
    """One spelling per page: no locale, query, fragment or trailing mark."""
    url = url.split("#")[0].split("?")[0].rstrip("/.,:;")
    return url.replace("learn.microsoft.com/en-us/", "learn.microsoft.com/")


def check_document(path, root, fetch):
    facts = f"sources/claims/{Path(path).stem}.yaml"
    if not (root / facts).exists():
        return [f"{path}: no facts file {facts}"]
    claims = load_yaml(root / facts)["claims"]
    document = (root / path).read_text(encoding="utf-8")
    return [f"{path}: {error}" for error in errors(claims, document, fetch)]


@cache
def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "docs-check"})
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            return response.read().decode("utf-8", "replace")
    except (OSError, ValueError):
        return None


def main():
    found = []
    for path in sys.argv[1:]:
        found += check_document(path, ROOT, download)
    if not sys.argv[1:]:
        found.append("usage: check_claims.py <document.md> ...")
    finish(found, "claims")


def page_text(html):
    html = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", html)
    text = unescape(re.sub(r"<[^>]+>", " ", html))
    return " ".join(text.replace("’", "'").split())


if __name__ == "__main__":
    main()
