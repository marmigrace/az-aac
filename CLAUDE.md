@AGENTS.md

# Claude Code project guidance

## Commands

Run commands from the repository root.

- `python scripts/check_links.py`
- `python scripts/check_public_safety.py`
- `python scripts/validate_docs.py`
- `python scripts/validate_requirements.py`
- `python scripts/check_recommendations.py` (`--write` regenerates the tables)
- `python scripts/check_resource_coverage.py` (`--write` regenerates `COVERAGE.md`)
- `python -m pytest -q scripts/tests infra/policy-as-code`
- `opa test infra/policy-as-code/opa`
- `python scripts/validate_adrs.py`
- `python scripts/check_domain_coverage.py`
- `python scripts/check_guardrail_coverage.py`
- `terraform fmt -check -recursive infra/terraform`
- `terraform validate` from each Terraform root module or environment
- `tflint` in the relevant Terraform directory
- `checkov -d infra/terraform`
- `conftest test infra/terraform -p infra/policy-as-code/opa`

Do not treat a command listed here as available until its implementation or
tool dependency is present.

## Subagent delegation

- Use `architecture-delivery-coordinator` for scoped coordination across
  architecture, implementation, and independent review.
- Delegate architecture artefacts and YAML registers to `solution-architect`.
- Delegate Terraform and policy-as-code implementation to
  `terraform-engineer`.
- Use `security-policy-reviewer` for read-only policy and configuration audits.
- Use `evidence-verifier` to verify Azure claims against Microsoft Learn.
- Use `design-reviewer` for a read-only challenge of a design artefact.
- Keep scopes bounded; do not ask one agent to edit another agent's artefacts.
