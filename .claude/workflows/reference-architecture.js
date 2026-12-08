export const meta = {
  name: 'reference-architecture',
  description: 'Research, write, review and fix reference architectures the same way every time',
  whenToUse: 'Writing or re-checking reference architectures. args: {"documents": ["architecture/reference-architectures/<domain>/<name>.md"]}, at most four per run.',
  phases: [
    { title: 'Research', detail: 'one quoted source per fact' },
    { title: 'Write', detail: 'write from the quoted facts only' },
    { title: 'Review', detail: 'four reviewers who did not write' },
    { title: 'Fix', detail: 'apply the review findings' },
  ],
}

const input = typeof args === 'string' ? JSON.parse(args) : args
const documents = (input && input.documents) || []
if (!documents.length) throw new Error('args.documents is required')
if (documents.length > 4) throw new Error('run at most four documents at a time')

const pairs = []
for (let i = 0; i < documents.length; i += 2) pairs.push(documents.slice(i, i + 2))

const nameOf = (doc) => doc.split('/').pop().replace(/\.md$/, '')
const claimsFile = (doc) => `sources/claims/${nameOf(doc)}.yaml`
const listing = (docs) => docs.map((d) => `- ${d} (facts: ${claimsFile(d)})`).join('\n')

const STANDARD =
  'The model for sections, depth and style is architecture/reference-architectures/data/azure-blob-storage-platform.md. ' +
  'Read docs/standards/authoring-standards.md first. Plain Australian English, organisation neutral, Azure only.'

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

phase('Research')
await parallel(pairs.map((docs, i) => () => agent(
  `Make sure each of these documents has a complete facts file.\n${listing(docs)}\n\n` +
  'If a facts file already exists, check it covers scope, availability, recovery, networking, identity, encryption, limits, SKUs, ' +
  'data loss and deployment risks, retirements, Terraform resources, monitoring and cost, and add only what is missing. ' +
  'Use the Microsoft Learn MCP search and fetch tools (find them with ToolSearch). Prefer pages already in sources/registry.yaml. ' +
  'Format: `document:` then `claims:` with id, claim (our words), url (no locale or fragment) and quote ' +
  '(copied character for character from the fetched page, 40 to 300 characters). No claim without a quote you saw. ' +
  'Put what you could not confirm under `unverified:`. Write only the facts files.',
  { label: `research:${i + 1}`, phase: 'Research', agentType: 'general-purpose', model: 'sonnet', schema: REPORT },
)))

phase('Write')
await parallel(pairs.map((docs, i) => () => agent(
  `Write these reference architectures from their facts files.\n${listing(docs)}\n\n${STANDARD}\n` +
  'An outline is rewritten in full. A document already written in full keeps its text; change only what the facts contradict or do not support. ' +
  'Every Azure product statement must rest on a claim in the facts file and cite its url. Anything else is written as an unverified item or a design recommendation, never as product behaviour. ' +
  'Do not invent requirements, approvals or evidence. Keep each diagram in architecture/diagrams/*.mmd identical to its inline copy. ' +
  'Edit only these documents and their diagrams, not shared indexes or registers.',
  { label: `write:${i + 1}`, phase: 'Write', agentType: 'solution-architect', schema: REPORT },
)))

phase('Review')
const REVIEWERS = [
  { key: 'facts', agentType: 'general-purpose', brief:
    'You are a sceptical fact checker. For every claim in each facts file, fetch the url with the Microsoft Learn MCP tools (find them with ToolSearch) and confirm the quote is on the page word for word and supports the claim. ' +
    'Then find any product statement in the document that no claim supports. Report invented or altered quotes as high.' },
  { key: 'architect', agentType: 'design-reviewer', brief:
    'You are a cloud architect. Challenge the design: wrong or missing decisions, contradictions, unusable guidance, missing boundaries.' },
  { key: 'security', agentType: 'security-policy-reviewer', brief:
    'You are a security architect. Check identity, network exposure, encryption, secrets, logging, data loss and destructive changes.' },
  { key: 'operations', agentType: 'design-reviewer', brief:
    'You are an operations and cost engineer. Check recovery, backup, monitoring, capacity, deployment risk and cost drivers.' },
]
const reviews = await parallel(REVIEWERS.map((r) => () => agent(
  `${r.brief}\n\nDocuments:\n${listing(documents)}\n\nChange no files. Report only real problems, each with a concrete fix, ` +
  'and give the document as its repository path. List what you could not check.',
  { label: `review:${r.key}`, phase: 'Review', agentType: r.agentType, schema: FINDINGS },
).then((result) => result && { reviewer: r.key, ...result })))

const missing = REVIEWERS.filter((r, i) => !reviews[i]).map((r) => r.key)
if (missing.length) log(`Review incomplete, no result from: ${missing.join(', ')}`)
const findings = reviews.filter(Boolean).flatMap((r) => r.findings.map((f) => ({ reviewer: r.reviewer, ...f })))
const unassigned = findings.filter((f) => !documents.some((d) => f.document.includes(nameOf(d))))
if (unassigned.length) log(`${unassigned.length} finding(s) name no listed document and are returned unfixed`)

phase('Fix')
const fixes = await parallel(pairs.map((docs, i) => () => {
  const mine = findings.filter((f) => docs.some((d) => f.document.includes(nameOf(d))))
  return agent(
    `Apply these review findings.\n${listing(docs)}\n\n${STANDARD}\n` +
    'Remove or mark as unverified any statement or claim the fact checker could not support. Add no new product fact. ' +
    'Edit only these documents, their diagrams and facts files. Say which findings you rejected and why.\n\n' +
    `Findings:\n${JSON.stringify(mine, null, 1)}`,
    { label: `fix:${i + 1}`, phase: 'Fix', agentType: 'solution-architect', schema: REPORT },
  )
}))

return {
  documents,
  reviewersWithNoResult: missing,
  findingCounts: { high: findings.filter((f) => f.severity === 'high').length, total: findings.length },
  unassigned,
  notChecked: reviews.filter(Boolean).flatMap((r) => r.not_checked.map((n) => `${r.reviewer}: ${n}`)),
  fixes: fixes.filter(Boolean),
}
