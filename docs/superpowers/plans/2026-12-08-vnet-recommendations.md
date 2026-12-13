# VNet Recommendation Register Implementation Plan

**Historical snapshot (8 December 2026, superseded):** Microsoft recommendations were instead integrated into `architecture/standards/<slug>.yaml` and validated by `scripts/check_resource_standards.py`. The `architecture/recommendations/` and `scripts/check_recommendations.py` paths below do not exist.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** One row for every Microsoft recommendation for Virtual Network, saying what this repository does about it.

**Architecture:** A YAML register is the source. `scripts/check_recommendations.py` validates it and generates the Markdown table; CI fails if the table differs.

**Tech Stack:** Python 3.12, PyYAML, jsonschema, pytest.

**Spec:** [Microsoft recommendations as the anchor](../specs/2026-12-08-microsoft-anchor-design.md)

## Global Constraints

- IDs `VNET-MS-001` onwards, stable and never reused.
- `answer` is `in-code`, `you-do-it` or `not-covered`.
- `evidence` required unless `not-covered`; `note` required for `not-covered`.
- Summaries are one line in our words, not copied Microsoft text.
- No organisation's rules or names.

## Review Focus

- An evidence path that does not exist: error.
- A table edited by hand: error.
- A requirement ID that is not in the register: error.
- A repeated recommendation ID: error.
- A recommendation never copied from the guide: no test can catch it; count rows against the source page (54 on 2026-12-08).

### Task 1: Validator and generator

**Files:** Create `scripts/check_recommendations.py`, `schemas/recommendations.schema.json`, `scripts/tests/test_recommendations.py`; modify `schemas/doc-frontmatter.schema.json`, `scripts/validate_docs.py`, `.github/workflows/validate.yml`, `CLAUDE.md`.

**Interfaces:**

- `row_errors(register: dict, known: set[str], root: Path) -> list[str]`
- `render(register: dict, known: set[str]) -> str`
- `main()`; `--write` regenerates the tables.

- [ ] Write failing tests for each Review Focus line and for the "own choice" list; run, expect import failure.
- [ ] Implement; run `python -m pytest -q scripts/tests`, expect pass.
- [ ] Add the check to CI and the command list; commit.

### Task 2: VNet register

**Files:** Create `architecture/recommendations/vnet.yaml`, `vnet.md` (generated), `README.md`; modify `architecture/standards/all-resources/GR-003-mandatory-finops-tags.md` to say its tag keys are an example.

- [ ] Write 54 rows from the service guide; mark `in-code` only where code or a check in this repository does it.
- [ ] Run `python scripts/check_recommendations.py --write`, then without `--write`; expect OK.
- [ ] Run all validators; commit.
