---
name: resource-standard
description: Use when writing, changing or checking a resource standard under architecture/standards/, or when someone asks what a provisioned Azure resource must have.
---

# Resource standard

A standard answers one question: **if you provision this resource, what must it
have?** Copy [the template](../../../template/resource-standard-template.yaml).
Its comments define every field and writing rule. Follow
[plain-writing](../plain-writing/SKILL.md).

Write new standards as `version: 2`. A version 1 standard stays valid until
someone converts it. To convert one:

- Keep every STD and REQ ID. Never renumber.
- Split a compound line into one row for each outcome. Give each new row the
  next unused STD ID.
- Carry every line, condition and exception. If you drop one, say so and why.

To write or re-check several, run the `resource-standard` workflow with
`{"resources": ["<name from resource-coverage.yaml>"]}`.

## Read these first, in order

1. The Azure Well-Architected Framework service guide for the resource. If
   there is none, set `service_guide: false` and say so.
2. The service's security, reliability and best practice pages on Microsoft
   Learn, including its security baseline.
3. Here: the resource's reference architecture, pattern, Terraform module,
   decision records and [guardrails](../../../architecture/standards/all-resources/coverage.yaml).

## Choose the requirements

- A **must** is a minimum for **every** production instance, or every instance
  that meets its `when`. A **should** is the normal choice, with room to differ
  for a recorded reason.
- Advice that depends on the workload (size, tier by need, partition count) or
  is optional stays in the `microsoft` list.
- Give every topic a row or a `not_applicable` reason. Think about network
  access, identity, TLS, keys, logging, alerts, delete protection, backup and
  recovery, zones, supported versions, threat protection (Microsoft Defender
  is a must where a plan exists for the resource) and tags.
- Set `basis: microsoft-recommends` only when the linked page recommends the
  outcome. Never write that Microsoft requires what it only recommends.
- Check each property name in `verify` on Microsoft Learn. If you cannot,
  describe the record to look for and report it.
- A line our checks would block needs an `exception` that says a check skip is
  also needed.

## Align with the Well-Architected Framework

- Consider all five pillars for every resource: Reliability, Security, Cost
  Optimization, Operational Excellence and Performance Efficiency. Read each
  design review checklist on Microsoft Learn.
- Give every requirement a `waf` list of checklist codes. Use `[]` only when no
  code fits.
- The mapping is repository judgement, not a Microsoft assessment, and a code
  does not mean the advice is met. Do not add a weak code to hide a gap: the
  page shows **No line** for a pillar nothing maps to.

## Give defaults and alignment

- Give a `default` to every line that has a setting or an interval, threshold,
  version, count or retention. Look for a Microsoft value first, then NIST, CIS
  or APRA. Where they differ, take the stricter and say so in `note`.
- If no authority gives a value, use `source: our-choice` with a reason, or give
  no default. Never invent a value and attribute it to a page.
- A budget, recovery target or performance target gets no default.
- Add `aligns` only for identifiers you opened and read on nist.gov, apra.gov.au,
  cisecurity.org or learn.microsoft.com. CIS text is licensed: never copy it. If
  you cannot read a CIS number on one of those pages, leave it off and say so.

## Prove it

- Every Microsoft Learn link the page shows, apart from a `waf` code link, needs
  a claim with a **verbatim** quote in `sources/claims/<slug>.yaml`
  (`document`, `claims` with `id`, `claim`, `url`, `quote`, and `unverified`).
- Every `default.source` that is a page needs a claim whose quote states the
  value, on NIST or APRA pages too. Cite an HTML page: `check_claims.py` cannot
  read a PDF.
- Run `python scripts/check_claims.py architecture/standards/<slug>.md`.
- Add new pages to [the source register](../../../sources/README.md) as
  candidates. Only a person approves a source.
- Run `python scripts/check_resource_standards.py --write`.

## When not to write one

If the row is a design topic with nothing to provision, write no standard and
say why. An invented requirement is worse than none.
