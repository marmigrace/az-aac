import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_no_terragrunt as check  # noqa: E402


def test_clean_text_has_no_hits():
    assert check.hits("Terraform root, no other tool.\n") == []


def test_the_word_is_found_in_any_case_with_its_line_number():
    assert check.hits("a\nUse Terragrunt here\nTERRAGRUNT\n") == [2, 3]


def test_the_word_is_found_inside_a_longer_name():
    assert check.hits("terragrunt.hcl\n") == [1]


def test_only_the_named_folders_are_in_scope():
    assert check.in_scope("architecture/patterns/x.md")
    assert check.in_scope("template/t.md")
    assert check.in_scope(".claude/skills/x/SKILL.md")
    assert check.in_scope("infra/terraform/x.tf")
    assert check.in_scope(".github/workflows/validate.yml")
    assert not check.in_scope("docs/standards/terraform-orchestration.md")
    assert not check.in_scope("scripts/check_no_terragrunt.py")


def test_the_repository_is_clean():
    assert check.errors() == []
