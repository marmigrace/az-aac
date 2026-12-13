# Intake draft: prepare the resource standards delivery programme

Suggested title: Prepare the resource standards execution plan and specialist assurance agents

Suggested size: `size:m`. Use the repository's existing intake procedure and labels. This is a preparation issue, not an authorisation to deliver the subsequent 20 batches.

## Goal

Prepare a reviewable, factual, repeatable delivery programme for all 74 AZ-AAC resource register entries, reusing the existing version 2 schema, authoring skill and resource-standard workflow. Correct orchestration completion gaps before authoring new standards.

## Done when

- [ ] The plan assigns every current registered entry exactly once across resource batches and defines a separate final assurance batch.
- [ ] Existing authoring and evidence agents are reused, with dedicated standards-author, domain-reviewer, implementation-reviewer, validation-runner and registrar definitions prepared.
- [ ] The candidate workflow separates source research, authoring, independent fact/domain/security/engineering review, repair, verification and serial registration.
- [ ] Missing reviewer responses, unsupported evidence, failed commands, incomplete registration and unapproved no-standard outcomes fail closed in mocked orchestration tests.
- [ ] A real Claude Code pilot and existing repository checks are separately recorded before scaling the programme. No source approval, deployment or independent acceptance is fabricated.
- [ ] Owner reviews the change and merges the preparation PR.

## Depends on

Existing resource coverage register, version 2 schema/template, generation and claim-check scripts, and existing coordinator and evidence-verifier roles. Account for the still-open final architecture assurance gaps in each selected service's review. No live Azure access is needed for preparation.

## Touches

- `docs/architecture/resource-standards-delivery-plan.md`
- Five new role definitions under `.claude/agents/`
- Candidate change to `.claude/workflows/resource-standard.js`
- Mocked workflow tests, to be placed in the approved test location after checking repository conventions

## Decisions needed

Accept the 20-batch sequence, pilot scope, proposed quality threshold, fail-closed orchestration and treatment of composite/retiring/non-kit entries. Confirm any required new test location and the runtime support for the candidate workflow during pilot validation.

## Not in scope

New resource standards, actual standards migrations, Terraform or policy implementation, schema or guardrail changes, deployment, live Azure testing, source approval, CI/deploy workflows, repository settings, billing, independent acceptance or automatic merge. Future sets need their own reviewed intake or bundle.

<!-- raised-by: intake -->
