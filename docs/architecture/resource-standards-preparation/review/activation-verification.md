# Activation verification record

This record covers the change that installs the five resource-standard agents and the reconciled `resource-standard` workflow. Base revision: `b6adbd23674cedd4826e41069ead1a1078a5e258` (main after PR #189). It states what was run, what was not, and why.

## What was run

| Check | Command | Result |
| --- | --- | --- |
| Mocked orchestration tests (preparation pack, 19 tests) | `node --test docs/architecture/resource-standards-preparation/tests/resource-standard-workflow.test.cjs` | 19 pass, 0 fail, exit 0 |
| Same tests plus 8 regression tests, against the reconciled workflow | `node --test scripts/tests/js/resource-standard-workflow.test.cjs` | 27 pass, 0 fail, exit 0 |
| The 8 regression tests, against the unfixed candidate workflow | same file, candidate copy | 25 pass, 2 fail (tests 12 and 22), which shows they catch the defects below |
| Skill metadata, skill length and selected package pins only | `python3 scripts/check_assistant_files.py` | `assistant files: OK`, exit 0 |
| Baseline repository check before any change | `python3 scripts/check.py` | 21 of 23 checks passed; OPA tests and Terraform format skipped because `opa` and `terraform` are not installed in this sandbox |

The assistant-files check did not verify agent front matter, tool grants or role boundaries. The [follow-up review](workflow-evidence-review.md) records the separate manifest checks added after this run.

## Defects found and fixed

1. **Real generator output was never accepted as the provisional result.** The candidate required the validation output to equal the one line `architecture/standards/README.md: page is out of date`. The real script (`python3 scripts/check_resource_standards.py`, exit 1 when the index is stale) prints that line and then `resource standards: FAIL, 1 error(s)`. Every real run would have been blocked. The workflow now accepts exactly those two lines and nothing else. Extra errors, or a different count, still block.
2. **Low findings blocked completion.** The brief allows no unresolved high or medium findings. The candidate also blocked on low ones, so a run could never finish once a reviewer raised a wording point. Low findings now pass and are carried to the handover as `lowFindings`. High and medium findings, a missing reviewer, empty evidence and a reviewer that says `ok` while listing a blocker still block.

## What could not be verified in this session

The session ran in a cloud container with the Agent tool only. It has no workflow runner and does not list project agents.

- **Agent discovery.** Launching `resource-standard-validation-runner` by name returned: `Agent type 'resource-standard-validation-runner' not found. Available agents: claude, Explore, general-purpose, Plan, statusline-setup`. The existing project agents (such as `evidence-verifier`) are not listed either, so this session cannot show whether Claude Code on the owner's machine discovers the new files.
- **Workflow execution.** The `agent`, `parallel` and `args` interface was not exercised by a real runner. The tests simulate it. The candidate uses the same interface as the existing `resource-standard.js` and `reference-architecture.js`.
- **Tool permissions.** The agent files list `Bash(python3 scripts/...)`. `.claude/settings.json` allows `Bash(python scripts/:*)`, not `python3`. Whether the real runner prompts or denies for `python3` is unverified. Shared permissions were not changed.
- **Structured output** from real agents, and **independence** of separate agent runs.
- `opa` and `terraform` are not installed here, so `check.py` reports them as skipped. The workflow's registrar treats a skipped check as a failure, so registration needs a machine where they are installed.

## Steps for the owner's machine

Run these from a clean clone of this branch, in Claude Code:

1. `/agents` lists the five `resource-standard-*` agents.
2. Run the workflow with `{"resources": ["Secrets and keys (Key Vault)"], "register": false}` as a smoke test. Check the first run asks for, or is allowed, the `python3 scripts/` commands.
3. `node --test scripts/tests/js/resource-standard-workflow.test.cjs` passes.
4. Check `git status` shows changes only in the allocated `architecture/standards/<slug>.yaml`, `sources/claims/<slug>.yaml` and generated page. The agent files cannot enforce that scope, so the parent must.

Until these pass on a real runtime, treat the workflow as unverified.
