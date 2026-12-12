export const meta = {
  name: 'resource-standard',
  description: 'Prepare verified version 2 resource standards with separate evidence, domain, security and engineering reviews',
  whenToUse: 'One batch of up to four exact resource-register names. args: {"resources": ["<resource name>"], "register": true}. Set register false for a serial set-level registration handoff.',
  phases: [{ title: 'Scope' }, { title: 'Research' }, { title: 'Write' }, { title: 'Review' }, { title: 'Repair' }, { title: 'Verify' }, { title: 'Register' }],
}

// Candidate workflow. Uses the same agent/agentType/parallel interface as the
// existing project workflow. Keep actual Claude runtime validation a release gate.
const input = typeof args === 'string' ? JSON.parse(args) : args
const resources = input?.resources
if (!Array.isArray(resources) || !resources.length || resources.length > 4 ||
    resources.some(name => typeof name !== 'string' || !name.trim()) ||
    new Set(resources).size !== resources.length) {
  throw new Error('args.resources must contain one to four unique exact resource names')
}
if (input.register !== undefined && typeof input.register !== 'boolean') {
  throw new Error('args.register must be boolean')
}
const register = input.register !== false
const dispositions = input.approvedDispositions ?? []
if (!Array.isArray(dispositions) || dispositions.some(d => !d || !resources.includes(d.resource) ||
    !['no-standard', 'reuse', 'transition-only'].includes(d.kind) ||
    typeof d.reason !== 'string' || !d.reason.trim() ||
    typeof d.approvalReference !== 'string' || !d.approvalReference.trim()) ||
    new Set(dispositions.map(d => d.resource)).size !== dispositions.length) {
  throw new Error('approvedDispositions must name a requested resource, kind, reason and owner approval reference')
}

const RULES = `Follow AGENTS.md, .claude/skills/resource-standard/SKILL.md, template/resource-standard-template.yaml, the existing schema and docs/architecture/resource-standards-delivery-plan.md. Use version 2, preserve IDs and intent. Consider every topic and all five WAF pillars. Keep organisation inputs explicit. Never weaken a check, invent a source or claim implementation without evidence. Product evidence must support the exact proposition and conditions. No Azure actions, Git mutations, CI or settings changes. Only the serial registrar may edit shared registers or generate shared pages.`
const CHECKLISTS = ['reliability', 'security', 'cost-optimization', 'operational-excellence', 'performance-efficiency']
  .map(pillar => `https://learn.microsoft.com/en-us/azure/well-architected/${pillar}/checklist`).join(' ')
const str = { type: 'string' }
const strings = { type: 'array', items: str }
const bool = { type: 'boolean' }
const record = (properties, required = Object.keys(properties)) => ({ type: 'object', properties, required })
const records = item => ({ type: 'array', items: item })
const CMD = record({ name: str, command: str, exitCode: { type: 'integer' }, status: { type: 'string', enum: ['PASS', 'FAIL', 'NOT_RUN', 'PROVISIONAL'] }, output: str })
const SCOPE = record({ status: { type: 'string', enum: ['author', 'disposition', 'blocked'] }, resource: str, slug: str, reason: str, evidence: strings })
const CLAIM = record({ claim: str, url: str, quote: str, section: str, applicability: str, checkedOn: str })
const RESEARCH = record({ ok: bool, claims: records(CLAIM), open: strings })
const WRITTEN = record({ ok: bool, written: bool, slug: str, unverified: strings, engineeringGaps: strings, commands: records(CMD), changes: strings })
const FINDING = record({ severity: { type: 'string', enum: ['high', 'medium', 'low'] }, id: str, problem: str, evidence: str, fix: str })
const REVIEW = record({ ok: bool, findings: records(FINDING), open: strings, evidence: strings })
const VALIDATION = record({ ok: bool, open: strings, commands: records(CMD) })
const PAIR = record({ resource: str, slug: str })
const REGISTRATION = record({ ok: bool, open: strings, registered: records(PAIR), dispositionsRecorded: strings, commands: records(CMD) })
const safeSlug = value => typeof value === 'string' && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value)
const text = value => typeof value === 'string' && value.trim().length > 0
const list = value => Array.isArray(value)
const empty = value => list(value) && value.length === 0
const nonempty = value => list(value) && value.length > 0 && value.every(text)
const blocking = findings => list(findings) && findings.some(f => f?.severity !== 'low')
const reviewed = result => result && result.ok === true && list(result.findings) && !blocking(result.findings) && empty(result.open) && nonempty(result.evidence)
// The real script prints the diagnostic and then 'resource standards: FAIL, 1 error(s)'.
const onlyStaleReadme = output => {
  const lines = output.split('\n').map(l => l.trim()).filter(Boolean)
  return lines.length === 2 && lines[0] === 'architecture/standards/README.md: page is out of date' && lines[1] === 'resource standards: FAIL, 1 error(s)'
}
const commandIs = (entry, name, command, provisional = false) => entry && entry.name === name && entry.command === command && text(entry.output) && (
  (entry.status === 'PASS' && entry.exitCode === 0) ||
  (provisional && entry.status === 'PROVISIONAL' && entry.exitCode !== 0 && onlyStaleReadme(entry.output))
)
const hasCommand = (commands, name, command, provisional = false) => list(commands) && commands.filter(c => c?.name === name).length === 1 && commands.some(c => commandIs(c, name, command, provisional))
const claimCommand = slug => `python3 scripts/check_claims.py architecture/standards/${slug}.md`
const generatorCommand = slug => `python3 scripts/check_resource_standards.py --write ${slug}`
const standardCommand = 'python3 scripts/check_resource_standards.py'
const isPrimary = url => typeof url === 'string' && /^https:\/\/(?:learn\.microsoft\.com|(?:[a-z]+\.)?(?:nist\.gov|apra\.gov\.au|cisecurity\.org))\//i.test(url)
const goodClaim = c => c && [c.claim, c.quote, c.section, c.applicability, c.checkedOn].every(text) && isPrimary(c.url) && /^\d{4}-\d{2}-\d{2}$/.test(c.checkedOn)
const results = []
const prepared = new Set()
const scopes = []
const scopeSlugs = new Set()
const blocked = (name, reason, detail = {}) => ({ name, status: 'blocked', open: [reason], ...detail })

async function invoke(prompt, options) {
  try { return await agent(prompt, { model: 'sonnet', ...options }) }
  catch (error) { return { error: String(error) } }
}

// Resolve the whole batch before any writer can edit. A no-standard outcome
// requires a coordinator-supplied owner record and a separate scope review.
for (const name of resources) {
  const approved = dispositions.find(d => d.resource === name)
  const scope = await invoke(`Read only. Resolve exact resource "${name}" in architecture/resource-coverage.yaml. Inspect existing standard path, actual service boundary, tier and overlaps. ${RULES} Preserve existing slug. For a new unambiguous standard propose one unique safe slug. Do not infer no standard from deployable:false. Return blocked for unresolved composite scope. The only eligible non-authoring disposition is this explicit coordinator-provided owner record: ${JSON.stringify(approved ?? null)}. Validate it against accessible evidence, otherwise block. Return exact resource, status, slug (empty for disposition/blocked), reason and evidence paths.`,
    { label: `scope:${name}`, phase: 'Scope', schema: SCOPE, agentType: 'resource-standard-implementation-reviewer' })
  if (!scope || scope.resource !== name || !nonempty(scope.evidence) || !text(scope.reason)) {
    results.push(blocked(name, 'Missing or invalid scope review'))
  } else if (scope.status === 'disposition' && approved && scope.slug === '') {
    results.push({ name, status: 'disposition', disposition: approved, open: [] })
  } else if (scope.status === 'author' && safeSlug(scope.slug) && !scopeSlugs.has(scope.slug) && !approved) {
    scopeSlugs.add(scope.slug)
    scopes.push(scope)
  } else {
    results.push(blocked(name, `Scope blocked or ambiguous: ${scope.reason}`))
  }
}

const roleReviews = [
  ['facts', 'evidence-verifier', 'Independently open each source page and challenge every actual claim and quotation, condition, default, basis, preview, retirement and external control identifier. Report unsupported, partial or inaccessible source evidence. A quote match alone is not a factual verdict.'],
  ['domain', 'resource-standard-domain-reviewer', `Review the actual service as domain architect. Assess all ten topics, atomic requirements, scope, levels, exception and verify text. Check all five WAF pillars and actual checklist mapping. Read applicable service guide and product security/reliability sources. Check ${CHECKLISTS}. Report missing recommendations and dangerous defaults.`],
  ['security', 'security-policy-reviewer', 'Read only, do not execute commands. Review identity, network, encryption, recovery, threat protection, privilege escalation, exception boundaries and actual guardrail intent and coverage. Check for unsupported security claims and fail-open conditions.'],
  ['engineering', 'resource-standard-implementation-reviewer', 'Read actual Terraform, policy predicates, tests, runbooks, old standard and acceptance records. Check stable IDs, applicability, actual set_by/checked_by/proven_by, mock versus live evidence, stale proof, unknown-value and destructive-change gaps. Missing engineering implementation may be an explicit guidance gap, never a false proof claim.'],
]

async function reviewAll(name, slug, round) {
  const page = `architecture/standards/${slug}.yaml and its generated .md and sources/claims/${slug}.yaml`
  let reviews
  try {
    reviews = await parallel(roleReviews.map(([role, agentType, task]) => () => invoke(
      `Read only. ${task} Review current ${page} for exact resource "${name}". ${RULES} Report ok true only when every assigned concern was assessed and there are no unresolved findings or open questions. Include evidence references and limitations.`,
      { label: `${role}:${slug}:${round}`, phase: 'Review', schema: REVIEW, agentType }
    )))
  } catch (error) { return { complete: false, ok: false, findings: [], open: [String(error)] } }
  const complete = list(reviews) && reviews.length === roleReviews.length && reviews.every(r => r && typeof r.ok === 'boolean' && list(r.findings) && list(r.open) && nonempty(r.evidence))
  if (!complete) return { complete: false, ok: false, findings: [], open: ['One or more required independent reviews missing or incomplete'] }
  return { complete, ok: reviews.every(reviewed), findings: reviews.flatMap(r => r.findings), low: reviews.flatMap(r => r.findings).filter(f => f?.severity === 'low'), open: reviews.flatMap(r => r.open) }
}

function validWrite(result, slug) {
  return result && result.ok === true && result.written === true && result.slug === slug && empty(result.unverified) && list(result.engineeringGaps) && list(result.changes) &&
    hasCommand(result.commands, 'generate', generatorCommand(slug)) && hasCommand(result.commands, 'claims', claimCommand(slug))
}

async function author(scope, evidence, findings = null) {
  const { resource: name, slug } = scope
  const repairing = findings !== null
  return invoke(`For exact resource "${name}" and fixed slug "${slug}", ${repairing ? 'repair the reviewed candidate' : 'write or convert the standard'}. ${RULES} Read the actual source pages for additions and changes. Research packet: ${JSON.stringify(evidence)}. ${repairing ? 'Recheck each finding against sources and explain evidence-backed rejection. Findings/open items: ' + JSON.stringify(findings) : ''}
Edit only architecture/standards/${slug}.yaml and sources/claims/${slug}.yaml. Generate only its Markdown. Run exactly ${generatorCommand(slug)} and ${claimCommand(slug)}. Return commands named generate and claims with actual exit codes, PASS/FAIL, and short output. Any unverified product claim, failed command or missing result means ok false. Keep engineering gaps separate from unresolved facts. For an existing version 2 standard that needs no edits, do not change it just to report work. written means the checked candidate is present, and changes may be empty.`,
    { label: `${repairing ? 'repair' : 'write'}:${slug}`, phase: repairing ? 'Repair' : 'Write', schema: WRITTEN, agentType: 'resource-standard-author' })
}

// Serial writes eliminate conflicts in shared generator inputs. Independent
// fact, domain, security and engineering reviews run in parallel per resource.
if (results.some(r => r.status === 'blocked')) {
  for (const scope of scopes) results.push(blocked(scope.resource, 'Batch scope gate blocked before authoring'))
} else {
  for (const scope of scopes) {
    const { resource: name, slug } = scope
    const research = await invoke(`Read only. Build a concise primary-source evidence packet for exact resource "${name}" and its current architecture/standard. ${RULES} Open applicable service guide, security baseline, reliability, best practices and product API pages, plus all five WAF checklist pages (${CHECKLISTS}). Cover actual applicable variants, limits, defaults, lifecycle, previews, data-loss and permissions. Return each atomic claim with actual short verbatim quote, URL, section, checkedOn YYYY-MM-DD and applicability. Mark unresolved contradictions or inaccessible required pages open. No facts from snippets.`,
      { label: `research:${slug}`, phase: 'Research', schema: RESEARCH, agentType: 'evidence-verifier' })
    if (!research || research.ok !== true || !empty(research.open) || !list(research.claims) || !research.claims.length || !research.claims.every(goodClaim)) {
      results.push(blocked(name, 'Primary-source research incomplete', { slug, researchOpen: research?.open ?? [] })); continue
    }
    let made = await author(scope, research.claims)
    if (!validWrite(made, slug)) {
      results.push(blocked(name, 'Authoring, source evidence or generation check failed', { slug, authorOpen: made?.unverified ?? [], commands: made?.commands ?? [] })); continue
    }
    prepared.add(name)
    let review = await reviewAll(name, slug, 1)
    if (!review.complete) { results.push(blocked(name, 'Independent review incomplete', { slug, review })); continue }
    if (!review.ok) {
      made = await author(scope, research.claims, { findings: review.findings, open: review.open })
      if (!validWrite(made, slug)) { results.push(blocked(name, 'Repair did not pass authoring checks', { slug })); continue }
      review = await reviewAll(name, slug, 2)
    }
    if (!review.complete || !review.ok) { results.push(blocked(name, 'Unresolved independent review findings', { slug, review })); continue }
    const validation = await invoke(`Read only. Run exactly ${claimCommand(slug)} and ${standardCommand}. Report commands named claims and standards. A full pass requires exit 0. The only pre-registration provisional result for standards is a nonzero exit with the sole diagnostic architecture/standards/README.md: page is out of date. If that is the only failure, return status PROVISIONAL and output the exact diagnostic, while recording its actual nonzero exit. No other omissions or skips. Do not edit files or run --write.`,
      { label: `validate:${slug}`, phase: 'Verify', schema: VALIDATION, agentType: 'resource-standard-validation-runner' })
    if (!validation || validation.ok !== true || !empty(validation.open) || !hasCommand(validation.commands, 'claims', claimCommand(slug)) || !hasCommand(validation.commands, 'standards', standardCommand, true)) {
      results.push(blocked(name, 'Independent validation missing or failed', { slug, validation })); continue
    }
    results.push({ name, slug, status: 'verified', open: [], engineeringGaps: made.engineeringGaps, lowFindings: review.low, commands: validation.commands })
  }
}

const verified = results.filter(r => r.status === 'verified')
const acceptedDispositions = results.filter(r => r.status === 'disposition')
const lost = resources.filter(name => results.filter(r => r.name === name).length !== 1)
const ready = lost.length === 0 && results.length === resources.length && results.every(r => r.status === 'verified' || r.status === 'disposition')
const pairs = verified.map(r => ({ resource: r.name, slug: r.slug }))
let registration = null
let status = ready ? 'READY_TO_REGISTER' : 'INCOMPLETE'

if (ready && register) {
  const mandatory = [
    ['generate-standards', 'python3 scripts/check_resource_standards.py --write'],
    ['generate-coverage', 'python3 scripts/check_resource_coverage.py --write'],
    ['standards', standardCommand], ['coverage', 'python3 scripts/check_resource_coverage.py'],
    ['links', 'python3 scripts/check_links.py'], ['public-safety', 'python3 scripts/check_public_safety.py'],
    ['docs', 'python3 scripts/validate_docs.py'], ['plain-writing', 'python3 scripts/check_plain_writing.py'],
    ...pairs.map(p => [`claims:${p.slug}`, claimCommand(p.slug)]), ['offline', 'python3 scripts/check.py'],
  ]
  registration = await invoke(`Register only this independently verified complete batch: ${JSON.stringify(pairs)}. Owner-approved dispositions: ${JSON.stringify(acceptedDispositions.map(r => r.disposition))}. ${RULES} Update canonical resource/source registers, preserve existing IDs, priorities, proof and approvals. Record disposition references in a uniquely named set checkpoint coordinated by parent. Run each mandatory command below and return each actual command, named result, exit status, short output and skipped checks: ${JSON.stringify(mandatory)}. Any skipped required check, nonzero exit, missing result or unregistered item means ok false. Never claim completion if registration was not performed.`,
    { label: 'register', phase: 'Register', schema: REGISTRATION, agentType: 'resource-standard-registrar' })
  const actual = registration?.registered
  const recorded = registration?.dispositionsRecorded
  const matches = list(actual) && actual.length === pairs.length && pairs.every(p => actual.filter(a => a?.resource === p.resource && a?.slug === p.slug).length === 1)
  const dispositionsMatch = list(recorded) && recorded.length === acceptedDispositions.length && acceptedDispositions.every(r => recorded.filter(a => a === r.name).length === 1)
  const checks = mandatory.every(([name, command]) => hasCommand(registration?.commands, name, command))
  const skipped = list(registration?.commands) && registration.commands.some(c => /\bSKIPPED\b/i.test(c?.output ?? ''))
  status = registration?.ok === true && empty(registration.open) && matches && dispositionsMatch && checks && !skipped ? 'COMPLETE' : 'INCOMPLETE'
}

return {
  status, written: prepared.size,
  verified: verified.length,
  ...(ready && !register ? { toRegister: pairs.map(p => [p.resource, `architecture/standards/${p.slug}.yaml`]), dispositionsToRecord: acceptedDispositions.map(r => r.disposition) } : {}),
  noStandard: acceptedDispositions.map(r => r.disposition),
  stillOpen: results.filter(r => r.status === 'blocked'),
  unverified: results.reduce((n, r) => n + (r.authorOpen?.length ?? 0) + (r.researchOpen?.length ?? 0), 0),
  lost, registration, results,
  ownerAcceptance: 'NOT_PERFORMED', liveAzureVerification: 'NOT_PERFORMED',
}
