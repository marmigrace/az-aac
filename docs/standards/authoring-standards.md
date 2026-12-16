# Authoring standards

How this repository writes READMEs, diagrams, skills, agents and automation,
and what it aligns to. People and assistants follow this page.
[AGENTS.md](../../AGENTS.md) holds the content and engineering rules.

## What we align to

| Topic | Standard |
| --- | --- |
| Azure content | [Microsoft Learn](https://learn.microsoft.com/azure/) and the [Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/) |
| Writing style | [Microsoft Writing Style Guide](https://learn.microsoft.com/style-guide/welcome) ([MicrosoftDocs/microsoft-style-guide](https://github.com/MicrosoftDocs/microsoft-style-guide)) and [Vale Microsoft ruleset](https://github.com/errata-ai/Microsoft) |
| Documentation structure and art | [Microsoft Learn Contributor Guide](https://learn.microsoft.com/contribute) ([MicrosoftDocs/Contribute](https://github.com/MicrosoftDocs/Contribute)), [Azure Architecture Center](https://github.com/MicrosoftDocs/architecture-center) and [Style Guide: Art](https://learn.microsoft.com/style-guide/art) |
| Shared assistant instructions | [AGENTS.md](https://agents.md/) |
| Skills | [Agent Skills specification](https://agentskills.io/specification), [Claude Code skills](https://code.claude.com/docs/en/skills) |
| Claude Code agents and memory | [Subagents](https://code.claude.com/docs/en/sub-agents), [memory](https://code.claude.com/docs/en/memory) |
| Copilot agents and instructions | [Custom agents](https://docs.github.com/en/copilot/reference/custom-agents-configuration), [repository instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) |
| Copilot prompt files | [Prompt files](https://code.visualstudio.com/docs/copilot/customization/prompt-files) |
| README | [standard-readme](https://github.com/RichardLitt/standard-readme/blob/main/spec.md) |
| Diagrams | [Diagram standard](../../architecture/diagrams/README.md) |

External pages were read on 2026-12-08. Check them again before changing a rule
that depends on them.

## Where each rule lives

State a rule once and link to it.

| File | Holds |
| --- | --- |
| `AGENTS.md` | Rules for every assistant and person |
| `CLAUDE.md` | Claude Code commands and delegation; imports `AGENTS.md` |
| `.github/copilot-instructions.md` | Short always-on Copilot baseline |
| `.github/instructions/` | Copilot rules for particular paths |
| `.claude/skills/`, `.claude/agents/` | Claude Code procedures and roles |
| `.github/skills/`, `.github/agents/` | Copilot procedures and roles |

## Markdown or YAML

Ask who reads it first.

| Use | When | Examples |
| --- | --- | --- |
| Markdown | A person reads it to understand or decide: explanation, trade-offs, steps, diagrams | Reference architectures, patterns, ADRs, runbooks |
| YAML | A script, check or workflow reads it, or it is a list of entries with the same fields | Registers, requirements, coverage, facts files |
| Both | A person browses a YAML register. Generate the Markdown from the YAML and check it matches | `COVERAGE.md` from `architecture/resource-coverage.yaml` |

- Keep each fact in one file. Never maintain the same list by hand in both.
- Give every YAML register a JSON Schema in `schemas/` and a check.
- Put only a few machine-read fields, such as type, maturity and dates, in
  Markdown front matter.

## README

Follow the [README rules](../../.github/skills/readme-and-diagrams/references/standard-readme.md).
`scripts/check_readme.py` checks the section order of the root `README.md`.

## Diagrams

- [Mermaid rules](../../.github/skills/readme-and-diagrams/references/mermaid.md)
- [draw.io rules](../../.github/skills/readme-and-diagrams/references/drawio.md)
- [Branding](branding.md): the Ink & Signal brand and the chart rules

## Skills

- One folder per skill. `name` matches the folder: lowercase letters, numbers
  and hyphens, at most 64 characters.
- `description` says when to use the skill, preferably starting "Use when",
  and is at most 1,024 characters. Do not summarise the steps there.
- Keep `SKILL.md` under 500 lines. Put reference material, templates and
  scripts in subfolders and link to them.
- A skill is a repeatable procedure. A rule that always applies belongs in
  `AGENTS.md`.

## Agents

- One role per agent, with a `description` that says when to delegate to it.
- Grant only the tools the role needs. A reviewer gets no edit tool.
- Claude Code agents need `name` and `description`. Copilot agents need
  `description`; this repository also requires `tools`.
- Say what the agent must not edit.

## Prompt files

Prefer a skill for new reusable workflows. VS Code documentation says prompt
files run only in a deprecated session type due for removal in February 2027.

## Automation

- Confirm a package or action exists, and who publishes it, before adding it.
- Pin actions to a commit SHA and `npx` packages to an exact version.
- Give workflows the least permissions they need.
- Record a review from your phone with the [accept-review workflow](record-a-review-from-your-phone.md).

## Lessons already learned

| What went wrong | Rule |
| --- | --- |
| A requested linter package was not published on npm, so `npx --yes` would have run whatever was later published under that name | Check the package first; pin the version |
| `markdownlint-cli2 --fix` deleted the URLs behind citations | Read the diff of every automatic fix |
| Source lists written as `- [KEY]: text` were read as link definitions | Write `- KEY: text`, with no square brackets |
| Documents written from a fact sheet had errors a source check found | Check against the sources before setting `sources_checked` |
| Designs left out actions that destroy data or cannot be undone, such as deleting a server with its backups | State data loss, irreversible choices and forced replacement before the design detail, in documents, runbooks and module READMEs |
| Retirements and changed defaults were missed | Check each cited service for retirements at every source review |
| A document said no check existed, or a pattern was only planned, after both had been built | When code or controls change, update the documents that describe them in the same change |
| Policy controls passed their own tests but could be bypassed | Add a failing test for the bypass before fixing it; record what stays uncovered in the coverage register |
| Documented validation commands passed without checking anything | Prove a command fails on a bad input before documenting it |
| Templates had no front matter, so a copy failed the check, and a template's wording spread into every guide | Test that a copy of each template passes. Read a template as a reader before copying it |
| A writer worked from a partial review report | Confirm a handed-over report contains its findings before acting on it |
| A standard's requirement could be reworded and its patterns still passed | The pattern check records the wording each pattern was reviewed against |
| A workflow recorded a review before knowing that its findings were fixed | Record a review as the last step, only when it passed |
| A workflow told an agent with no shell to run scripts | Give a step that runs commands to an agent that has a shell |
| A module's only test for a setting checked that a wrong value was rejected, so removing the setting left every test green | Each setting a module makes needs a named test that reads the planned value, not only a must-fail test |

When a mistake recurs or is caught in review, add a row here and, where
possible, a check.

## What is checked automatically

| Check | Covers |
| --- | --- |
| `scripts/check_assistant_files.py` | Skill name, description and length; pinned `npx` in workflows and skills |
| `scripts/check_names.py` | Names in the Azure test kits and workflows follow the naming convention |
| `scripts/check_stale_proof.py` | Warns when a standard, module or Azure test kit changed after the row's Azure proof date |
| `scripts/check_candidate_staleness.py` | Warns when a reference architecture says runbooks or Terraform implementation are missing even though `architecture/resource-coverage.yaml` records them (pass `--strict` to fail) |
| `scripts/check_readme.py` | Root README section order |
| `scripts/check_plain_writing.py` | No new semicolons or em dashes in prose |
| `scripts/check_pattern_standards.py` | Every requirement recorded, and reviewed again when its wording changes |
| `scripts/check_traceability.py` | Each requirement a module sets has a test named after it that checks the planned resource. Every other requirement is cited in the runbook or the pattern steps. Cited IDs exist, no ID disappears, and a reworded requirement flags its module and runbook. A requirement proved only by must-fail runs is flagged. Where the module cannot expose a setting, a requirement-named test in a Python file listed in `proven_by` counts |
| `scripts/check_as_built.py` | After a deployment, reads each resource back from Azure and records a pass or fail per requirement, with no Azure IDs. Run by hand, not in CI |
| `scripts/tests/test_templates.py` | Template front matter, headings and one-way choice sections |
| `actionlint` in `.github/workflows/validate.yml` | Workflow syntax, expressions and which contexts each key may read |
| `.github/workflows/docs-lint.yml` | Markdown lint, diagrams, offline links |
| `.github/workflows/scorecard.yml` | OpenSSF Scorecard of this repository's security practices, weekly and on each push to `main`. Results go to code scanning and are published to the Scorecard API with OIDC, so it needs no secret. The score is a prompt for review, not a gate |

Agent front matter, tool grants and action pinning are checked in review only.
