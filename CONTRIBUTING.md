# Contributing

Read [AGENTS.md](AGENTS.md) first. It sets the writing, evidence and
engineering rules.

## Before you open a pull request

1. Make one small, reviewable change.
2. Keep it public-safe and usable by any organisation using Azure.
3. Cite Microsoft Learn for product claims. Mark what you could not verify.
4. Update the linked files together: requirement register, pattern
   inheritance, guardrail coverage and runbook.
5. Run the checks:

   ```sh
   pip install -r scripts/requirements.txt
   python scripts/check_links.py
   python scripts/check_public_safety.py
   python scripts/validate_docs.py
   python scripts/validate_adrs.py
   python scripts/validate_requirements.py
   python scripts/check_domain_coverage.py
   python scripts/check_guardrail_coverage.py
   python -m pytest -q scripts/tests infra/policy-as-code
   ```

   Infrastructure changes also need `terraform fmt`, `validate` and `test`, and
   `opa test infra/policy-as-code/opa`.

Say in the pull request what you tested and what you did not. Do not deploy to
Azure as part of a contribution without the account owner's approval.
