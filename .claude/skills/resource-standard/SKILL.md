---
name: resource-standard
description: Use when writing, changing or checking a resource standard under architecture/standards/, or when someone asks what a provisioned Azure resource must have.
---

# Resource standard

A standard answers one question: **if you provision this resource, what must it
have?** Copy [the template](../../../template/resource-standard-template.yaml).
Its comments define every field. Follow [plain-writing](../plain-writing/SKILL.md).

To write or re-check several, run the `resource-standard` workflow with
`{"resources": ["<name from resource-coverage.yaml>"]}`.

## Read these first, in order

1. The Azure Well-Architected Framework service guide for the resource. If
   there is none, set `service_guide: false` and say so.
2. The service's security, reliability and best practice pages on Microsoft
   Learn, including its security baseline.
3. Here: the resource's reference architecture, pattern, Terraform module,
   decision records and [guardrails](../../../architecture/standards/all-resources/coverage.yaml).

## Choose the musts

- A must is a minimum for **every** production instance. If it depends on the
  workload (size, tier by need, partition count), it is advice, not a must.
- Go through each theme and either write a line or know why not: network
  access, identity, TLS, keys, logging, alerts, delete protection, backup and
  recovery, zones, supported versions, threat protection (Microsoft Defender
  is a must where a plan exists for the resource), tags.
- Never write that Microsoft requires what it only recommends. Label this
  repository's own choice in the line or its `unless`.
- A line our checks would block needs an `unless` that says a check skip is
  also needed.

## Align with the Well-Architected Framework

- Consider all five pillars for every resource: Reliability, Security, Cost
  Optimization, Operational Excellence and Performance Efficiency. Read each
  design review checklist on Microsoft Learn.
- Give every `must` and `also_required` line a `waf` list of checklist codes.
  Use `[]` only when no code fits.
- The mapping is repository judgement, not a Microsoft assessment, and a code
  does not mean the advice is met. Do not add a weak code to hide a gap: the
  page shows **No line** for a pillar nothing maps to.

## Prove it

- Every Microsoft Learn link the page shows, apart from a `waf` code link, needs
  a claim with a **verbatim** quote in `sources/claims/<slug>.yaml`
  (`document`, `claims` with `id`, `claim`, `url`, `quote`, and `unverified`).
- Run `python scripts/check_claims.py architecture/standards/<slug>.md`.
- Add new pages to [the source register](../../../sources/README.md) as
  candidates. Only a person approves a source.
- Run `python scripts/check_resource_standards.py --write`.

## When not to write one

If the row is a design topic with nothing to provision, write no standard and
say why. An invented must is worse than none.
