#!/usr/bin/env python3
"""Compare a small Microsoft Learn allowlist with a reviewed baseline."""

import argparse
import hashlib
import json
import os
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "scripts" / "acr_guidance_baseline.json"
ALGORITHM = "learn-content-text-links-v1"
MARKER = "<!-- acr-guidance-monitor-v1 -->"
SOURCES = {
    "private-endpoints": {
        "url": "https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints",
        "paths": [
            "architecture/reference-architectures/containers/azure-container-registry-platform.md",
            "architecture/service-guides/containers/azure-container-registry.md",
            "architecture/patterns/containers/private-acr.md",
        ],
    },
    "import-images": {
        "url": "https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images",
        "paths": [
            "architecture/reference-architectures/containers/azure-container-registry-platform.md",
            "architecture/service-guides/containers/azure-container-registry.md",
            "architecture/patterns/containers/private-acr.md",
            "infra/policy-as-code/ACR.md",
        ],
    },
    "customer-managed-keys": {
        "url": "https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys",
        "paths": [
            "architecture/reference-architectures/containers/azure-container-registry-platform.md",
            "architecture/service-guides/containers/azure-container-registry.md",
            "architecture/patterns/containers/private-acr.md",
        ],
    },
}
MAX_BYTES = 2_000_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class LearnContent(HTMLParser):
    """Capture the title and article content divs, excluding page chrome."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.skipped = 0
        self.sections = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if self.current is None:
            if tag == "div" and attrs.get("class") == "content":
                self.current = []
                self.depth = 1
            return
        if tag in ("script", "style"):
            self.skipped += 1
        if not self.skipped and tag == "a" and "href" in attrs:
            self.current.append(" link:" + attrs["href"] + " ")
        if tag == "div":
            self.depth += 1

    def handle_endtag(self, tag):
        if self.current is None:
            return
        if tag in ("script", "style") and self.skipped:
            self.skipped -= 1
        if tag == "div":
            self.depth -= 1
            if self.depth == 0:
                self.sections.append(" ".join("".join(self.current).split()))
                self.current = None

    def handle_data(self, data):
        if self.current is not None and not self.skipped:
            self.current.append(data)


def digest_html(raw):
    parser = LearnContent()
    parser.feed(raw.decode("utf-8", errors="strict"))
    parser.close()
    if parser.current is not None or len(parser.sections) != 2:
        raise ValueError("unexpected article structure")
    title, body = parser.sections
    if not title or len(body) < 500:
        raise ValueError("article content missing or too short")
    canonical = json.dumps([title, body], ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def fetch(url):
    opener = build_opener(NoRedirect())
    request = Request(url, headers={"User-Agent": "acr-guidance-monitor/1.0"})
    try:
        with opener.open(request, timeout=30) as response:
            if response.status != 200 or response.headers.get_content_type() != "text/html":
                return "indeterminate", None
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                return "indeterminate", None
            return "ok", digest_html(body)
    except HTTPError as exc:
        if 300 <= exc.code < 400:
            return "redirected", None
        return "unavailable", None
    except (URLError, TimeoutError, OSError):
        return "unavailable", None
    except (UnicodeError, ValueError):
        return "indeterminate", None


def load_baseline():
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    if data.get("algorithm") != ALGORITHM or set(data.get("sources", {})) != set(SOURCES):
        raise ValueError("baseline algorithm or source set does not match allowlist")
    for source_id, source in SOURCES.items():
        entry = data["sources"][source_id]
        if entry.get("url") != source["url"] or not re.fullmatch(r"[0-9a-f]{64}", entry.get("sha256", "")):
            raise ValueError("baseline URL or digest is invalid")
    return data["sources"]


def check(baseline, fetcher=fetch):
    results = {}
    for source_id, source in SOURCES.items():
        status, digest = fetcher(source["url"])
        if status == "ok":
            status = "unchanged" if digest == baseline[source_id]["sha256"] else "changed"
        results[source_id] = {"status": status, "sha256": digest}
    return results


def snapshot(fetcher=fetch):
    entries = {}
    for source_id, source in SOURCES.items():
        status, digest = fetcher(source["url"])
        if status != "ok":
            raise ValueError(f"{source_id}: {status}; snapshot not created")
        entries[source_id] = {"url": source["url"], "sha256": digest}
    return {"algorithm": ALGORITHM, "sources": entries}


def render(results):
    lines = [
        MARKER,
        "## ACR Microsoft guidance monitoring",
        "",
        "Compare each changed source with the captured baseline and assess the listed artefacts. "
        "A change is not proof that guidance needs updating.",
        "",
    ]
    for source_id, result in results.items():
        source = SOURCES[source_id]
        lines += [
            f"### {source_id}: {result['status']}",
            f"- Source: {source['url']}",
            f"- Current SHA-256: `{result['sha256'] or 'not available'}`",
            "- Potentially affected artefacts:",
        ]
        lines.extend(f"  - `{path}`" for path in source["paths"])
        lines.append("")
    lines.append("Review, propose a pull request if needed, and run relevant tests before merging. "
                 "No artefacts or baseline are updated automatically.")
    return "\n".join(lines)


def github_request(method, path, token, body=None):
    url = "https://api.github.com" + path
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = Request(url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with build_opener(NoRedirect()).open(req, timeout=30) as response:
        return json.load(response)


def publish(results, repository, token, api=github_request):
    if not any(item["status"] == "changed" for item in results.values()):
        return "no changed sources; no issue written"
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("invalid GitHub repository")
    base = f"/repos/{repository}/issues"
    found = []
    for page in range(1, 21):
        items = api("GET", f"{base}?state=open&per_page=100&page={page}", token)
        if not isinstance(items, list):
            raise ValueError("unexpected issue listing")
        found.extend(item for item in items if "pull_request" not in item
                     and item.get("user", {}).get("login") == "github-actions[bot]"
                     and MARKER in (item.get("body") or ""))
        if len(items) < 100:
            break
    else:
        raise ValueError("issue list exceeds pilot limit")
    if len(found) > 1:
        raise ValueError("multiple open monitor issues; resolve duplicates manually")
    payload = {"title": "Review ACR Microsoft guidance changes", "body": render(results)}
    if found:
        if found[0].get("body") != payload["body"]:
            api("PATCH", f"{base}/{int(found[0]['number'])}", token, payload)
        return "existing review issue found"
    api("POST", base, token, payload)
    return "review issue created"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["check", "snapshot", "publish"])
    parser.add_argument("--report", help="JSON report path for check or publish")
    args = parser.parse_args()
    try:
        if args.command == "snapshot":
            print(json.dumps(snapshot(), indent=2))
            return 0
        if args.command == "check":
            baseline = load_baseline()
            results = check(baseline)
            print(render(results))
            if args.report:
                Path(args.report).write_text(json.dumps(results), encoding="utf-8")
            return 2 if any(r["status"] not in ("unchanged", "changed") for r in results.values()) else 0
        if not args.report:
            raise ValueError("publish requires --report")
        results = json.loads(Path(args.report).read_text(encoding="utf-8"))
        if set(results) != set(SOURCES) or any(
            r.get("status") not in ("unchanged", "changed", "unavailable", "redirected", "indeterminate")
            or (r.get("sha256") is not None and not re.fullmatch(r"[0-9a-f]{64}", r["sha256"]))
            for r in results.values()
        ):
            raise ValueError("invalid report")
        print(publish(results, os.environ["GITHUB_REPOSITORY"], os.environ["GH_TOKEN"]))
        return 0
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        print(f"monitor failed: {type(exc).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
