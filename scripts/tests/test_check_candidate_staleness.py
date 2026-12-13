"""Tests for scripts/check_candidate_staleness.py."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_candidate_staleness as ccs


def _write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_flags_bare_runbook_and_implementation_claims(tmp_path):
    arch = "architecture/reference-architectures/data/sample-platform.md"
    _write(
        tmp_path,
        arch,
        "\n".join(
            [
                "| S-REQ-005 | Operations | Runbooks missing. |",
                "| S-REQ-006 | Deployment | No implementation or control evidence. |",
                "| Block | Data store | Platform owner, no component |",
                "| DM-REQ-006 | Trace | None exists. |",
            ]
        ),
    )
    register = {
        "resources": [
            {
                "name": "Sample Service",
                "architecture": arch,
                "runbook": "architecture/runbooks/sample-operations.md",
                "module": "infra/terraform/modules/data/sample",
            }
        ]
    }
    hits = ccs.stale(register, tmp_path)
    assert len(hits) == 4
    assert any(":1:" in h and "runbook" in h for h in hits)
    assert any(":2:" in h and "Terraform code" in h for h in hits)
    assert any(":3:" in h and "Terraform code" in h for h in hits)
    assert any(":4:" in h and "Terraform code" in h for h in hits)


def test_ignores_qualified_or_reconciled_wording_and_code_fences(tmp_path):
    arch = "architecture/reference-architectures/data/sample-platform.md"
    _write(
        tmp_path,
        arch,
        "\n".join(
            [
                "| S-REQ-005 | Operations | Candidate runbook exists (untested). SQL Server cutover runbook missing. |",
                "| S-REQ-006 | Deployment | Candidate module, example and mock tests exist. No Azure proof. |",
                "```markdown",
                "| S-REQ-005 | Operations | Runbooks missing. |",
                "```",
            ]
        ),
    )
    register = {
        "resources": [
            {
                "name": "Sample Service",
                "architecture": arch,
                "runbook": "architecture/runbooks/sample-operations.md",
                "module": "infra/terraform/modules/data/sample",
            }
        ]
    }
    assert ccs.stale(register, tmp_path) == []


def test_skips_resources_without_runbook_or_terraform(tmp_path):
    arch = "architecture/reference-architectures/data/design-only-platform.md"
    _write(
        tmp_path,
        arch,
        "| S-REQ-005 | Runbooks missing. |\n| S-REQ-006 | None exists. |\n",
    )
    register = {
        "resources": [
            {
                "name": "Design Only",
                "architecture": arch,
                "runbook": None,
                "module": None,
            }
        ]
    }
    assert ccs.stale(register, tmp_path) == []
