# Organisation overlay

Record your organisation's values and decisions here. Do not edit the base to
hold them.

**No tooling reads the overlay yet.** No script, validator, Terraform
configuration or policy loads it. Recording a value, decision, exception or
requirement here changes nothing in code or in Azure. You must pass values to
your deployments and apply decisions yourself.

## Keep it private

Real regions, address plans and owner roles can be sensitive. Check that your
fork or copy is private before you add them; a fork of a public repository may
itself be public. Never record credentials, subscription or tenant identifiers,
or personal data.

## Adopt

1. In your fork, copy `overlay/example` to `overlay/<your-name>`.
2. Replace the `TBD` values in `organisation.yaml`. Leave `TBD` where nothing
   is agreed.
3. Name a role for each decision owner.
4. For each [ADR](../architecture/standards/decisions/README.md), add an `adr_decisions` entry:
   `pending`, `accepted` or `rejected`, with the authority and evidence. Leave
   the status in the base ADR unchanged. If you reject one, say what you do
   instead.
5. Record exceptions to a requirement, resource standard or guardrail. Each needs a scope, reason,
   owner, approval evidence and review date.
6. Add your own requirements with your own prefix, such as `ORG-REQ-001`. Do
   not reuse base identifiers.

## Pull upstream updates

Keep your changes inside `overlay/<your-name>/`. The base does not write there,
so merges should not conflict. Conflicts can still occur if you edit base files.

```sh
git remote add upstream <base-repository-url>   # once
git fetch upstream
git merge upstream/main
```

After each merge, check by hand, because no tooling does:

- new or changed ADRs that need a decision;
- changed requirements or guardrails that affect your exceptions;
- new fields in `overlay/example/organisation.yaml`.
