---
type: runbook
maturity: guidance
sources_checked: null  # the date the cited pages were last checked
review_by: '2000-01-01'  # replace: usually six months after the check
---

# <Service> operations and recovery

> Template: write for someone doing this under pressure. Number the steps, start
> each with a verb, and say how to tell it worked. Mark every untested step
> untested. Targets, thresholds and approvals are the adopting organisation's.

## Scope

<What this covers, what it does not, and which component manages which setting.
Say whether any step has been tested, when and where.>

## Data loss and one-way choices

<Steps here that delete data, replace a resource or cannot be reversed. Say who
approves each. Write "none found" with what you checked.>

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| <Role> | <Actions> | <Decisions> |

## Prerequisites

<Access, tools, logs and inputs needed before an incident, and how to check each
one now.>

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| <What a person notices> | <Metric or log, with its source, or "no verified signal"> | <Section> |

## <Incident or task>

When to use this: <observable condition>.

1. <Verb> <what>. Expected: <how to tell it worked>. If not: <next action>.

## Rollback

<How to undo each change, or say it cannot be undone.>

## Not covered

<Failures with no procedure, and who owns writing it.>

## Evidence to keep

<What to record after using this runbook.>
