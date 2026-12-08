---
name: sync-docs
description: Audit and sync documentation and diagrams against recent code changes.
agent: docs-architect
argument-hint: "[base branch, default main]"
---

# Sync documentation

Compare the current branch with the base branch (default `main`). List the
documents and diagrams the changes affect, update them using the
[readme-and-diagrams skill](../skills/readme-and-diagrams/SKILL.md), run its
checks and report what changed and what you could not verify.
