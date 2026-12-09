# Contributing

Read [AGENTS.md](AGENTS.md) first. It sets the writing, evidence and
engineering rules.

## Before you open a pull request

1. Make one small, reviewable change.
2. Keep it public-safe and usable by any organisation using Azure.
3. Cite Microsoft Learn for product claims. Mark what you could not verify.
4. Update the linked files together: resource standard, pattern requirement
   inheritance, guardrail coverage and runbook.
5. Run the checks:

   ```sh
   pip install -r scripts/requirements.txt
   python scripts/check.py
   ```

   This is the command CI runs. It reports a check as skipped when its tool,
   such as `opa` or `terraform`, is not installed. Infrastructure changes also
   need `terraform validate` and `terraform test`.

Say in the pull request what you tested and what you did not. Do not deploy to
Azure as part of a contribution without the account owner's approval.
