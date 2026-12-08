# Authoring standards

How this repository writes READMEs, diagrams, skills, agents and automation,
and what it aligns to. People and assistants follow this page.
[AGENTS.md](../../AGENTS.md) holds the content and engineering rules.

## What we align to

| Topic | Standard |
| --- | --- |
| Azure content | [Microsoft Learn](https://learn.microsoft.com/azure/) and the [Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/) |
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

## README

Follow the [README rules](../../.github/skills/readme-and-diagrams/references/standard-readme.md).
`scripts/check_readme.py` checks the section order of the root `README.md`.

## Diagrams

- [Mermaid rules](../../.github/skills/readme-and-diagrams/references/mermaid.md)
- [draw.io rules](../../.github/skills/readme-and-diagrams/references/drawio.md)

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

## Lessons already learned

| What went wrong | Rule |
| --- | --- |
| A requested linter package was not published on npm, so `npx --yes` would have run whatever was later published under that name | Check the package first; pin the version |
| `markdownlint-cli2 --fix` deleted the URLs behind citations | Read the diff of every automatic fix |
| Source lists written as `- [KEY]: text` were read as link definitions | Write `- [KEY] — text` |
| Documents written from a fact sheet had errors a source check found | Check against the sources before setting `sources_checked` |

When a mistake recurs or is caught in review, add a row here and, where
possible, a check.

## What is checked automatically

| Check | Covers |
| --- | --- |
| `scripts/check_assistant_files.py` | Skill name, description and length; pinned `npx` in workflows and skills |
| `scripts/check_readme.py` | Root README section order |
| `.github/workflows/docs-lint.yml` | Markdown lint, diagrams, offline links |

Agent front matter, tool grants and action pinning are checked in review only.
