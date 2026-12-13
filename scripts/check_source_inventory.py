"""Compare claim ownership and literal citations offline. Never write to the register."""

import argparse
import datetime
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from check_claims import address, citations, missing_claims
from claim_index import build_index, read_mapping, safe_path
from claim_retrieval import UnsupportedSource, validate_url
from repo_docs import ROOT

REGISTER = "sources/registry.yaml"
SUFFIXES = (".md", ".yaml", ".yml")


def inputs(root):
    """Use tracked and non-ignored inputs in a checkout, or a small standalone fixture."""
    if (root / ".git").exists():
        result = subprocess.run(
            ["git", "ls-files", "-co", "--exclude-standard", "-z", "--", "*.md", "*.yaml", "*.yml"],
            cwd=root, capture_output=True, text=True, check=True,
        )
        return set(result.stdout.split("\0")) - {"", REGISTER}
    return {p.relative_to(root).as_posix() for p in root.rglob("*")
            if p.is_file() and p.suffix in SUFFIXES} - {REGISTER}


def register_entries(data, today, issues):
    """Keep approval state independent from page availability and literal use."""
    counts = Counter()
    listed = defaultdict(set)
    for group in ("sources", "candidates"):
        entries = data.get(group)
        if not isinstance(entries, list):
            raise ValueError(f"invalid register list {group}")
        for number, entry in enumerate(entries, 1):
            if not isinstance(entry, dict):
                raise ValueError(f"invalid {group} entry {number}")
            url = entry.get("url")
            try:
                validate_url(url)
            except UnsupportedSource:
                issues["invalid_url"].add(f"{group} entry {number}")
                continue
            page = address(url)
            counts[page] += 1
            if group == "sources":
                person = entry.get("approved_by")
                try:
                    datetime.date.fromisoformat(entry.get("approved_on"))
                except (TypeError, ValueError):
                    issues["incomplete_approval"].add(page)
                if not isinstance(person, str) or not person.strip():
                    issues["incomplete_approval"].add(page)
            if group == "sources" or "review_by" in entry:
                try:
                    review = datetime.date.fromisoformat(entry.get("review_by"))
                except (TypeError, ValueError):
                    issues["invalid_review"].add(page)
                else:
                    if review <= today:
                        issues["review_due"].add(f"{page} {review}")
            names = entry.get("cited_in")
            if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
                issues["invalid_cited_in"].add(page)
                continue
            if len(names) != len(set(names)):
                issues["duplicate_cited_in"].add(page)
            listed[page].update(names)
    for page, count in counts.items():
        if count > 1:
            issues["duplicate_url"].add(f"{page} ({count} entries)")
    return counts, listed


def inventory(root, today):
    root = root.resolve()
    index = build_index(root)
    if not index.states or not safe_path(root, REGISTER):
        raise ValueError("missing claim files or unsafe register")
    data = read_mapping(root / REGISTER)
    domains = data.get("source_domains")
    if not isinstance(domains, list) or not domains or not all(isinstance(d, str) for d in domains):
        raise ValueError("invalid source_domains")
    issues = defaultdict(set)
    registered, listed = register_entries(data, today, issues)
    counts = Counter(index.states.values())
    counts.update(index.totals)
    counts.update(files=len(index.states), listed_sources=len(data["sources"]),
                  candidates=len(data["candidates"]), canonical_pages=len(registered))
    for key, reasons in index.problems.items():
        for name, reason in reasons.items():
            issues[index.states[name]].add(f"{key} {name}: {reason}")

    actual = {}
    unmatched = []
    for name in sorted(inputs(root) | set(index.owners) | set(index.states)):
        if not safe_path(root, name) or not (root / name).is_file():
            issues["unreadable"].add(name)
            continue
        try:
            text = (root / name).read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            issues["unreadable"].add(name)
            continue
        pages = citations(text, domains)
        if name in index.owners:
            rows = index.rows[name]
            for row in rows:
                try:
                    validate_url(row["url"])
                except UnsupportedSource:
                    issues["unsupported"].add(f"{name} {row['id']}")
            for page in missing_claims(rows, text):
                issues["no_claim"].add(f"{name} {page}")
        elif name.endswith(".md") and pages:
            unmatched.append(name)
        actual[name] = pages
        for page in pages:
            if page not in registered:
                issues["unregistered"].add(f"{name} {page}")
            elif name not in listed[page]:
                issues["missing_cited_in"].add(f"{name} {page}")

    for page, names in listed.items():
        for name in names:
            pair = f"{name} {page}"
            if not safe_path(root, name) or not (root / name).is_file():
                issues["wrong_cited_in"].add(pair)
            elif name not in actual:
                issues["unchecked_cited_in"].add(pair)
            elif page not in actual[name]:
                issues["wrong_cited_in"].add(pair)

    counts["unmatched"] = len(unmatched)
    counts["unregistered_pages"] = len({p for pages in actual.values() for p in pages} - registered.keys())
    for category in ("mapped", "ambiguous", "missing", "malformed", "unchecked"):
        counts.setdefault(category, 0)
    return {
        "as_of": today.isoformat(), "counts": dict(counts), "documents": index.owners,
        "unmatched": unmatched,
        "findings": {kind: sorted(items) for kind, items in issues.items() if items},
    }


def compare(base, head):
    """Compare identities so one fix cannot mask a different new finding."""
    diff = {"new": {}, "inherited": {}, "resolved": {}}
    old = dict(base["findings"], unmatched=base["unmatched"])
    current = dict(head["findings"], unmatched=head["unmatched"])
    for kind in sorted(old.keys() | current.keys()):
        before = set(old.get(kind, []))
        after = set(current.get(kind, []))
        for label, items in (("new", after - before), ("inherited", after & before),
                             ("resolved", before - after)):
            if items:
                diff[label][kind] = sorted(items)
    return diff


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--baseline", type=Path, help="Read-only base checkout to compare")
    parser.add_argument("--as-of", type=datetime.date.fromisoformat, required=True)
    args = parser.parse_args()
    try:
        result = inventory(args.root, args.as_of)
        if args.baseline:
            base = inventory(args.baseline, args.as_of)
            result["baseline_counts"] = base["counts"]
            result["comparison"] = compare(base, result)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"inventory: {error}\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    active = result["comparison"]["new"] if args.baseline else result["findings"]
    return int(bool(active))


if __name__ == "__main__":
    raise SystemExit(main())
