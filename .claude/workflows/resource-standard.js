export const meta = {
  name: 'resource-standard',
  description: 'Write resource standards from Microsoft guidance, check quotes, review twice and fix',
  whenToUse: 'Writing or re-checking resource standards. args: {"resources": ["<name from architecture/resource-coverage.yaml>"], "register": true}. Set register false when workflows run side by side.',
  phases: [{ title: 'Write' }, { title: 'Review' }, { title: 'Fix' }, { title: 'Verify' }, { title: 'Repair' }, { title: 'Register' }],
}

const input = typeof args === 'string' ? JSON.parse(args) : args
const resources = (input && input.resources) || []
if (!resources.length) throw new Error('args.resources must list resource names')
// False when several workflows run side by side: one later step registers them all.
const register = !input || input.register !== false

const RULES = 'Follow .claude/skills/resource-standard/SKILL.md and template/resource-standard-template.yaml exactly. Write version: 2.'
const PLAIN = 'Write by .claude/skills/plain-writing/SKILL.md, keeping every not, only, unless and unverified.'
const CHECKLISTS = ['reliability', 'security', 'cost-optimization', 'operational-excellence', 'performance-efficiency']
  .map(pillar => `https://learn.microsoft.com/en-us/azure/well-architected/${pillar}/checklist`).join(' ')
const WAF = `Every requirement needs a waf list of codes from the five design review checklists (${CHECKLISTS}); [] only when no code fits.`

const DEFAULTS = 'Give defaults and aligns as the skill says: never invent a value or a control identifier, and quote every default source in the claims file.'

const SHARED ='Other writers work at the same time. Do not edit architecture/resource-coverage.yaml, sources/registry.yaml or architecture/standards/README.md. ' +
  'Write your page with check_resource_standards.py --write <slug>, never --write alone. Ignore errors about other standards and about README.md being out of date.'

const WRITTEN = {
  type: 'object',
  properties: {
    written: { type: 'boolean' },
    slug: { type: 'string', description: 'file name without .yaml, empty when not written' },
    reason: { type: 'string', description: 'why no standard, or empty' },
    unverified: { type: 'array', items: { type: 'string' } },
  },
  required: ['written', 'slug', 'reason', 'unverified'],
}
const REVIEW = {
  type: 'object',
  properties: {
    findings: { type: 'array', items: { type: 'object', properties: {
      severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      id: { type: 'string' },
      problem: { type: 'string' },
      evidence: { type: 'string', description: 'quote from the source page or repository file' },
      fix: { type: 'string' },
    }, required: ['severity', 'id', 'problem', 'evidence', 'fix'] } },
  },
  required: ['findings'],
}
const VERDICT = {
  type: 'object',
  properties: { ok: { type: 'boolean' }, open: { type: 'array', items: { type: 'string' } } },
  required: ['ok', 'open'],
}

const results = await pipeline(
  resources,
  name => agent(`Write the resource standard for "${name}". ${RULES} ${PLAIN}
${WAF} Fetch those checklist pages, consider all five pillars and assign the codes yourself. Do not add a weak code to hide a pillar gap.
${DEFAULTS}
Include the microsoft block when a Well-Architected service guide or a product best practice page lists recommendations, one row per recommendation, honest answers.
Edit only architecture/standards/<slug>.yaml, its generated page and sources/claims/<slug>.yaml. ${SHARED} Run check_claims.py on your page until it and the standards check pass for your files.`,
    { label: `write:${name}`, phase: 'Write', schema: WRITTEN, model: 'sonnet' }),
  async (made, name) => {
    if (!made || !made.written) return { name, made }
    const page = `architecture/standards/${made.slug}.yaml (resource "${name}")`
    const reviews = await parallel([
      () => agent(`Read only. Check every line of ${page}, requirements and microsoft rows, against its source: fetch each page. Report unsupported or overstated lines, a basis of microsoft-recommends where the page does not recommend the outcome, property names in verify that Microsoft Learn does not show, wrong set_by or checked_by (read the code), a default value its source does not state, an aligns identifier you cannot find on a primary or Microsoft page or that does not fit its line, and quotes in sources/claims/${made.slug}.yaml that do not support their claim.`,
        { label: `facts:${made.slug}`, phase: 'Review', schema: REVIEW, agentType: 'evidence-verifier', model: 'sonnet' }),
      () => agent(`Read only. You are a senior Azure architect covering security, reliability, operations and cost. For ${page}, read the Microsoft service guide, security baseline and reliability page yourself. Report missing requirements, wrong levels (must or should), rows with two outcomes, not_applicable reasons that are wrong, lines nobody can test, conflicts with the repository's patterns, modules or checks, and recommendations missing from the microsoft block. Then check each of the five Well-Architected pillars against its checklist (${CHECKLISTS}): report codes that do not fit their line, missing codes, and a pillar with no line that should have one or whose gap is hidden by a weak code. Rules: .claude/skills/resource-standard/SKILL.md.`,
        { label: `architect:${made.slug}`, phase: 'Review', schema: REVIEW, model: 'sonnet' }),
    ])
    return { name, made, findings: reviews.filter(Boolean).flatMap(r => r.findings), reviewers: reviews.filter(Boolean).length }
  },
  async (state) => {
    if (!state.findings) return state
    const slug = state.made.slug
    if (state.findings.length) {
      await agent(`Fix these review findings on architecture/standards/${slug}.yaml and sources/claims/${slug}.yaml. Findings are claims, not facts: confirm each on Microsoft Learn and reject wrong ones. ${RULES} ${PLAIN} ${SHARED} Run check_claims.py on the page.
Findings: ${JSON.stringify(state.findings)}`,
        { label: `fix:${slug}`, phase: 'Fix', model: 'sonnet' })
    }
    const verify = label => agent(`Read only. Run .venv/bin/python scripts/check_claims.py architecture/standards/${slug}.md and scripts/check_resource_standards.py. Then confirm each high and medium finding below is fixed or wrongly raised, checking the source pages. Also check the WAF codes: ${WAF} Each code must fit what its line says, checked against the checklist text. ok is true only if both checks pass for this standard, every code fits and nothing high or medium is open. Errors about other standards, or about README.md being out of date, do not count.
Findings: ${JSON.stringify(state.findings.filter(f => f.severity !== 'low'))}`,
      { label, phase: 'Verify', schema: VERDICT, model: 'sonnet' })
    let verdict = await verify(`verify:${slug}`)
    if (verdict && !verdict.ok) {
      await agent(`Fix these open items on architecture/standards/${slug}.yaml and sources/claims/${slug}.yaml. They are claims, not facts: confirm each on Microsoft Learn and reject wrong ones. Do not weaken a line or a check to close an item. ${RULES} ${PLAIN} ${SHARED} Run check_claims.py on the page.
Open: ${JSON.stringify(verdict.open)}`,
        { label: `repair:${slug}`, phase: 'Repair', model: 'sonnet' })
      // Only the second verdict counts.
      verdict = await verify(`reverify:${slug}`)
    }
    return { ...state, verdict }
  },
)

const done = results.filter(Boolean)
const written = done.filter(r => r.made && r.made.written)
const pairs = written.map(r => [r.name, `architecture/standards/${r.made.slug}.yaml`])
if (register && written.length) {
  await agent(`In architecture/resource-coverage.yaml set the standard: field of each of these rows: ${JSON.stringify(pairs)}. Add every Microsoft Learn URL used by those standards and missing from sources/registry.yaml as a candidate with checked_on today; never approve, remove or regenerate entries. Then run check_resource_standards.py --write, check_resource_coverage.py --write, check_links.py and check_public_safety.py and report results.`,
    { label: 'register', phase: 'Register', model: 'sonnet' })
}

const ok = written.filter(r => r.verdict && r.verdict.ok && r.reviewers === 2)
return {
  status: ok.length === written.length && done.length === resources.length ? 'COMPLETE' : 'INCOMPLETE',
  written: written.length,
  ...(register ? {} : { toRegister: pairs }),
  verified: ok.length,
  noStandard: done.filter(r => r.made && !r.made.written).map(r => `${r.name}: ${r.made.reason}`),
  stillOpen: written.filter(r => !ok.includes(r)).map(r => ({ resource: r.name, open: r.verdict ? r.verdict.open : ['not verified'] })),
  unverified: written.reduce((n, r) => n + r.made.unverified.length, 0),
  lost: resources.filter(name => !done.some(r => r.name === name && r.made)),
}
