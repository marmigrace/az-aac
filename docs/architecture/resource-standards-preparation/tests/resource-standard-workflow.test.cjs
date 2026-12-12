const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');
const { test } = require('node:test');
const assert = require('node:assert/strict');

// Test the candidate workflow's control flow, not an actual model's factual output.
const source = readFileSync(resolve(__dirname, '../.claude/workflows/resource-standard.js'), 'utf8')
  .replace('export const meta', 'const meta');
const cmd = (name, command, exitCode = 0, status = 'PASS', output = 'OK') => ({ name, command, exitCode, status, output });
const claim = slug => `python3 scripts/check_claims.py architecture/standards/${slug}.md`;
const generate = slug => `python3 scripts/check_resource_standards.py --write ${slug}`;
const passReview = () => ({ ok: true, findings: [], open: [], evidence: ['verified test fixture'] });
const names = ['Network fixture', 'Storage fixture'];
const slugs = { [names[0]]: 'network-fixture', [names[1]]: 'storage-fixture' };
const resultFor = (label, args) => {
  const [phase, target, round] = label.split(':');
  const slug = target;
  if (phase === 'scope') return { status: 'author', resource: target, slug: slugs[target], reason: 'fixture scope', evidence: ['coverage row'] };
  if (phase === 'research') return { ok: true, open: [], claims: [{ claim: 'Fixture proposition', url: 'https://learn.microsoft.com/azure/example', quote: 'Fixture quotation', section: 'Fixture', applicability: 'Fixture only', checkedOn: '2026-12-12' }] };
  if (phase === 'write' || phase === 'repair') return { ok: true, written: true, slug, unverified: [], engineeringGaps: ['fixture gap'], changes: ['candidate YAML'], commands: [cmd('generate', generate(slug)), cmd('claims', claim(slug))] };
  if (['facts', 'domain', 'security', 'engineering'].includes(phase)) return passReview();
  if (phase === 'validate') return { ok: true, open: [], commands: [cmd('claims', claim(slug)), cmd('standards', 'python3 scripts/check_resource_standards.py')] };
  if (phase === 'register') return { ok: true, open: [], registered: args.resources.filter(r => !args.approvedDispositions?.some(d => d.resource === r)).map(r => ({ resource: r, slug: slugs[r] })), dispositionsRecorded: (args.approvedDispositions ?? []).map(d => d.resource), commands: [
    cmd('generate-standards', 'python3 scripts/check_resource_standards.py --write'), cmd('generate-coverage', 'python3 scripts/check_resource_coverage.py --write'), cmd('standards', 'python3 scripts/check_resource_standards.py'), cmd('coverage', 'python3 scripts/check_resource_coverage.py'), cmd('links', 'python3 scripts/check_links.py'), cmd('public-safety', 'python3 scripts/check_public_safety.py'), cmd('docs', 'python3 scripts/validate_docs.py'), cmd('plain-writing', 'python3 scripts/check_plain_writing.py'), ...args.resources.filter(r => !args.approvedDispositions?.some(d => d.resource === r)).map(r => cmd(`claims:${slugs[r]}`, claim(slugs[r]))), cmd('offline', 'python3 scripts/check.py'),
  ] };
  throw new Error(`Unexpected label ${label} (${round})`);
};
async function run(args = { resources: [names[0]] }, alter = (label, value) => value) {
  const calls = [];
  const context = { args, agent: async (prompt, options) => { calls.push(options.label); return alter(options.label, resultFor(options.label, args), options); }, parallel: tasks => Promise.all(tasks.map(task => task())) };
  const result = await runInNewContext(`(async () => { ${source}\n })()`, context);
  return { result, calls };
}

test('successful batch registers and verifies all commands', async () => {
  const { result, calls } = await run({ resources: names });
  assert.equal(result.status, 'COMPLETE'); assert.equal(result.verified, 2); assert.equal(result.ownerAcceptance, 'NOT_PERFORMED'); assert.equal(calls.filter(c => c === 'register').length, 1);
});
test('duplicate or oversized batch fails before agents', async () => {
  await assert.rejects(run({ resources: [names[0], names[0]] }), /unique/);
  await assert.rejects(run({ resources: ['a', 'b', 'c', 'd', 'e'] }), /one to four/);
});
test('register false returns provisional handoff, not completion', async () => {
  const { result, calls } = await run({ resources: names, register: false });
  assert.equal(result.status, 'READY_TO_REGISTER'); assert.equal(result.toRegister.length, 2); assert.ok(!calls.includes('register'));
});
test('unapproved no-standard disposition cannot pass', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('scope:') ? { ...r, status: 'disposition', slug: '' } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('explicit approved disposition must be recorded', async () => {
  const input = { resources: [names[0]], approvedDispositions: [{ resource: names[0], kind: 'no-standard', reason: 'Fixture', approvalReference: 'issue/fixture' }] };
  const { result } = await run(input, (l, r) => l.startsWith('scope:') ? { ...r, status: 'disposition', slug: '' } : l === 'register' ? { ...r, dispositionsRecorded: [] } : r);
  assert.equal(result.status, 'INCOMPLETE');
});
test('scope slug collision blocks all authoring', async () => {
  const { result, calls } = await run({ resources: names }, (l, r) => l.startsWith('scope:') ? { ...r, slug: 'same' } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.some(c => c.startsWith('write:')));
});
test('inaccessible research blocks the resource', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('research:') ? { ...r, ok: false, open: ['missing page'] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.some(c => c.startsWith('write:')));
});
test('unverified author claim blocks even if ok true', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('write:') ? { ...r, unverified: ['unsupported limit'] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('missing reviewer is not a passing review', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('facts:') ? null : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('findings require repair and fresh full review', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('domain:') && l.endsWith(':1') ? { ...r, ok: false, findings: [{ severity: 'high', id: 'FIXTURE', problem: 'wrong default', evidence: 'fixture', fix: 'fix' }] } : r);
  assert.equal(result.status, 'COMPLETE'); assert.ok(calls.some(c => c.startsWith('repair:'))); assert.equal(calls.filter(c => c.endsWith(':2')).length, 4);
});
test('unresolved findings after repair block registration', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('domain:') ? { ...r, ok: false, open: ['unsupported'] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('one exact provisional index diagnostic is accepted only pending final full check', async () => {
  const { result } = await run(undefined, (l, r) => l.startsWith('validate:') ? { ...r, commands: [r.commands[0], cmd('standards', 'python3 scripts/check_resource_standards.py', 1, 'PROVISIONAL', 'architecture/standards/README.md: page is out of date')] } : r);
  assert.equal(result.status, 'COMPLETE');
});
test('unexpected validation errors block', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('validate:') ? { ...r, commands: [r.commands[0], cmd('standards', 'python3 scripts/check_resource_standards.py', 1, 'PROVISIONAL', 'missing fact')] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('missing registrar response cannot complete', async () => {
  const { result } = await run(undefined, (l, r) => l === 'register' ? null : r);
  assert.equal(result.status, 'INCOMPLETE');
});
test('missing registrar command result cannot complete', async () => {
  const { result } = await run(undefined, (l, r) => l === 'register' ? { ...r, commands: r.commands.filter(c => c.name !== 'offline') } : r);
  assert.equal(result.status, 'INCOMPLETE');
});
test('skipped applicable offline checks cannot complete', async () => {
  const { result } = await run(undefined, (l, r) => l === 'register' ? { ...r, commands: r.commands.map(c => c.name === 'offline' ? { ...c, output: 'Terraform: SKIPPED' } : c) } : r);
  assert.equal(result.status, 'INCOMPLETE');
});
test('failed resource blocks otherwise verified sibling from registration', async () => {
  const { result, calls } = await run({ resources: names }, (l, r) => l === 'research:storage-fixture' ? { ...r, ok: false } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.equal(result.verified, 1); assert.ok(!calls.includes('register'));
});
test('unchanged existing candidate may pass without gratuitous edits', async () => {
  const { result } = await run(undefined, (l, r) => l.startsWith('write:') ? { ...r, changes: [] } : r);
  assert.equal(result.status, 'COMPLETE');
});
test('malformed command records cannot complete', async () => {
  const { result } = await run(undefined, (l, r) => l === 'register' ? { ...r, commands: [null, ...r.commands.filter(c => c.name !== 'offline')] } : r);
  assert.equal(result.status, 'INCOMPLETE');
});
