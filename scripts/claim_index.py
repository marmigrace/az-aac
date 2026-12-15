"""Resolve evidence ownership once, by the declared repository-relative document."""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

import yaml

from repo_docs import _Loader


class EvidenceLoader(_Loader):
    """Do not let a repeated key silently replace an earlier declaration."""

    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep)
        if len(mapping) != len(node.value):
            raise ValueError("duplicate YAML key")
        return mapping


def read_mapping(path):
    try:
        value = yaml.load(path.read_text(encoding="utf-8"), Loader=EvidenceLoader)
    except (OSError, UnicodeError, yaml.YAMLError, RecursionError) as error:
        raise ValueError("unreadable or invalid YAML") from error
    if not isinstance(value, dict):
        raise ValueError("expected a YAML mapping")
    return value


def safe_path(root, name):
    """Reject aliases and paths unsafe for the weekly report's document header."""
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_./ -]+", name):
        return False
    if any(part in ("", ".", "..") for part in name.split("/")):
        return False
    path = root / name
    try:
        return path.resolve() == path
    except (OSError, RuntimeError):
        return False


@dataclass
class ClaimIndex:
    # Every file gets one state, even if its target is missing or contested.
    states: dict = field(default_factory=dict)
    owners: dict = field(default_factory=dict)
    rows: dict = field(default_factory=dict)
    problems: dict = field(default_factory=lambda: defaultdict(dict))
    totals: Counter = field(default_factory=Counter)

    def reject(self, name, key, state, reason):
        self.states[name] = state
        self.problems[key][name] = reason

    def messages(self, key):
        return [f"{name}: {reason}" for name, reason in self.problems[key].items()]


def row_problem(rows):
    if not isinstance(rows, list) or not rows:
        return "expected a non-empty claims list"
    seen = set()
    for number, row in enumerate(rows, 1):
        fields = ("id", "claim", "quote", "url")
        if not isinstance(row, dict) or any(
            not isinstance(row.get(k), str) or not row[k].strip() for k in fields
        ):
            return f"invalid claim at row {number}, expected id, claim, quote and url"
        if not re.fullmatch(r"[A-Za-z0-9._-]+", row["id"]) or row["id"] in seen:
            return f"invalid or duplicate claim id at row {number}"
        if not any(c.isalnum() for c in row["quote"]):
            return f"empty quotation at row {number}"
        seen.add(row["id"])
    return None


def build_index(root):
    root = root.resolve()
    index = ClaimIndex()
    declared = defaultdict(list)
    folder = root / "sources/claims"
    if not safe_path(root, "sources/claims") or not folder.is_dir():
        raise ValueError("missing or unsafe sources/claims directory")
    for path in sorted(folder.rglob("*")):
        if path.suffix.lower() not in (".yaml", ".yml"):
            continue
        name = path.relative_to(root).as_posix()
        try:
            if not safe_path(root, name) or not path.is_file():
                raise ValueError("unsafe facts file")
            data = read_mapping(path)
        except ValueError as error:
            index.reject(name, name, "malformed", str(error))
            continue
        rows = data.get("claims")
        if isinstance(rows, list):
            index.totals["unchecked"] += len(rows)
        for key, count in (("unverified", "unverified_notes"), ("outline_errors", "outline_errors")):
            if isinstance(data.get(key), list):
                index.totals[count] += len(data[key])
        doc = data.get("document")
        if not safe_path(root, doc) or not doc.endswith(".md"):
            index.reject(name, name, "malformed", "missing or unsafe document path")
            continue
        declared[doc].append((name, rows))

    for doc, entries in declared.items():
        for name, rows in entries:
            problem = row_problem(rows)
            if len(entries) > 1:
                reason = "ambiguous ownership" + (f", {problem}" if problem else "")
                index.reject(name, doc, "ambiguous", reason)
            elif not (root / doc).is_file():
                index.reject(name, doc, "missing", "missing document")
            elif problem:
                index.reject(name, doc, "malformed", problem)
            else:
                index.states[name] = "mapped"
                index.owners[doc] = name
                index.rows[doc] = rows
    return index
