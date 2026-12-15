// Exercise the workflow body offline with simulated agent replies.
const { test } = require('node:test')
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { resolve } = require('node:path')
const source = readFileSync(resolve(__dirname, '../../../.claude/workflows/reference-architecture.js'), 'utf8')
const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor
const execute = new AsyncFunction('args', 'parallel', 'agent', 'phase', 'log',
  source.replace('export const meta', 'const meta'))

async function run(problem, pattern = false) {
  const document = pattern ? 'architecture/patterns/integration/private-event-hubs.md'
    : 'architecture/reference-architectures/security/platform-identity-access.md'
  let allowed = false
  const agent = async (prompt, { label }) => {
    if (problem === 'missing review' && label === 'review:security') return null
    if (label.startsWith('review:')) {
      const finding = { document, severity: 'medium', where: 'Recovery', problem: 'No owner', fix: 'Name owner' }
      return {
        findings: label === 'review:architect' && ['closed', 'omitted', 'open', 'wrong id'].includes(problem) ? [finding] : [],
        not_checked: label === 'review:facts' && problem === 'unchecked' ? ['Source unavailable'] : [],
      }
    }
    if (label === 'sources') return { verdicts: [{
      document: problem === 'wrong document' ? 'other.md' : document,
      limitations: problem === 'unsupported' ? ['Unsupported claim'] : [],
      cited: ['source'], opened: problem === 'unopened' ? [] : ['source'],
      verdict: problem === 'partial' ? 'PARTIAL' : 'VERIFIED',
    }] }
    if (label === 'accept') {
      allowed = prompt.includes('--accept <document>')
      return { checks: problem === 'missing acceptance' ? [] :
        [{ command: 'python scripts/check_pattern_standards.py', exit_code: 0, output: 'OK' }] }
    }
    if (label === 'verify' || label === 'quotes') {
      const checks = prompt.split('\n').filter(line => line.startsWith('python scripts/')).map(command => ({
        command, exit_code: 0, output: 'OK',
      }))
      if (problem === 'missing check' && label === 'verify') checks.shift()
      if (problem === 'empty quotes' && label === 'quotes') checks.length = 0
      if (problem === 'failed check' && label === 'verify') checks[0].exit_code = 1
      if (problem === 'wrong arguments' && label === 'verify') checks.at(-1).command += ' other.md'
      return { checks, still_open: [], resolutions: ['closed', 'wrong id', 'open'].includes(problem)
        ? [{ id: problem === 'wrong id' ? 'unknown' : 'architect-1', resolved: problem !== 'open', evidence: 'Recovery names the operator' }] : [] }
    }
    return { summary: 'Simulated', unresolved: label === problem ? ['Unverified'] : [] }
  }
  const result = await execute({ documents: [document] }, jobs => Promise.all(jobs.map(job => job())), agent, () => {}, () => {})
  return { result, allowed }
}

for (const pattern of [false, true]) {
  for (const problem of ['clean', 'closed', 'research:1', 'write:1', 'fix:1', 'register', 'unchecked',
    'missing review', 'omitted', 'open', 'wrong id', 'partial', 'wrong document', 'unopened', 'unsupported', 'missing check',
    'empty quotes', 'failed check', 'wrong arguments', ...(pattern ? ['register:scripts', 'missing acceptance'] : [])]) {
    test(`${pattern ? 'pattern' : 'architecture'} / ${problem}`, async () => {
      const { result, allowed } = await run(problem, pattern)
      const clean = ['clean', 'closed'].includes(problem)
      assert.equal(result.status, clean ? 'COMPLETE' : 'INCOMPLETE')
      if (pattern) assert.equal(allowed, clean || problem === 'missing acceptance')
    })
  }
}

test('reject a baseline outside the expected sibling path format before calling agents', async () => {
  await assert.rejects(execute({
    documents: ['architecture/reference-architectures/security/platform-identity-access.md'],
    baseline: '../base extra',
  }), /sibling checkout/)
})
