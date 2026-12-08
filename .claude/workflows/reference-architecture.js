export const meta = {
  name: 'reference-architecture',
  description: 'Research, write, review and fix reference architectures or patterns the same way every time',
  whenToUse: 'Writing or re-checking reference architectures or patterns. args: {"documents": ["architecture/reference-architectures/<domain>/<name>.md"]} or {"documents": ["architecture/patterns/<domain>/<name>.md"]}, at most four of one kind per run.',
  phases: [
    { title: 'Research', detail: 'one quoted source per fact' },
    { title: 'Write', detail: 'write from the quoted facts only' },
    { title: 'Quotes', detail: 'a script checks every quote is on its page' },
    { title: 'Review', detail: 'reviewers who did not write' },
    { title: 'Fix', detail: 'apply the review findings' },
    { title: 'Register', detail: 'patterns only: catalogue and coverage' },
    { title: 'Verify', detail: 'fresh check of high findings and all repository checks' },
    { title: 'Accept', detail: 'patterns only: record the reviewed requirements, only if all passed' },
  ],
}

const input = typeof args === 'string' ? JSON.parse(args) : args
const documents = (input && input.documents) || []
if (!documents.length) throw new Error('args.documents is required')
if (documents.length > 4) throw new Error('run at most four documents at a time')
const isPattern = documents.every((d) => d.startsWith('architecture/patterns/'))
if (!isPattern && !documents.every((d) => d.startsWith('architecture/reference-architectures/'))) {
  throw new Error('give only patterns or only reference architectures in one run')
}

const pairs = []
for (let i = 0; i < documents.length; i += 2) pairs.push(documents.slice(i, i + 2))

const nameOf = (doc) => doc.split('/').pop().replace(/\.md$/, '')
const claimsFile = (doc) => `sources/claims/${nameOf(doc)}.yaml`
const catalogueName = (doc) => `${doc.split('/')[2]}-${nameOf(doc)}`
const listing = (docs) => docs.map((d) => `- ${d} (facts: ${claimsFile(d)}${isPattern ? `, catalogue entry: ${catalogueName(d)}` : ''})`).join('\n')
const quoteCommand = (docs) => `python scripts/check_claims.py ${docs.join(' ')}`

const STYLE = 'Read docs/standards/authoring-standards.md and .claude/skills/plain-writing/SKILL.md first. Plain Australian English, organisation neutral, Azure only.'
const RESOURCE =
  'Find each pattern\'s resource standard before anything else: in architecture/resource-coverage.yaml, the resource whose `patterns` lists it, ' +
  'or whose `architecture` is the catalogue entry\'s reference_architecture, names the yaml in `standard`. Read that yaml. ' +
  'If the resource has no standard, say so in your report. '

const STANDARD = isPattern
  ? RESOURCE +
    'In Requirement inheritance record every requirement ID once. Each one marked Inherited needs a setting, build step or operating task ' +
    'in the pattern that delivers it, or a reason that says it cannot be met. ' +
    'Follow template/pattern-template.md. The model for depth and style is architecture/patterns/integration/private-event-hubs.md. ' +
    'A pattern is one opinionated, repeatable configuration of one service: it chooses settings and says when not to use it. ' +
    'It does not repeat the reference architecture; link to it. maturity is guidance and no Terraform is claimed. ' + STYLE
  : 'The model for sections, depth and style is architecture/reference-architectures/data/azure-blob-storage-platform.md. ' + STYLE

const REPORT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    unresolved: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'unresolved'],
}

const FINDINGS = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          document: { type: 'string' },
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
          where: { type: 'string' },
          problem: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['document', 'severity', 'where', 'problem', 'fix'],
      },
    },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['findings', 'not_checked'],
}

const CHECK_LIST = {
  type: 'array',
  items: {
    type: 'object',
    properties: { command: { type: 'string' }, exit_code: { type: 'integer' }, output: { type: 'string' } },
    required: ['command', 'exit_code', 'output'],
  },
}
const CHECKS = { type: 'object', properties: { checks: CHECK_LIST }, required: ['checks'] }
const VERIFIED = {
  type: 'object',
  properties: { checks: CHECK_LIST, still_open: { type: 'array', items: { type: 'string' } } },
  required: ['checks', 'still_open'],
}

const RUN =
  'Run each command from the repository root with .venv/bin/python and report its exit code and the last lines of its output ' +
  '(for check_claims.py, every error line). If .venv is missing, report exit code 1 and say so.'

const COMMANDS = [
  'check_links', 'check_public_safety', 'validate_docs',
  'check_resource_standards', 'check_resource_coverage', 'check_guardrail_coverage',
  'check_pattern_catalogue', 'check_pattern_standards', 'check_plain_writing',
].map((name) => `python scripts/${name}.py`)

phase('Research')
const research = await parallel(pairs.map((docs, i) => () => agent(
  `Make sure each of these documents has a complete facts file.\n${listing(docs)}\n\n` +
  (isPattern
    ? RESOURCE +
      'Add a claim for how each requirement is delivered (the setting, signal or command), or put it under `unverified:`. ' +
      'Each catalogue entry in architecture/pattern-catalogue.yaml names its reference_architecture. Start from that design and its facts file if it has one, ' +
      'copy the claims the pattern needs, and add claims for every setting the pattern will choose. '
    : '') +
  'If a facts file already exists, check it covers scope, availability, recovery, networking, identity, encryption, limits, SKUs, ' +
  'data loss and deployment risks, retirements, Terraform resources, monitoring and cost, and add only what is missing. ' +
  'Use the Microsoft Learn MCP search and fetch tools (find them with ToolSearch). Prefer pages already in sources/registry.yaml. ' +
  'Format: `document:` then `claims:` with id, claim (our words), url (no locale or fragment) and quote ' +
  '(copied character for character from the fetched page, 40 to 300 characters). No claim without a quote you saw. ' +
  'Every Microsoft Learn page the document or its template links to needs a claim, including framework pages such as the Well-Architected pillars. ' +
  'Put what you could not confirm under `unverified:`. Write only the facts files.',
  { label: `research:${i + 1}`, phase: 'Research', agentType: 'general-purpose', model: 'sonnet', schema: REPORT },
)))

phase('Write')
const writes = await parallel(pairs.map((docs, i) => () => research[i] && agent(
  `Write these ${isPattern ? 'patterns' : 'reference architectures'} from their facts files.\n${listing(docs)}\n\n${STANDARD}\n` +
  'Set `sources_checked: null` in the front matter; you do not open sources. ' +
  'An outline is rewritten in full. A document already written in full keeps its text; change only what the facts contradict or do not support. ' +
  'Every Azure product statement must rest on a claim in the facts file and cite its url. Anything else is written as an unverified item or a design recommendation, never as product behaviour. ' +
  'Do not invent requirements, approvals or evidence. Keep each diagram in architecture/diagrams/*.mmd identical to its inline copy. ' +
  'Edit only these documents and their diagrams, not shared indexes or registers.',
  { label: `write:${i + 1}`, phase: 'Write', agentType: 'solution-architect', model: 'sonnet', schema: REPORT },
)))

const written = pairs.filter((docs, i) => writes[i]).flat()
const notWritten = documents.filter((d) => !written.includes(d))
if (notWritten.length) log(`Not written, no review or fix: ${notWritten.join(', ')}`)
if (!written.length) return { status: 'INCOMPLETE', documents, notWritten }

phase('Quotes')
const quotes = await agent(
  `${RUN} Change no files.\n${quoteCommand(written)}`,
  { label: 'quotes', phase: 'Quotes', agentType: 'general-purpose', model: 'sonnet', effort: 'low', schema: CHECKS },
)
const quoteErrors = quotes ? quotes.checks.filter((c) => c.exit_code !== 0).map((c) => c.output).join('\n') : 'The quote check did not run.'

phase('Review')
const SHARED_REVIEWERS = [
  { key: 'facts', agentType: 'evidence-verifier', brief:
    'You are a sceptical fact checker. A script already checks that each quote is on its page. Your job is meaning: for every claim in each facts file, ' +
    'open the url and decide whether the page really supports our wording, including its conditions, tiers, regions and preview status. ' +
    'Then find any product statement in the document that no claim supports. Report overstated or invented facts as high.' },
  { key: 'architect', agentType: 'design-reviewer', model: 'opus', brief:
    'You are a principal cloud architect. Many teams will build from this. Challenge the design: wrong or missing decisions, contradictions, unusable guidance, missing boundaries.' },
  { key: 'security', agentType: 'security-policy-reviewer', brief:
    'You are a security architect. Check identity, network exposure, encryption, secrets, logging, data loss and destructive changes, and the repository guardrails GR-001 to GR-003.' },
  { key: 'operations', agentType: 'design-reviewer', brief:
    'You are an operations and cost engineer. Check recovery, backup, monitoring, capacity, deployment risk and cost drivers.' },
]
const PATTERN_REVIEWERS = [
  { key: 'platform', agentType: 'design-reviewer', brief:
    'You are a platform engineer who must build this pattern in Terraform. Report any setting, input, dependency or order that is missing, ambiguous or cannot be expressed with azurerm, azapi or an Azure Verified Module. ' +
    'Then check Requirement inheritance against the standard. ' + RESOURCE +
    'Report as high each requirement marked Inherited that nothing in the pattern delivers, unless both its reason and Gaps and limits say it cannot be met, ' +
    'and each Not applicable, Excepted or Not followed that is not justified.' },
  { key: 'chooser', agentType: 'design-reviewer', brief:
    'You are a delivery team member choosing from architecture/pattern-catalogue.yaml. Report where you cannot tell whether to use this pattern, when not to, what you must supply, or which alternative to take.' },
  { key: 'newcomer', agentType: 'design-reviewer', brief:
    'You are a developer new to this repository and to this Azure service. Start at START-HERE.md, find the pattern through the catalogue and try to follow it to a deployment, using only what the repository says. ' +
    'Report every point where you get lost, meet an unexplained term, cannot tell what to do next, or would have to guess. Judge understanding and follow-through, not product facts.' },
]
const REVIEWERS = isPattern ? [...SHARED_REVIEWERS, ...PATTERN_REVIEWERS] : SHARED_REVIEWERS
const reviews = await parallel(REVIEWERS.map((r) => () => agent(
  `${r.brief}\n\nDocuments:\n${listing(written)}\n\nChange no files. Report only real problems, each with a concrete fix, ` +
  'and give the document as its repository path. List what you could not check.',
  { label: `review:${r.key}`, phase: 'Review', agentType: r.agentType, model: r.model || 'sonnet', schema: FINDINGS },
).then((result) => result && { reviewer: r.key, ...result })))

const missing = REVIEWERS.filter((r, i) => !reviews[i]).map((r) => r.key)
if (missing.length) log(`Review incomplete, no result from: ${missing.join(', ')}`)
const findings = reviews.filter(Boolean).flatMap((r) => r.findings.map((f) => ({ reviewer: r.reviewer, ...f })))
const unassigned = findings.filter((f) => !written.some((d) => f.document.includes(nameOf(d))))
if (unassigned.length) log(`${unassigned.length} finding(s) name no listed document and are returned unfixed`)

phase('Fix')
const fixes = await parallel(pairs.map((docs, i) => () => {
  if (!writes[i]) return null
  const mine = findings.filter((f) => docs.some((d) => f.document.includes(nameOf(d))))
  return agent(
    `Apply these review findings and quote check errors.\n${listing(docs)}\n\n${STANDARD}\n` +
    'Remove or mark as unverified any statement or claim the fact checker could not support. ' +
    'For a quote check error, open the page and copy a true quote, or remove the claim and the statement that rests on it. Add no new product fact. ' +
    'Edit only these documents, their diagrams and facts files. Say which findings you rejected and why.\n\n' +
    `Quote check errors:\n${quoteErrors || 'none'}\n\nFindings:\n${JSON.stringify(mine, null, 1)}`,
    { label: `fix:${i + 1}`, phase: 'Fix', agentType: 'solution-architect', model: 'sonnet', schema: REPORT },
  )
}))
const notFixed = pairs.filter((docs, i) => writes[i] && !fixes[i]).flat()
if (notFixed.length) log(`Findings not applied to: ${notFixed.join(', ')}`)

phase('Register')
const listed = isPattern ? await agent(
  `Record these new patterns.\n${listing(written)}\n\n` +
  '1. In architecture/pattern-catalogue.yaml set each entry\'s pattern_doc to the path and maturity to guidance, and bring its text into line with the pattern. ' +
  '2. Add the path to `patterns` for its resource in architecture/resource-coverage.yaml. ' +
  '3. List it in the domain README under architecture/patterns/. ' +
  '4. Add each cited url that is missing from sources/registry.yaml under candidates. Never approve or remove an entry. Edit nothing else.',
  { label: 'register', phase: 'Register', agentType: 'solution-architect', model: 'sonnet', schema: REPORT },
) : null
// Separate from the step above: solution-architect cannot run commands.
const registered = listed && await agent(
  `Finish registering these patterns. Run commands from the repository root with .venv/bin/python.\n${listing(written)}\n\n` +
  '1. Run scripts/check_claims.py on each document. Only where it passes, set sources_checked to today (run `date +%F`). ' +
  '2. Run scripts/check_pattern_catalogue.py --write and scripts/check_resource_coverage.py --write. Edit nothing else.',
  { label: 'register:scripts', phase: 'Register', agentType: 'general-purpose', model: 'sonnet', effort: 'low', schema: REPORT },
)

phase('Verify')
const high = findings.filter((f) => f.severity === 'high')
// For patterns this check runs in Accept, after the review is recorded.
const standardsCheck = 'python scripts/check_pattern_standards.py'
const commands = [...COMMANDS.filter((c) => !(isPattern && c === standardsCheck)), quoteCommand(written)]
const verification = await agent(
  'You did not write or fix these documents. First, for each high finding below, read the document and say whether it is really resolved; ' +
  'put every one that is not, and any new problem the fix introduced, in still_open. ' +
  `Then: ${RUN} Change no files.\n${commands.join('\n')}\n\nDocuments:\n${listing(written)}\n\nHigh findings:\n${JSON.stringify(high, null, 1)}`,
  { label: 'verify', phase: 'Verify', agentType: 'general-purpose', model: 'opus', schema: VERIFIED },
)
const verifyFailed = verification ? verification.checks.filter((c) => c.exit_code !== 0) : []
const checksNotRun = commands.filter((c) => !(verification && verification.checks.some((r) => r.command.includes(c.split(' ')[1]))))
const stillOpen = verification ? verification.still_open : ['Verification did not run.']

let acceptFailed = []
if (isPattern) {
  phase('Accept')
  const passed = registered && !missing.includes('platform') && !unassigned.length && !stillOpen.length && !verifyFailed.length
  const acceptable = passed ? written.filter((d) => !notFixed.includes(d)) : []
  const accepted = await agent(
    `${RUN}\n` +
    (acceptable.length
      ? `First, for each of these with a resource standard: remove its line from PENDING in scripts/check_pattern_standards.py if listed, ` +
        `then run ${standardsCheck} --accept <document>. If it refuses, report why and force nothing.\n${listing(acceptable)}\n`
      : 'Do not run --accept and change no files: the review did not pass.\n') +
    `Then run ${standardsCheck} and report it.`,
    { label: 'accept', phase: 'Accept', agentType: 'general-purpose', model: 'sonnet', effort: 'low', schema: CHECKS },
  )
  if (accepted) acceptFailed = accepted.checks.filter((c) => c.exit_code !== 0)
  else checksNotRun.push(standardsCheck)
}
const failedChecks = [...verifyFailed, ...acceptFailed]

const complete = !(notWritten.length || notFixed.length || missing.length || unassigned.length ||
  failedChecks.length || checksNotRun.length || stillOpen.length || (isPattern && !registered))

return {
  status: complete ? 'COMPLETE' : 'INCOMPLETE',
  documents,
  notWritten,
  notFixed,
  registered: isPattern ? Boolean(registered) : null,
  stillOpen,
  failedChecks,
  checksNotRun,
  unresolved: [...research, ...writes, ...fixes, registered].filter(Boolean).flatMap((r) => r.unresolved),
  reviewersWithNoResult: missing,
  findingCounts: { high: high.length, total: findings.length },
  unassigned,
  notChecked: reviews.filter(Boolean).flatMap((r) => r.not_checked.map((n) => `${r.reviewer}: ${n}`)),
  fixes: fixes.filter(Boolean),
}
