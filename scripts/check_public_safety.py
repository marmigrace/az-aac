"""Fail on identifiers and addresses that must not appear in a public repository."""

import re
import subprocess

from repo_docs import ROOT, finish

PATTERNS = {
    "subscription or tenant identifier": re.compile(
        # Covers subscription_id, tenantId, object_ids, --assignee-object-id and paths.
        r"((subscription|tenant)s?|(subscription|tenant|object|client|principal)[_-]?ids?)"
        r"[\"'\s:=/\[]+"
        r"(?!0{8})[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
        re.I,
    ),
    # Use documentation ranges such as 192.0.2.0/24 in examples.
    "private IP address": re.compile(
        r"(?<![\d.])(10\.\d{1,3}|172\.(1[6-9]|2\d|3[01])|192\.168)(\.\d{1,3}){2}(?![\d.]*\d)"
    ),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "storage or shared access key": re.compile(r"(AccountKey|SharedAccessKey)=[A-Za-z0-9+/=]{20,}"),
    "local user path": re.compile(r"(/Users|/home)/(?!runner\b)[A-Za-z0-9._-]+/"),
}
SKIP = ("icons/", "scripts/check_public_safety.py", "scripts/tests/")


def findings(text):
    return [
        (number, name)
        for number, line in enumerate(text.splitlines(), 1)
        for name, pattern in PATTERNS.items()
        if pattern.search(line)
    ]


def main():
    listed = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    errors = []
    for name in listed:
        path = ROOT / name
        if name.startswith(SKIP) or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        errors += [f"{name}:{line}: {kind}" for line, kind in findings(text)]
    finish(errors, "public safety")


if __name__ == "__main__":
    main()
