# Organisation overlay

Record your organisation's values and decisions here. Do not edit the base to
hold them.

`scripts/check_overlay.py` reads the overlay with the
[architecture model](../architecture/models/README.md) it names. It blocks on
missing values and pending decisions, and fails on unknown IDs, contradictions,
expired exceptions and settings that weaken a requirement without an approved
exception. When the overlay is valid, `--write` puts an effective design and
proposed Terraform inputs in `overlay/<your-name>/generated/`.

Nothing else reads the overlay. No Terraform configuration, workflow or policy
loads it, and nothing is deployed. You review the generated inputs and run the
plan yourself.

`overlay/synthetic` is a filled-in example with invented values. Use it to see
the shape and the generated files. Never deploy it.

Keep `peering.allow_forwarded_traffic` false. With no active exception to
HUB-STD-007, a request for true fails. With an active exception, the check
returns `BLOCKED` and generates no files. The landing zone changes both
directions for every spoke and the plan policy requires false. A recorded
exception alone leaves the generated setting false. Discard any stale
outputs after a failed or blocked check. See the
[inspection pattern](../architecture/patterns/networking/firewall-standard.md).

## Keep it private

Real regions, address plans and owner roles can be sensitive. Check that your
fork or copy is private before you add them; a fork of a public repository may
itself be public. Never record credentials, subscription or tenant identifiers,
or personal data.

## Adopt

1. In your fork, copy `overlay/example` to `overlay/<your-name>`.
2. Replace the `TBD` values in `organisation.yaml`. Leave `TBD` where nothing
   is agreed. Run `python3 scripts/check_overlay.py overlay/<your-name>` to list
   what is still missing.
3. Name a role for each decision owner.
4. For each [ADR](../architecture/standards/decisions/README.md), add an `adr_decisions` entry:
   `pending`, `accepted` or `rejected`, with the authority and evidence. Leave
   the status in the base ADR unchanged. If you reject one, say what you do
   instead.
5. Record exceptions to a requirement, resource standard or guardrail. Each needs a scope, reason,
   owner, approval evidence and review date. An exception to a `must` also
   needs a compensating control. The check fails once the review date passes.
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

After each merge, run the check on your overlay. It fails on a requirement ID
that no longer exists and blocks on a new mandatory decision. Still check by
hand:

- changed requirement wording that affects your exceptions
- new fields in `overlay/example/organisation.yaml`
