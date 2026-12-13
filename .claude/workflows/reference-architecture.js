export const meta = {
  name: 'reference-architecture',
  description: 'Research, write, review and fix reference architectures or patterns the same way every time',
  whenToUse: 'Writing or re-checking reference architectures or patterns. args: {"documents": ["architecture/reference-architectures/<domain>/<name>.md"]} or {"documents": ["architecture/patterns/<domain>/<name>.md"]}, at most four of one kind per run. Prepare a clean sibling checkout of the pre-change revision at ../base or set baseline to another sibling path.',
  phases: [
    { title: 'Research', detail: 'one quoted source per fact' },
    { title: 'Write', detail: 'write from the quoted facts only' },
    { title: 'Quotes', detail: 'a script checks every quote is on its page' },
    { title: 'Review', detail: 'reviewers who did not write' },
    { title: 'Fix', detail: 'apply the review findings' },
    { title: 'Register', detail: 'source candidates and pattern coverage' },
    { title: 'Verify', detail: 'check every finding, source and required command' },
    { title: 'Accept', detail: 'patterns only: record the reviewed requirements, only if all passed' },
  ],
}

const input = typeof args === 'string' ? JSON.parse(args) : args
const documents = (input && input.documents) || []
if (!Array.isArray(documents) || !documents.length) throw new Error('args.documents is required')
if (documents.length > 4) throw new Error('run at most four documents at a time')
if (new Set(documents).size !== documents.length ||
    documents.some((d) => typeof d !== 'string' || !/^architecture\/(patterns|reference-architectures)\/[a-z0-9-]+\/[a-z0-9-]+\.md$/.test(d))) {
  throw new Error('Use distinct repository document paths')
}
const isPattern = documents.every((d) => d.startsWith('architecture/patterns/'))
if (!isPattern && !documents.every((d) => d.startsWith('architecture/reference-architectures/'))) {
  throw new Error('give only patterns or only reference architectures in one run')
}

// Use a separate clean checkout so new source gaps cannot hide in the current tree.
const baseline = input.baseline ?? '../base'
if (typeof baseline !== 'string' || !/^\.\.\/[A-Za-z0-9][A-Za-z0-9_.-]*$/.test(baseline)) {
  throw new Error('baseline must name a sibling checkout, for example ../base')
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
  : 'Follow .claude/skills/azure-technology-reference-architecture/SKILL.md and template/reference-architecture-template.md. Check the resource coverage row, patterns and current implementation. Use the Blob architecture only as a style example. ' + STYLE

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
  properties: {
    resolutions: {
      type: 'array',
      items: {
        type: 'object',
        properties: { id: { type: 'string' }, resolved: { type: 'boolean' }, evidence: { type: 'string' } },
        required: ['id', 'resolved', 'evidence'],
      },
    },
    checks: CHECK_LIST, still_open: { type: 'array', items: { type: 'string' } } },
  required: ['checks', 'still_open', 'resolutions'],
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
  'Use `sources_checked: null` for new documents. Preserve existing dates. Only the separate source-review procedure can advance them. ' +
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
    'You are a security architect. Check identity, network exposure, encryption, secrets, logging, data loss and destructive changes, and all current guardrails in architecture/standards/all-resources/ and applicable AI profiles. Record scope, reasons for exclusions and evidence separately.' },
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
const ARCHITECTURE_REVIEWERS = [
  { key: 'platform', agentType: 'design-reviewer', brief:
    'Trace decisions and views to standards, patterns, Terraform, runbooks and tests. Flag stale claims and distinguish planned, implemented and verified behaviour.' },
  { key: 'consumer', agentType: 'design-reviewer', brief:
    'Choose a variant as a workload team. Check prerequisites, boundaries, responsibilities, recovery and the path to evidence. Report choices you cannot make.' },
]
const REVIEWERS = [...SHARED_REVIEWERS, ...(isPattern ? PATTERN_REVIEWERS : ARCHITECTURE_REVIEWERS)]
const reviews = await parallel(REVIEWERS.map((r) => () => agent(
  `${r.brief}\n\nDocuments:\n${listing(written)}\n\nChange no files. Report only real problems, each with a concrete fix, ` +
  'and give the document as its repository path. List what you could not check.',
  { label: `review:${r.key}`, phase: 'Review', agentType: r.agentType, model: r.model || 'sonnet', schema: FINDINGS },
).then((result) => result && { reviewer: r.key, ...result })))

const missing = REVIEWERS.filter((r, i) => !reviews[i]).map((r) => r.key)
if (missing.length) log(`Review incomplete, no result from: ${missing.join(', ')}`)
const findings = reviews.filter(Boolean).flatMap((r) => r.findings.map((f, i) => ({ ...f, reviewer: r.reviewer, id: `${r.reviewer}-${i + 1}` })))
const unassigned = findings.filter((f) => !written.includes(f.document))
if (unassigned.length) log(`${unassigned.length} finding(s) name no listed document and are returned unfixed`)

phase('Fix')
const fixes = await parallel(pairs.map((docs, i) => () => {
  if (!writes[i]) return null
  const mine = findings.filter((f) => docs.includes(f.document))
  return agent(
    `Apply these review findings and quote check errors.\n${listing(docs)}\n\n${STANDARD}\n` +
    'Remove or mark as unverified any statement or claim the fact checker could not support. ' +
    'Report quote errors in unresolved for the research agent to recheck against the page. Do not fetch pages or invent replacements. ' +
    'Edit only these documents, their diagrams and facts files. Say which findings you rejected and why.\n\n' +
    `Quote check errors:\n${quoteErrors || 'none'}\n\nFindings:\n${JSON.stringify(mine, null, 1)}`,
    { label: `fix:${i + 1}`, phase: 'Fix', agentType: 'solution-architect', model: 'sonnet', schema: REPORT },
  )
}))
const notFixed = pairs.filter((docs, i) => writes[i] && !fixes[i]).flat()
if (notFixed.length) log(`Findings not applied to: ${notFixed.join(', ')}`)

phase('Register')
const listed = await agent(
  `Check the final citations in these documents.\n${listing(written)}\n\n` +
  'Follow sources/README.md. Add missing pages as candidates in sources/registry.yaml and maintain cited_in for the listed documents. ' +
  'Never approve or remove a source. Report conflicts in unresolved. ' +
  (isPattern
    ? 'Update the pattern catalogue path, text and maturity (guidance), the resource coverage patterns and the domain README. Edit nothing else.'
    : 'Edit only the source register.'),
  { label: 'register', phase: 'Register', agentType: 'solution-architect', model: 'sonnet', schema: REPORT },
)
const registered = isPattern && listed ? await agent(
  'Run scripts/check_pattern_catalogue.py --write and scripts/check_resource_coverage.py --write with .venv/bin/python. ' +
  'Report any failure in unresolved. Leave review dates to the source-review procedure.',
  { label: 'register:scripts', phase: 'Register', agentType: 'general-purpose', model: 'sonnet', effort: 'low', schema: REPORT },
) : listed

phase('Verify')
const sources = await agent(
  `Follow .claude/skills/source-review/SKILL.md on the final text. Open every citation and check meaning and conditions.\n${listing(written)}\n` +
  'Return one verdict per exact document path. List cited and opened URLs. Identify each unsupported claim, URL and missing condition in limitations. Use VERIFIED only when every citation supports its claim. Change no files.',
  { label: 'sources', phase: 'Verify', agentType: 'evidence-verifier', model: 'sonnet', schema: {
    type: 'object', required: ['verdicts'], properties: { verdicts: {
      type: 'array', items: {
        type: 'object', required: ['document', 'verdict', 'cited', 'opened', 'limitations'],
        properties: {
          limitations: { type: 'array', items: { type: 'string' } },
          cited: { type: 'array', items: { type: 'string' } },
          opened: { type: 'array', items: { type: 'string' } },
          document: { type: 'string' }, verdict: { type: 'string', enum: ['VERIFIED', 'PARTIAL', 'NOT CHECKED'] } },
      },
    } },
  } },
)
const verdicts = sources?.verdicts || []
const verifiedSources = verdicts.length === written.length && written.every((d) =>
  verdicts.some((v) => v.document === d && v.verdict === 'VERIFIED' &&
    v.limitations?.length === 0 && v.cited?.length && v.cited.every((url) => url.trim() && v.opened?.includes(url))))

const standardsCheck = 'python scripts/check_pattern_standards.py'
const commands = [
  ...COMMANDS.filter((c) => !(isPattern && c === standardsCheck)),
  `python scripts/check_source_inventory.py --as-of $(date +%F) --baseline ${baseline}`,
  quoteCommand(written),
]
const verification = await agent(
  'Independently check every finding against the final files. Return one resolution per supplied id, with its location and evidence. ' +
  `Confirm ${baseline} is a separate, clean checkout of the pre-change revision. If unavailable or wrong, report a failed check. ` +
  'List inherited inventory gaps for the listed documents in still_open. Report unrelated inherited gaps separately in the inventory output. ' +
  'List new problems in still_open. Report command strings exactly as listed below, even when using the virtual environment. ' +
  `${RUN} Change no files.\n${commands.join('\n')}\n\nDocuments:\n${listing(written)}\n\nFindings:\n${JSON.stringify(findings, null, 1)}`,
  { label: 'verify', phase: 'Verify', agentType: 'general-purpose', model: 'opus', schema: VERIFIED },
)
const resolutions = verification?.resolutions || []
const stillOpen = [...(verification?.still_open || ['Verification did not run.'])]
for (const finding of findings) {
  const matches = resolutions.filter((r) => r.id === finding.id)
  if (matches.length !== 1 || matches[0].resolved !== true || !matches[0].evidence.trim()) stillOpen.push(finding.id)
}
if (resolutions.length !== findings.length) stillOpen.push('Resolution count differs from the finding count.')
const reports = [...research, ...writes, ...fixes, listed, ...(isPattern ? [registered] : [])]
const unresolved = reports.filter(Boolean).flatMap((r) => r.unresolved)
const notChecked = reviews.filter(Boolean).flatMap((r) => r.not_checked.map((n) => `${r.reviewer}: ${n}`))
const failedChecks = []
const checksNotRun = []
function checkResults(report, expected) {
  const results = report?.checks || []
  failedChecks.push(...results.filter((r) => r.exit_code !== 0))
  for (const command of expected) {
    const matches = results.filter((r) => r.command.replace(/^\.venv\/bin\/python /, 'python ') === command)
    if (matches.length !== 1 || !matches[0].output.trim()) checksNotRun.push(command)
  }
}
checkResults(quotes, [quoteCommand(written)])
checkResults(verification, commands)
const ready = () => registered && verifiedSources && !notWritten.length && !notFixed.length && !missing.length &&
  !unassigned.length && !failedChecks.length && !checksNotRun.length && !stillOpen.length && !unresolved.length && !notChecked.length

if (isPattern) {
  phase('Accept')
  const acceptable = ready() ? written : []
  const accepted = await agent(
    `${RUN}\n` +
    (acceptable.length
      ? `First, for each of these with a resource standard: remove its line from PENDING in scripts/check_pattern_standards.py if listed, ` +
        `then run ${standardsCheck} --accept <document>. If it refuses, report why and force nothing.\n${listing(acceptable)}\n`
      : 'Do not run --accept and change no files: the review did not pass.\n') +
    `Then run ${standardsCheck} and report it. Include each acceptance command and any refusal as a failed check.`,
    { label: 'accept', phase: 'Accept', agentType: 'general-purpose', model: 'sonnet', effort: 'low', schema: CHECKS },
  )
  checkResults(accepted, [standardsCheck])
}

return {
  status: ready() ? 'COMPLETE' : 'INCOMPLETE',
  documents, notWritten, notFixed, registered: Boolean(registered), verdicts, verifiedSources,
  stillOpen, failedChecks, checksNotRun, unresolved, notChecked, findings, resolutions,
  reviewersWithNoResult: missing,
  findingCounts: { high: findings.filter((f) => f.severity === 'high').length, total: findings.length },
  unassigned,
  fixes: fixes.filter(Boolean),
}
