# Project-wide guidance

## Start here

Read [Start here](https://marmigrace.github.io/engineering-standards/start-here/) before you change anything. In short:

1. No work starts without an open issue raised through intake (the `intake` skill, or the [intake steps](https://marmigrace.github.io/engineering-standards/delivery/linked-issues/#raising-issues-through-intake)). Related issues share a `bundle:<name>` label.
2. Work one ready issue at a time. Take a `status:ready` issue with the `work-an-issue` skill or claim it by hand, then branch from the default branch.
3. Follow [naming](https://marmigrace.github.io/engineering-standards/delivery/naming-and-versioning/) and the [language profiles](https://marmigrace.github.io/engineering-standards/delivery/language-profiles/) for Python, TypeScript and JavaScript, Bash and Terraform.
4. Check before you push. Run `python3 scripts/check.py`. CI runs the baseline check on every pull request.
5. Open a draft PR into the default branch, fill in the template and add one `Closes #n` line per issue. Never merge your own PR.
6. The private [engineering guide](https://github.com/marmigrace/engineering-guide) adds or tightens rules on top of the public standard. Read it after the public standard. The `intake` and `work-an-issue` skills come from the public [`core` skill group](https://marmigrace.github.io/engineering-standards/ai/shared-skills/), not from the guide.
7. Skills. The shared [skill groups](https://marmigrace.github.io/engineering-standards/ai/shared-skills/) for this repository's type are turned on in `.claude/settings.json`. Install them once per clone.

## Project facts

- Repository type and level: Infrastructure as code, level 1 (Standard shell). See [repository structure](https://marmigrace.github.io/engineering-standards/delivery/repository-structure/).

## Commands

- Setup: none beyond Terraform and Python 3
- Check: `python3 scripts/check.py` (everything that runs offline; CI adds the baseline check)
- Test: `python3 -m pytest -q`

## Do not touch without approval

Ask a person before changing these, even when the issue seems to need it:

- CI and deploy workflows (`.github/workflows/`)
- Deployed infrastructure (`infra/`)
- Licence files
- Pinned skill copies (`skills-lock.json`)
- Authentication, authorisation, cryptography, identity and network policy, wherever they appear
- Generated or vendored files

Add no new third-party dependency without approval.

## Purpose and boundaries

This repository provides public-safe Azure architecture guidance and Terraform
examples. Keep all examples generic: never add credentials, subscription or
tenant identifiers, private endpoints or addresses, employer-specific names or
internal project codes.

Use Terraform for infrastructure. Prefer an
[Azure Verified Module](https://azure.github.io/Azure-Verified-Modules/) where
one fits, pinned to an exact version, with the provider that module requires
(often `azapi`). Use `azurerm` for resources written in this repository. A
policy check must match the resource types the module creates. Keep Terraform modules flat beneath `infra/terraform/modules/<domain>/<service>/`. Modules
must not call sibling modules. Compose across domains only in
`infra/terraform/environments/reference-landing-zone/`.

Treat architecture guardrails as a complete lifecycle: each
`architecture/standards/all-resources/GR-xxx.md` must have a matching Checkov check, OPA policy, `*_test.rego` unit tests and Azure Policy definition. Keep their identifiers and intent aligned.

## Organisation neutral

Write for any organisation using Azure. Use generic roles, not team, board or
product names from one organisation. Region, naming, tag values, targets,
approvals and risk acceptance are inputs the adopting organisation supplies.
Mark them as such instead of choosing them.

## Language and documentation

- Write plain Australian English for the intended audience, with clear headings and direct language. Explain necessary jargon and avoid filler.
- Follow applicable Microsoft guidance across Azure architecture, ADRs, patterns, infrastructure, controls, operations and validation. Base community defaults on that guidance. Where guidance is
  unavailable, conflicting or cannot be verified, record the gap and do not
  present a recommendation as a Microsoft requirement. Document justified
  deviations and their trade-offs.
- Prefer primary Microsoft Learn documentation for Azure product claims. Link
  directly to the relevant source and check that it supports the claim.
  Distinguish verified behaviour from design recommendations. Mark claims
  unverified when their sources cannot be checked.
- Ground product claims in the [source register](sources/README.md): reuse a
  registered page where one fits, and add any new page as a candidate. Only a
  person approves a source.
- Do not invent references, requirements, decisions, approvals or evidence.
- State assumptions, limitations and operational responsibilities. Do not
  imply an example is production-ready without documenting what operators must
  configure and verify.
- Use Markdown for human guidance, YAML for registers, JSON Schema for
  validation contracts and Terraform for infrastructure definitions.

## Authoring standards

Before writing or changing any document, follow the
[plain-writing skill](.claude/skills/plain-writing/SKILL.md). State data loss
and one-way choices before design detail. Start from the document's template.
Someone other than the writer reviews it.

Before writing or changing a README, diagram, skill, agent, prompt, instruction
file or workflow, read
[docs/standards/authoring-standards.md](docs/standards/authoring-standards.md).

## Engineering practices

- Make small, reviewable changes that follow existing repository conventions.
- Reuse existing guidance or implementation before adding new tools, dependencies or abstractions.
- Validate changes with the narrowest relevant repository check. Do not claim a
  check passed unless it was run successfully.
- Keep secrets, state files, local settings, generated output and environment-
  specific values out of version control.
- Do not silently weaken a guardrail or convert a validation failure into a
  success-shaped result. Explain any unavoidable gap.
- Keep improving. When a skill, agent, workflow or script causes rework, waste
  or a missed defect, fix it and test the fix. Prefer a script to a model
  judging the same thing twice. Propose large or costly changes first, with
  their value and cost.

## Role boundaries

- The solution architect owns architecture documents, ADRs and YAML registers.
- The Terraform engineer owns Terraform and policy-as-code implementation.
- The security policy reviewer is read-only and reports findings and does not
  modify files.
- The evidence verifier checks Azure product claims against primary Microsoft
  Learn sources and reports citations and uncertainty.
- Keep each task within its assigned area. Coordinate cross-area changes through
  the repository owner rather than editing another role's artefacts.

## Skills

The skills in `.claude/skills/` and `.github/skills/` are written here, because they read this repository's own scripts and registers. Change them here. Skills shared with other repositories come from the shared skill groups in `.claude/settings.json`.

External Azure skills are upstream candidate guidance, not approved source facts or deployment instructions. Use the [offline Event Hubs pilot procedure](docs/architecture/external-azure-skills-pilot.md). Keep existing requirements, source review and approval gates in force. Do not enable vendor scripts or live tools through this pilot.

## Review what you built before you hand it over

For every result you build (code, scripts, documents, plans, pull requests, agent output):

1. Review everything you just built.
2. Find what can be removed: unused code, duplicate logic, needless complexity.
3. Give a ranked list of cuts. For each, say what it saves and what could break.
4. Wait for approval. Then make the changes without breaking anything that works, and run the checks again.

A short chat answer does not need it. When you delegate, put these steps in the agent brief and review what it hands back.
