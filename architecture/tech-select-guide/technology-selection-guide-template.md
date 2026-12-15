---
type: selection-guide
maturity: guidance
sources_checked: null  # the date the cited pages were last checked
review_by: '2000-01-01'  # replace: usually six months after the check
---

# Technology Selection Guide - [Decision area]

## 1. Business Context

### 1.1 Drivers & Objectives

[Selection principle for choosing a suitable technology by workload need]

[Support, cost or risk driver specific to this area]

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| New builds, migrations and vendor products | How a chosen technology is built and configured, which its Reference Architecture (link each selectable option and named exception candidate, or state none exists) and patterns cover |

## 2. Selection Guidance

### 2.1 Selection Principles

[Hard constraints for this area, such as vendor certification or existing code] are checked before cost, preference or familiarity.

Where more than one option fits, compare operational responsibility, service model, and workload constraints before deciding.

### 2.2 Decision Tree

[State what to apply the tree to.] Stop at the first yes. The result is a
starting candidate, confirmed by the selection validation checks. Build the
questions only from criteria stated in this guide, and keep them in step.

1. [Hard constraint question]? [Technology or architecture review]
2. [Next question]? [Technology]
3. None of these: architecture review.

### 2.3 Alternatives and Exceptions

| What the default(s) can't provide | Use instead |
| --- | --- |
| [Need] | [Technology] |
| [Need] | [Technology] |

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| [Technology] | SaaS / PaaS / IaaS | [One line] | [Official Microsoft Learn link, or 'Not a Microsoft service'] |

### 3.2 [Comparison criterion, such as Compatibility and Features]

Guidance: use comparison tables for the criteria that distinguish the options,
such as features, availability and recovery, and cost. Name each table for its
criterion rather than calling it "Comparison". Include cost only where it
supports the decision. Otherwise include cost-saving guidance with availability
considerations. List options in decision-tree order, with one row per option
and one column per need. Note any exception that is not included in the tables.

| Technology | [Need] | [Need] | [Need] |
| --- | --- | --- | --- |
| [Technology] | [Fit] | [Fit] | [Fit] |

### 3.3 Cost

| Technology | What you pay for | Licence | High availability | Ways to save |
| --- | --- | --- | --- | --- |
| [Technology] | [Billing meters] | [Licence model] | [Cost of HA] | [Reservations and other options, with their limits] |

## 4. Applicability

### 4.1 Selection Validation

| Check | Evidence |
| --- | --- |
| The vendor supports the chosen technology, where a vendor product is involved | Written vendor support statement |
| Every feature the design needs is available on the chosen service | Feature list checked against Microsoft Learn |
| The licence position is confirmed, where a licence applies | Licence check |
| An accountable team can operate and support the service | Service ownership and support plan |
| [Area-specific check] | [Evidence] |

### 4.2 Use Cases

| Scenario | Outcome | Reason |
| --- | --- | --- |
| [Scenario] | [Technology] | [Why] |
