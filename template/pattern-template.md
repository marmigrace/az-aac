---
type: pattern
maturity: guidance
sources_checked: null  # the date the cited pages were last checked
review_by: '2000-01-01'  # replace: usually six months after the check
---

# <What the reader builds, in plain words>

<Maturity>, version <n>, <YYYY-MM-DD>. Owner role: <role>. <What has never been
planned, deployed or tested.>

> Delete this note. A pattern is one repeatable configuration of one service.
> The reader decides whether to use it, builds it and runs it. Aim for under
> 200 lines outside the diagram. Link to the reference architecture, resource
> standard and runbook instead of repeating them. Keep every fact that prevents
> data loss. Maturity is `guidance` (written from Microsoft guidance),
> `buildable` (Terraform, an entrypoint and automated controls exist) or
> `verified` (tested in Azure, with `verified_on` and `evidence`). None means
> production-ready. Keep the section headings: checks and links depend on them.
> Update relative links after copying.

## Use this pattern?

<What the reader gets, in two or three sentences, and the settings it fixes.
Link the Terraform component, or say none exists.>

<What the reader does not get.>

<When to use it, with the selection guide link.>

| Do not use it when | Why | Instead |
| --- | --- | --- |
| <Situation> | <What breaks> | <Alternative> |

<Main cost drivers.>

### What you supply

<Name the runnable root these inputs belong to. A module alone is not one.>

| Input | What to give | From |
| --- | --- | --- |
| <Variable> | <Allowed values and default> | <Role> |
| Deployer identity | <Permissions needed, or say they are not defined> | <Role> |
| State backend | <Backend and what needs separate state> | <Role> |

### Decide before you create it

<Every setting or action that deletes data, replaces a resource or cannot be
changed later. Write "none found" and what you checked. Never leave it out.>

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| <Choice> | <Loss, with its source> | <Check before applying> |

## Logical diagram

<Title, maturity, version and owner. Follow the
[diagram standard](../architecture/diagrams/README.md): source in
`architecture/diagrams/`, the same content inline, what is created, what is
external, trust boundaries, a legend and one sentence in words.>

## Assumptions, dependencies and constraints

<Assumptions in one sentence.>

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| <Network, DNS, identity, tool version or other service> | <Role> | <What the reader sees when it works> |

## Build it

<Say whether the steps were tested. Numbered steps, each starting with a verb,
with exact commands and "It worked if". Save the plan, check that file, apply
that file. Say which plans to reject. Include what must be done outside the
code and how to test that refused access is refused. Never include credentials,
real identifiers or private addresses.>

1. <Step. It worked if ...>

## Requirement inheritance

<Link the main resource's standard. Record every requirement ID in it exactly
once. Inherited means the code or this pattern carries it, not that it is met.
For each one, a setting, build step or operating task above or below must
deliver it, or the reason says it cannot be met. Use Not applicable with a
reason, Excepted only for a recorded exception, and Not followed only for a
`should`, with why. Cite IDs, not the wording. Link the coverage register for
guardrail controls. Someone other than the writer then checks each line and runs
`python scripts/check_pattern_standards.py --accept <this file>`.>

Inherited with no further note: <IDs that need no reason>.

| ID | Disposition | Reason |
| --- | --- | --- |
| <ID> | <Inherited, Not applicable, Excepted or Not followed> | <How, or why> |

## Run it

<Who owns what. Then the alerts and the changes that need care.>

| Alert | Signal | Note |
| --- | --- | --- |
| <Condition> | <Metric or log, with the runbook link> | <Trap to avoid> |

| Change | How to do it safely |
| --- | --- |
| <Scaling, retention, removal or other change> | <Order and approval> |

<Link the runbook for recovery and say whether it was tested.>

## Gaps and limits

<What is unverified, not designed, not checked by policy or not tested.>

## Sources

<Cite Microsoft Learn inline. Add here only the standard, ADRs or checks not
already linked, and anything that could not be verified.>
