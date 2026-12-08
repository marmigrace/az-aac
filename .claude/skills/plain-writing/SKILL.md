---
name: plain-writing
description: Use when writing, editing or reviewing prose in this repository (reference architectures, patterns, READMEs, runbooks, pull request text), or when text sounds machine-written, is hard to follow, or a reader would not know what to do next.
---

# Plain writing

Write so a person new to the platform understands it on one read and knows
what to do next. The rules in [AGENTS.md](../../../AGENTS.md) and the
[authoring standards](../../../docs/standards/authoring-standards.md) apply first.

## Never change

- Quotes in `sources/claims/`, or any text quoted from a source. A script
  matches them against the live page.
- Code blocks, inline code, commands, links, anchors, image paths, front matter.
- A fact, number, limit, condition or "not". If a sentence is unclear and you
  cannot tell what it means, report it instead of guessing.
- Generated files or sections, such as `COVERAGE.md`,
  `architecture/pattern-catalogue.md` and the resource standard pages. Change the
  source and run the generator.

## Write like this

- Put the answer or the action first. Delete the introduction to it.
- One idea per sentence, 25 words at most.
- No em dashes. No semicolons in prose. Use a full stop, a comma or a list.
  These are house rules. The
  [Style Manual](https://www.stylemanual.gov.au/grammar-punctuation-and-conventions/punctuation/semicolons)
  also advises against semicolons that only make a sentence longer.
- Australian spelling: organisation, behaviour, catalogue, program, licence
  (noun), license (verb). Official names of products, features and framework
  parts keep Microsoft's spelling, such as Cost Optimization.
- Define a term or acronym the first time it appears in the document. Use the same word for the same thing.
- Say who does it: "The platform team creates the zone", not "The zone is
  created".
- Instructions are numbered, start with a verb, and say how to tell it worked.
- Choices say when to pick each one.
- If the source does not say who does it or how to tell it worked, do not
  make it up. Report the gap.
- A table or list only when the reader compares or follows items.

## Cut

| Pattern | Instead |
| --- | --- |
| "It's not just X, it's Y" | State Y |
| "serves as", "acts as", "plays a key role in" | "is", or say what it does |
| ", ensuring that...", ", highlighting..." | A new sentence with the real effect, or nothing |
| Three adjectives where one is meant | The one |
| "It is important to note that" | Say the thing |
| "In summary", "Overall" | Delete |
| crucial, robust, seamless, comprehensive, leverage, landscape, delve | The specific property, or nothing |
| "may potentially", "generally tends to" | One hedge, with the condition |

## Check before finishing

1. Search your prose for `—` and `;`.
2. Read only the headings and first sentences. The reader should still know
   what this is, whether it is for them and what to do.
3. Compare each fact with the original. None added, dropped or weakened.

Edit only the text you were asked to write or change. Do not restyle the rest
of the repository unless asked.
