"""Names that get deployed follow architecture/naming-convention.md.

Covers the Azure test kits and the workflows, which create real resources:
<type>-<workload>-<environment>-<region>-<instance>, instance three digits.
"""

import re
import subprocess

from repo_docs import ROOT, finish

SCOPE = ("infra/tests/azure", ".github/workflows")
TYPES = "rg|vnet|snet|nsg|pep|aks|pgsql|evhns|evhcg|evh|kv|log|id"
TOKEN = re.compile(rf"(?<![\w-])(?:{TYPES})-[A-Za-z0-9$<>{{}}_-]+")
CONFIG = ROOT / "infra/tests/azure/config.sh"


def region_codes():
    """The region codes in config.sh, so the checker and the kits share one list."""
    found = re.findall(r"^\s*[a-z0-9]+\) echo ([a-z0-9]+) ;;", CONFIG.read_text(encoding="utf-8"), re.M)
    if not found:
        raise SystemExit(f"no region codes found in {CONFIG}")
    return found


# Names use the region code, not the region word. example-region is for documents.
REGIONS = "|".join([*region_codes(), "example-region"])
FULL = re.compile(rf"(?:{TYPES})(-[a-z0-9]+)+-(dev|test|prod)-({REGIONS})-\d{{3}}")
KEY_VAULT = re.compile(r"kv(-[a-z0-9]+)+-(dev|test|prod)-\d{3}")  # 24 character limit

# "log-analytics" and "log-analytics-workspace" are service names in the test kits, not resource names.
NOT_NAMES = {"id-token", "log-analytics", "log-analytics-workspace"}
# A private endpoint named after the resource it serves. The dot ends a token, so it is matched whole.
ENDPOINT = "pep-${var.name}"
# Parts of a name template, each filled with a sample so the rest of the name is still checked.
SAMPLES = {
    r"\$\{TEST_ORG\}|<org>": "org",
    r"\$\{group_code\}|<group_code>": "grp",
    r"\$\{?code\}?|<code>|<region>": "eus",
    r"\$\{?suffix\}?|<suffix>": "001",
}
# A name that already exists in Azure and cannot change without rebuilding it.
EXCEPTIONS = {
    "rg-aactest-platform-test-001": "holds the Terraform state and the GitHub identity",
    "id-aactest-github-test-australiaeast-001": "the test identity, named with the region word",
    "id-aactest-owner-test-australiaeast-001": "the owner identity, named with the region word",
    "id-aactest-aks-test-australiaeast-001": "the AKS cluster identity, named with the region word",
    # Placeholder values in .github/workflows/validate.yml for offline checks. Nothing is
    # created with them. The workflow is outside the kits' owner's scope, so they stay.
    "rg-offline-test-australiaeast-001": "offline placeholder in validate.yml, never created",
    "rg-example-test-australiaeast-001": "offline placeholder in validate.yml, never created",
}


def wrong(text):
    """(line number, name) for each name that breaks the convention."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        for name in TOKEN.findall(line.replace(ENDPOINT, "")):
            if name in NOT_NAMES or name in EXCEPTIONS:
                continue
            filled = name
            for placeholder, sample in SAMPLES.items():
                filled = re.sub(placeholder, sample, filled)
            if not (FULL.fullmatch(filled) or KEY_VAULT.fullmatch(filled)):
                found.append((number, name))
    return found


def main():
    listed = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", *SCOPE],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    errors = []
    for name in listed:
        path = ROOT / name
        if name.endswith(".lock.hcl") or not path.is_file():
            continue
        errors += [
            f"{name}:{line}: {bad} does not follow architecture/naming-convention.md"
            for line, bad in wrong(path.read_text(encoding="utf-8", errors="ignore"))
        ]
    finish(errors, "names")


if __name__ == "__main__":
    main()
