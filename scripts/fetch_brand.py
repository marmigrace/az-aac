"""Fetch the Ink & Signal tokens from the engineering-guide repository.

The brand guide stays in marmigrace/engineering-guide under docs/brand/. This
script reads tokens.json from there with your GitHub sign-in (`gh`), because
that repository is private and CI has no access to it. It writes
docs/brand/tokens.json for the chart generator and docs/brand/source.json with
the source commit, so a reader can see which version was fetched.

    python scripts/fetch_brand.py            fetch and write both files
    python scripts/fetch_brand.py --check    compare the local copy with the source

--check needs the network and `gh auth login`. It is not part of
scripts/check.py or CI.
"""

import base64
import json
import subprocess
import sys

from repo_docs import ROOT

REPO = "marmigrace/engineering-guide"
PATH = "docs/brand/tokens.json"
TOKENS = ROOT / "docs/brand/tokens.json"
SOURCE = ROOT / "docs/brand/source.json"


def gh(path):
    """Run `gh api` and return its text output. Raises SystemExit with the reason on failure."""
    result = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(f"gh api failed. Run `gh auth login` with access to {REPO}.\n{result.stderr.strip()}")
    return result.stdout


def decode(contents):
    """Return the file text from a GitHub contents API response, and check it is valid tokens."""
    text = base64.b64decode(contents["content"]).decode("utf-8")
    data = json.loads(text)
    missing = [k for k in ("light", "dark", "typography") if k not in data]
    if missing:
        raise SystemExit(f"{PATH} has no {', '.join(missing)}. It does not look like the brand tokens.")
    return text


def fetch(run=gh):
    contents = json.loads(run(f"repos/{REPO}/contents/{PATH}"))
    commit = json.loads(run(f"repos/{REPO}/commits?path={PATH}&per_page=1"))[0]["sha"]
    return decode(contents), commit


def source_note(commit):
    return json.dumps({"repo": REPO, "path": PATH, "commit": commit}, indent=2) + "\n"


def main(argv, run=gh):
    text, commit = fetch(run)
    if "--check" in argv:
        same = TOKENS.read_text(encoding="utf-8") == text
        same = same and SOURCE.read_text(encoding="utf-8") == source_note(commit)
        print("brand: OK" if same else f"brand: FAIL, the copy is behind {REPO}, run python scripts/fetch_brand.py")
        return 0 if same else 1
    TOKENS.write_text(text, encoding="utf-8")
    SOURCE.write_text(source_note(commit), encoding="utf-8")
    print(f"brand: fetched {PATH} at {commit[:7]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
