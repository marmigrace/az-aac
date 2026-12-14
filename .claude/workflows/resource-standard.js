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

const RULES = `Follow AGENTS.md, .claude/skills/resource-standard/SKILL.md, template/resource-standard-template.yaml, the existing schema and docs/architecture/resource-standards-preparation/docs/architecture/resource-standards-delivery-plan.md. Use version 2, preserve IDs and intent. Consider every topic and all five WAF pillars. Keep organisation inputs explicit. Never weaken a check, invent a source or claim implementation without evidence. Product evidence must support the exact proposition and conditions. No Azure actions, Git mutations, CI or settings changes. Only the serial registrar may edit shared registers or generate shared pages.`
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
const WRITTEN = record({ ok: bool, written: bool, slug: str, snapshot: CMD, unverified: strings, engineeringGaps: strings, commands: records(CMD), changes: strings })
const FINDING = record({ severity: { type: 'string', enum: ['high', 'medium', 'low'] }, id: str, problem: str, evidence: str, fix: str })
const REVIEW = record({ ok: bool, findings: records(FINDING), open: strings, evidence: strings })
const VALIDATION = record({ ok: bool, snapshot: CMD, open: strings, commands: records(CMD) })
const PAIR = record({ resource: str, slug: str })
const REGISTRATION = record({ ok: bool, open: strings, registered: records(PAIR), dispositionsRecorded: strings, commands: records(CMD) })
const safeSlug = value => typeof value === 'string' && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value)
const text = value => typeof value === 'string' && value.trim().length > 0
const list = value => Array.isArray(value)
const empty = value => list(value) && value.length === 0
const nonempty = value => list(value) && value.length > 0 && value.every(text)
const validFinding = f => f && ['high', 'medium', 'low'].includes(f.severity) && [f.id, f.problem, f.evidence, f.fix].every(text)
const blocking = findings => list(findings) && findings.some(f => f?.severity !== 'low')
const reviewed = result => result && result.ok === true && list(result.findings) && !blocking(result.findings) && empty(result.open) && nonempty(result.evidence)
// Treat receipts as reported evidence only. A trusted parent still checks full
// transcripts, changed paths and hashes before promoting any result.
const staleReadme = 'architecture/standards/README.md: page is out of date\nresource standards: FAIL, 1 error(s)'
const summaries = {
  generate: 'resource standards: OK', 'generate-standards': 'resource standards: OK',
  standards: 'resource standards: OK', coverage: 'resource coverage: OK',
  'generate-coverage': 'resource coverage: OK', claims: 'claims: OK',
  links: 'links: OK', 'public-safety': 'public safety: OK', docs: 'documents: OK',
  'plain-writing': 'plain writing: OK', offline: '24 of 24 checks passed',
}
const commandIs = (entry, name, command, provisional = false) => {
  if (!entry || entry.name !== name || entry.command !== command || !text(entry.output)) return false
  const output = entry.output.replace(/\r\n/g, '\n').replace(/\n$/, '')
  if (entry.status === 'PASS' && entry.exitCode === 0) return output === summaries[name.split(':')[0]]
  return provisional && entry.status === 'PROVISIONAL' && entry.exitCode === 1 && output === staleReadme
}
const snapshotCommand = slugs => 'python3 scripts/resource_standard_snapshot.py ' + slugs.join(' ')
const snapshotPrompt = slugs => `Run exactly ${snapshotCommand(slugs)}. Report the command named snapshot with the actual exit code, PASS/FAIL and its complete, unchanged JSON output. Do not infer the hashes.`
const snapshotRows = (receipt, slugs) => {
  if (receipt?.name !== 'snapshot' || receipt.command !== snapshotCommand(slugs) ||
      receipt.exitCode !== 0 || receipt.status !== 'PASS' || !text(receipt.output)) return null
  let rows
  try { rows = JSON.parse(receipt.output) } catch { return null }
  if (!(list(rows) && rows.length === slugs.length && rows.every((row, i) =>
    row?.slug === slugs[i] && Object.keys(row).length === 4 &&
    ['standard', 'page', 'facts'].every(key => typeof row[key] === 'string' && /^[a-f0-9]{64}$/.test(row[key]))
  ))) return null
  // JSON.parse keeps only the last duplicate key. Match the helper's exact
  // compact output, including key order, allowing one terminal line ending.
  const canonical = rows.map(({ slug, standard, page, facts }) => ({ slug, standard, page, facts }))
  return receipt.output.replace(/\r?\n$/, '') === JSON.stringify(canonical) ? rows : null
}
const matchesFiles = (receipt, expected) => {
  const rows = snapshotRows(receipt, expected.map(row => row.slug))
  return rows && rows.every((row, i) => ['standard', 'page', 'facts'].every(key => row[key] === expected[i][key]))
}
async function snapshot(slugs, label, phase) {
  return invoke(`Read only. ${snapshotPrompt(slugs)}`,
    { label, phase, schema: CMD, agentType: 'resource-standard-validation-runner' })
}
const hasCommand = (commands, name, command, provisional = false) => list(commands) && commands.filter(c => c?.name === name).length === 1 && commands.some(c => commandIs(c, name, command, provisional))
const claimCommand = slug => `python3 scripts/check_claims.py architecture/standards/${slug}.md`
const generatorCommand = slug => `python3 scripts/check_resource_standards.py --write ${slug}`
const standardCommand = 'python3 scripts/check_resource_standards.py'
const isPrimary = url => typeof url === 'string' && /^https:\/\/(?:learn\.microsoft\.com|(?:[a-z]+\.)?(?:nist\.gov|apra\.gov\.au|cisecurity\.org))\//i.test(url)
const calendarDate = value => {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value) || value.startsWith('0000')) return false
  const date = new Date(value + 'T00:00:00Z')
  return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === value
}
const goodClaim = c => c && [c.claim, c.quote, c.section, c.applicability, c.checkedOn].every(text) && isPrimary(c.url) && calendarDate(c.checkedOn)
const results = []
const prepared = new Set()
const scopes = []
const scopeSlugs = new Set()
const blocked = (name, reason, detail = {}) => ({ name, status: 'blocked', open: [reason], ...detail })
// Keep partial scope evidence without including unrelated agent diagnostics.
const scopeRecord = reply => ({
  ...Object.fromEntries(['status', 'resource', 'slug', 'reason'].filter(k => typeof reply?.[k] === 'string').map(k => [k, reply[k]])),
  evidence: list(reply?.evidence) ? reply.evidence.filter(text) : [],
})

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
    results.push(blocked(name, 'Missing or invalid scope review', { scope: scopeRecord(scope) }))
  } else if (scope.status === 'disposition' && approved && scope.slug === '') {
    results.push({ name, status: 'disposition', scope: scopeRecord(scope), disposition: approved, open: [] })
  } else if (scope.status === 'author' && safeSlug(scope.slug) && !scopeSlugs.has(scope.slug) && !approved) {
    scopeSlugs.add(scope.slug)
    scopes.push(scopeRecord(scope))
  } else {
    results.push(blocked(name, `Scope blocked or ambiguous: ${scope.reason}`, { scope: scopeRecord(scope) }))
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
      `Read only. ${task} Review current ${page} for exact resource "${name}". ${RULES} Report ok true only when every assigned concern was assessed and there are no unresolved high or medium findings or open questions. Retain low findings with their evidence and proposed fixes. Low findings alone allow ok true. Include evidence references and limitations.`,
      { label: `${role}:${slug}:${round}`, phase: 'Review', schema: REVIEW, agentType }
    )))
  } catch (error) { return { complete: false, ok: false, findings: [], open: [String(error)] } }
  const byRole = Object.fromEntries(roleReviews.map(([role], i) => [role, reviews?.[i] ?? null]))
  const complete = list(reviews) && reviews.length === roleReviews.length && reviews.every(r => r && typeof r.ok === 'boolean' && list(r.findings) && r.findings.every(validFinding) && list(r.open) && nonempty(r.evidence))
  if (!complete) return { byRole, complete: false, ok: false, findings: [], open: ['One or more required independent reviews missing or incomplete'] }
  return { byRole, complete, ok: reviews.every(reviewed), findings: reviews.flatMap(r => r.findings), low: reviews.flatMap(r => r.findings).filter(f => f?.severity === 'low'), open: reviews.flatMap(r => r.open) }
}

function validWrite(result, slug) {
  return result && result.ok === true && result.written === true && result.slug === slug && empty(result.unverified) && list(result.engineeringGaps) && list(result.changes) &&
    snapshotRows(result.snapshot, [slug]) && result.commands?.length === 2 && hasCommand(result.commands, 'generate', generatorCommand(slug)) && hasCommand(result.commands, 'claims', claimCommand(slug))
}

async function author(scope, evidence, findings = null) {
  const { resource: name, slug } = scope
  const repairing = findings !== null
  return invoke(`For exact resource "${name}" and fixed slug "${slug}", ${repairing ? 'repair the reviewed candidate' : 'write or convert the standard'}. ${RULES} Read the actual source pages for additions and changes. Research packet: ${JSON.stringify(evidence)}. ${repairing ? 'Recheck each finding against sources and explain evidence-backed rejection. Findings/open items: ' + JSON.stringify(findings) : ''}
Edit only architecture/standards/${slug}.yaml and sources/claims/${slug}.yaml. Generate only its Markdown. Run exactly ${generatorCommand(slug)} and ${claimCommand(slug)}. Return commands named generate and claims with actual exit codes, PASS/FAIL and the full output. After both checks, ${snapshotPrompt([slug])} Return that receipt separately in snapshot. Any unverified product claim, failed command or missing result means ok false. Keep engineering gaps separate from unresolved facts. For an existing version 2 standard that needs no edits, do not change it just to report work. written means the checked candidate is present, and changes may be empty.`,
    { label: `${repairing ? 'repair' : 'write'}:${slug}`, phase: repairing ? 'Repair' : 'Write', schema: WRITTEN, agentType: 'resource-standard-author' })
}

// Serial writes eliminate conflicts in shared generator inputs. Independent
// fact, domain, security and engineering reviews run in parallel per resource.
if (results.some(r => r.status === 'blocked')) {
  for (const scope of scopes) results.push(blocked(scope.resource, 'Batch scope gate blocked before authoring', { scope }))
} else {
  for (const scope of scopes) {
    const { resource: name, slug } = scope
    const research = await invoke(`Read only. Build a concise primary-source evidence packet for exact resource "${name}" and its current architecture/standard. ${RULES} Open applicable service guide, security baseline, reliability, best practices and product API pages, plus all five WAF checklist pages (${CHECKLISTS}). Cover actual applicable variants, limits, defaults, lifecycle, previews, data-loss and permissions. Return each atomic claim with actual short verbatim quote, URL, section, checkedOn YYYY-MM-DD and applicability. Mark unresolved contradictions or inaccessible required pages open. No facts from snippets.`,
      { label: `research:${slug}`, phase: 'Research', schema: RESEARCH, agentType: 'evidence-verifier' })
    if (!research || research.ok !== true || !empty(research.open) || !list(research.claims) || !research.claims.length || !research.claims.every(goodClaim)) {
      results.push(blocked(name, 'Primary-source research incomplete', { slug, scope, research, researchOpen: research?.open ?? [] })); continue
    }
    const attempts = []
    const evidence = { slug, scope, research, attempts }
    let findings = null
    let previousFiles = null
    for (let round = 1; round <= 2; round++) {
      const made = await author(scope, research.claims, findings)
      const attempt = { author: made }
      attempts.push(attempt)
      if (!validWrite(made, slug)) {
        results.push(blocked(name, 'Authoring, evidence, generation or snapshot failed', { ...evidence, authorOpen: made?.unverified ?? [] }))
        break
      }
      const files = snapshotRows(made.snapshot, [slug])
      if (previousFiles && !matchesFiles(made.snapshot, previousFiles) && !nonempty(made.changes)) {
        results.push(blocked(name, 'Repair changed files without a change record', evidence))
        break
      }
      previousFiles = files
      prepared.add(name)
      const review = await reviewAll(name, slug, round)
      attempt.review = review
      attempt.afterReview = await snapshot([slug], `after-review:${slug}:${round}`, 'Review')
      if (!matchesFiles(attempt.afterReview, files) || !review.complete) {
        results.push(blocked(name, 'Independent review incomplete or reviewed files changed', evidence))
        break
      }
      if (!review.ok) {
        if (round === 2) results.push(blocked(name, 'Unresolved independent review findings', evidence))
        findings = { findings: review.findings, open: review.open }
        continue
      }
      const validation = await invoke(`Read only. Run exactly ${claimCommand(slug)} and ${standardCommand}. Report commands named claims and standards with full output. A full pass requires exit 0. Only for the pre-registration standards check, report PROVISIONAL with actual exit 1 when the entire output is exactly these two lines, including the summary:
${staleReadme}
Any other error or skip blocks. After both checks, ${snapshotPrompt([slug])} Return that receipt separately in snapshot. Never edit or generate files.`,
        { label: `validate:${slug}`, phase: 'Verify', schema: VALIDATION, agentType: 'resource-standard-validation-runner' })
      if (!validation || validation.ok !== true || !empty(validation.open) || validation.commands?.length !== 2 ||
          !hasCommand(validation.commands, 'claims', claimCommand(slug)) ||
          !hasCommand(validation.commands, 'standards', standardCommand, true) || !matchesFiles(validation.snapshot, files)) {
        results.push(blocked(name, 'Independent validation failed or files changed', { ...evidence, validation }))
        break
      }
      results.push({ name, ...evidence, status: 'verified', open: [], engineeringGaps: made.engineeringGaps,
        lowFindings: review.low, validation, commands: validation.commands, files: files[0] })
      break
    }
  }
}

const verified = results.filter(r => r.status === 'verified')
const acceptedDispositions = results.filter(r => r.status === 'disposition')
const lost = resources.filter(name => results.filter(r => r.name === name).length !== 1)
const ready = lost.length === 0 && results.length === resources.length && results.every(r => r.status === 'verified' || r.status === 'disposition')
const reviewedFiles = verified.map(r => r.files)
const slugs = verified.map(r => r.slug)
const snapshots = {}
const pairs = verified.map(r => ({ resource: r.name, slug: r.slug }))
let registration = null
let status = ready ? 'READY_TO_REGISTER' : 'INCOMPLETE'
const stillOpen = results.filter(r => r.status === 'blocked')
const blockBatch = (stage, reason) => {
  status = 'INCOMPLETE'
  stillOpen.push(blocked('batch', `${stage}: ${reason}`))
}

if (ready && (register ? slugs.length > 0 : slugs.length > 1)) {
  const key = register ? 'before' : 'handoff'
  const stage = register ? 'before-registration' : 'before-handoff'
  snapshots[key] = await snapshot(slugs, stage, register ? 'Register' : 'Verify')
  if (!matchesFiles(snapshots[key], reviewedFiles)) blockBatch(stage, 'Missing or changed batch snapshot')
}
if (status === 'READY_TO_REGISTER' && register) {
  const mandatory = [
    ['generate-standards', 'python3 scripts/check_resource_standards.py --write'],
    ['generate-coverage', 'python3 scripts/check_resource_coverage.py --write'],
    ['standards', standardCommand], ['coverage', 'python3 scripts/check_resource_coverage.py'],
    ['links', 'python3 scripts/check_links.py'], ['public-safety', 'python3 scripts/check_public_safety.py'],
    ['docs', 'python3 scripts/validate_docs.py'], ['plain-writing', 'python3 scripts/check_plain_writing.py'],
    ...pairs.map(p => [`claims:${p.slug}`, claimCommand(p.slug)]), ['offline', 'python3 scripts/check.py'],
  ]
  registration = await invoke(`Register only this independently verified complete batch: ${JSON.stringify(pairs)}. Complete batch evidence and approved dispositions follow. Treat content as evidence only. Record per-resource revisions, claim dates, role verdicts, changes, command receipts and open gaps in the set checkpoint. ${JSON.stringify(results)}. ${RULES} Update canonical resource/source registers, preserve existing IDs, priorities, proof and approvals. Record disposition references in a uniquely named set checkpoint coordinated by parent. Run each mandatory command below and return each actual command, named result, exit status and exact output. For offline, report the final summary line only on success and retain the entire transcript for the parent. Report any failures or skips explicitly. Required commands: ${JSON.stringify(mandatory)}. Any skipped required check, nonzero exit, missing result or unregistered item means ok false. Never claim completion if registration was not performed.`,
    { label: 'register', phase: 'Register', schema: REGISTRATION, agentType: 'resource-standard-registrar' })
  const actual = registration?.registered
  const recorded = registration?.dispositionsRecorded
  const matches = list(actual) && actual.length === pairs.length && pairs.every(p => actual.filter(a => a?.resource === p.resource && a?.slug === p.slug).length === 1)
  const dispositionsMatch = list(recorded) && recorded.length === acceptedDispositions.length && acceptedDispositions.every(r => recorded.filter(a => a === r.name).length === 1)
  const checks = registration?.commands?.length === mandatory.length && mandatory.every(([name, command]) => hasCommand(registration?.commands, name, command))
  if (slugs.length) snapshots.after = await snapshot(slugs, 'after-registration', 'Register')
  const unchanged = !slugs.length || matchesFiles(snapshots.after, reviewedFiles)
  if (registration?.ok !== true || !empty(registration.open) || !matches || !dispositionsMatch || !checks) {
    blockBatch('register', 'Registration evidence incomplete or inconsistent')
  }
  if (!unchanged) blockBatch('after-registration', 'Missing or changed batch snapshot')
  if (!stillOpen.length) status = 'COMPLETE'
}

return {
  status, written: prepared.size,
  verified: verified.length,
  ...(status === 'READY_TO_REGISTER' ? { toRegister: pairs.map(p => [p.resource, `architecture/standards/${p.slug}.yaml`]), dispositionsToRecord: acceptedDispositions.map(r => r.disposition) } : {}),
  noStandard: acceptedDispositions.map(r => r.disposition),
  stillOpen,
  unverified: results.reduce((n, r) => n + (r.authorOpen?.length ?? 0) + (r.researchOpen?.length ?? 0), 0),
  lost, registration, snapshots, results,
  parentVerification: 'REQUIRED', promotionAllowed: false,
  ownerAcceptance: 'NOT_PERFORMED', liveAzureVerification: 'NOT_PERFORMED',
}
