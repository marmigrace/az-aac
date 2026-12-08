"""Report external links in Markdown that no longer resolve.

Prints a Markdown report. Exits 0 either way: a dead link raises an issue,
it never fails an unrelated pull request.
"""

import concurrent.futures
import re
import urllib.error
import urllib.request

from check_links import FENCE, markdown_files
from repo_docs import ROOT

URL = re.compile(r"https?://[^\s<>()\[\]\"'`|]+")
SKIP_HOSTS = ("portal.azure.com", ".example", "localhost")


def urls():
    found = {}
    for path in markdown_files():
        if path.parts[len(ROOT.parts)] in ("icons", "template"):
            continue
        for url in URL.findall(FENCE.sub("", path.read_text(encoding="utf-8"))):
            url = url.rstrip(".,;:*").split("#")[0]
            if not any(host in url for host in SKIP_HOSTS):
                found.setdefault(url, set()).add(str(path.relative_to(ROOT)))
    return found


def status(url):
    request = urllib.request.Request(url, headers={"User-Agent": "link-check"})
    try:
        with urllib.request.urlopen(request, timeout=30):
            return None
    except urllib.error.HTTPError as error:
        # Only "gone" is a finding. Throttling and bot blocks are not.
        return f"HTTP {error.code}" if error.code in (404, 410) else None
    except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
        return f"unreachable: {getattr(error, 'reason', error)}"


def main():
    found = urls()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = dict(zip(found, pool.map(status, found)))
    dead = sorted((url, why) for url, why in results.items() if why)
    if dead:
        print("External links that did not resolve.\n")
        print("| Link | Result | Used in |\n| --- | --- | --- |")
        for url, why in dead:
            print(f"| {url} | {why} | {', '.join(sorted(found[url]))} |")


if __name__ == "__main__":
    main()
