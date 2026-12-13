# AZ-AAC resource standards preparation pack

Candidate changes for review. Baseline inspected: `marmigrace/az-aac` main at `e8b24597c974d216d879eb4db74388e7e02356df` on 12 December 2026. The package is staged in PR #189 for review. It is not activated or approved.

## Contents

- `docs/architecture/resource-standards-delivery-plan.md`: 20 batches, ten delivery sets, exact resource names, role matrix, evidence protocol, gates, rubric and definition of done.
- `.claude/agents/`: five new scoped agent definitions, designed to reuse the existing coordinator, evidence verifier, security-policy reviewer and design reviewer.
- `.claude/workflows/resource-standard.js`: candidate replacement for the existing workflow. It uses the existing agent and parallel interfaces and adds explicit failure gates. Review its diff before replacing the tracked file.
- `tests/resource-standard-workflow.test.cjs`: standalone Node.js test harness with simulated agent replies. No dependency installation needed. These tests do not launch Claude, check Azure product facts or access infrastructure.
- `review/intake-draft.md`: draft intake issue for owner approval. Not an issue already raised.
- `review/claude-pilot-prompt.md`: handoff for the first real runtime validation and RS-01 pilot.
- `review/mock-test-results.txt`: captured local mocked workflow tests.
- `review/rs-01-preflight.md`: readiness check, scope inventory and targeted source findings for the foundation pilot.

## Validation performed

The plan has 74 unique exact names across RS-01 to RS-19. The sorted inventory's FNV-1a checksum matched the resource register fetched at the baseline revision (`8800de11`), alongside the matching entry count. RS-20 is final assurance, not an additional resource. The five new agent names and front-matter fields were checked. Nineteen standalone Node.js mocked control-flow tests passed and were rerun during RS-01 preflight, covering success, invalid input, missing evidence and reviewer results, repair, provisional registration, incorrect or incomplete command outcomes and blocked sibling registration.

Run the mock harness from the pack directory:

```sh
node --test tests/resource-standard-workflow.test.cjs
```

## Review and adoption

Use the draft issue and the repository intake process first. Review any changes since the pinned main revision. Copy only the approved repository files under `.claude/` and `docs/architecture/`; the package README, review folder and standalone harness are review material. Place the harness in an approved repository test location if adopting it as a tracked test. The existing CI does not run this standalone harness automatically. Do not overwrite the existing workflow without reviewing its diff. Do not change CI/deploy workflows, permissions settings, schemas or guardrails to adopt the pack.

The candidate uses the existing workflow's structured agent interface. The installed Claude Code runtime was not available here, so agent discovery, permission matching, actual independent execution and workflow compatibility still require the real pilot. Repository-wide checks have not been run for these candidate files. No Microsoft product standard, Azure deployment, source approval, independent reviewer acceptance or production verification has been performed by this pack. The mocked tests check decision logic, not the truth of an agent's reported evidence. The parent must inspect real command logs and source evidence and retain owner acceptance as a separate gate.
