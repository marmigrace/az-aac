@AGENTS.md

# Claude Code project guidance

## Commands

Run commands from the repository root.

- `python scripts/check.py` runs the offline checks below in one command, as
  CI does, and reports any it skips because a tool is missing.
- `python scripts/check_links.py`
- `python scripts/check_public_safety.py`
- `python scripts/validate_docs.py`
- `python scripts/check_resource_standards.py` (`--write` regenerates the
  standard pages)
- `python scripts/check_pattern_standards.py` (`--accept <pattern.md>` after
  reading the pattern against its standard)
- `python scripts/check_traceability.py` (`--accept <module path or runbook>` after
  someone other than the author reviews it against its standard)
- `python scripts/check_as_built.py <service> --terraform-dir <dir>` (after a
  test deployment, read-only, uses your Azure CLI sign-in)
- `actionlint -shellcheck= -pyflakes= .github/workflows/*.yml`
- `npx --yes markdownlint-cli2@0.24.1 "**/*.md" "!.claude/**" "!node_modules/**" "!.venv/**"`
  (CI's version may report slightly differently)
- `python scripts/check_names.py` (names in Azure test kits and workflows)
- `python scripts/check_no_terragrunt.py` (Terraform is the only orchestration tool)
- `python scripts/check_backend.py` (container registry example: `--pre-init` before
  `terraform init`, no argument before `plan`; needs the `ACR_BACKEND_*` variables)
- `python scripts/pending_reviews.py` (`--write` rewrites the Accept review
  workflow's list of items awaiting a review, `--check` only warns when it lags)
- `python scripts/check_overlay.py overlay/<name>` (`--write` regenerates
  `overlay/<name>/generated/`, `--check` fails when it is stale; exit 2 means
  BLOCKED)
- `python scripts/release_manifest.py architecture/releases/<id>.yaml` (`--write`
  regenerates the manifest and test matrix, `--check` fails when they are stale)
- `python scripts/check_stale_not_tested.py` (documents that still say nothing
  was deployed when the register row has an Azure PASS)
- `python scripts/check_stale_proof.py` (warns when a standard, module or
  kit changed after its Azure proof date, needs git history)
- `python scripts/check_plain_writing.py` (`--write` lowers the baseline)
- `python scripts/check_resource_coverage.py` (`--write` regenerates `COVERAGE.md`)
- `python scripts/check_pattern_catalogue.py` (`--write` regenerates the
  pattern catalogue page and `--next` prints the next patterns to write)
- `python scripts/check_resource_standards.py` (`--write` regenerates the
  standard pages)
- `python scripts/check_claims.py <document.md>` (needs the network)
- `python -m pytest -q scripts/tests infra/policy-as-code`
- `opa test infra/policy-as-code/opa`
- `python scripts/validate_adrs.py`
- `python scripts/check_guardrail_coverage.py`
- `terraform fmt -check -recursive infra/terraform`
- `terraform validate` from each Terraform root module or environment
- `tflint` in the relevant Terraform directory
- Guardrail controls, on a plan (`terraform show -json <plan-file> > plan.json`):
  - `checkov -f plan.json --framework terraform_plan
    --external-checks-dir infra/policy-as-code/checkov/aks/checks
    --external-checks-dir infra/policy-as-code/checkov/postgresql/checks
    --external-checks-dir infra/policy-as-code/checkov/event-hubs/checks
    --external-checks-dir infra/policy-as-code/checkov/acr
    --external-checks-dir infra/policy-as-code/checkov/vnet/checks
    --external-checks-dir infra/policy-as-code/checkov/key-vault/checks
    --check 'CKV_AAC_*' --skip-download`
  - `opa eval --input plan.json --data infra/policy-as-code/opa --fail-defined
    'data[_].guardrails.deny[_]'`
  - Both pass a plan that has no matching resource, so confirm the expected
    resources are in the plan.

Do not treat a command listed here as available until its implementation or
tool dependency is present.

## Writing patterns and reference architectures

Use the `reference-architecture` workflow, which handles both. For patterns:

1. `.venv/bin/python scripts/check_pattern_catalogue.py --next` prints the
   workflow's `args`, at most four documents.
2. Run the workflow with those `args`, one pattern run at a time.
3. Do not call a run done unless it returns `COMPLETE`. Report `stillOpen`,
   `failedChecks` and `unresolved` to a person.
4. Commit the listed documents, facts files, diagrams, registers and generated
   pages, `scripts/requirements_reviewed.json` and
   `scripts/check_pattern_standards.py` if its pending list changed. A person approves
   sources and merges.

## Subagent delegation

- Use `architecture-delivery-coordinator` for scoped coordination across
  architecture, implementation and independent review.
- Delegate architecture artefacts and YAML registers to `solution-architect`.
- Delegate Terraform and policy-as-code implementation to
  `terraform-engineer`.
- Use `security-policy-reviewer` for read-only policy and configuration audits.
- Use `evidence-verifier` to verify Azure claims against Microsoft Learn.
- Use `design-reviewer` for a read-only challenge of a design artefact.
- Keep scopes bounded. Do not ask one agent to edit another agent's artefacts.
