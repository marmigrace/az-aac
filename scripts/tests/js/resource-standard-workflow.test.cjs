const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');
const { test } = require('node:test');
const assert = require('node:assert/strict');

// Test the candidate workflow's control flow, not an actual model's factual output.
const source = readFileSync(resolve(__dirname, '../../../.claude/workflows/resource-standard.js'), 'utf8')
  .replace('export const meta', 'const meta');
const summary = name => ({
  generate: 'resource standards: OK', 'generate-standards': 'resource standards: OK',
  standards: 'resource standards: OK', coverage: 'resource coverage: OK',
  'generate-coverage': 'resource coverage: OK', claims: 'claims: OK',
  links: 'links: OK', 'public-safety': 'public safety: OK', docs: 'documents: OK',
  'plain-writing': 'plain writing: OK', offline: '23 of 23 checks passed',
})[name.split(':')[0]];
const cmd = (name, command, exitCode = 0, status = 'PASS', output = summary(name)) => ({ name, command, exitCode, status, output });
const claim = slug => `python3 scripts/check_claims.py architecture/standards/${slug}.md`;
const generate = slug => `python3 scripts/check_resource_standards.py --write ${slug}`;
const passReview = () => ({ ok: true, findings: [], open: [], evidence: ['verified test fixture'] });
const names = ['Network fixture', 'Storage fixture'];
const slugs = { [names[0]]: 'network-fixture', [names[1]]: 'storage-fixture' };
const snapshot = (slugs, hex = 'a') => cmd('snapshot', 'python3 scripts/resource_standard_snapshot.py ' + slugs.join(' '), 0, 'PASS',
  JSON.stringify(slugs.map(slug => ({ slug, standard: hex.repeat(64), page: 'b'.repeat(64), facts: 'c'.repeat(64) }))));
const resultFor = (label, args) => {
  const [phase, target, round] = label.split(':');
  const slug = target;
  if (phase === 'after-review') return snapshot([slug]);
  if (phase === 'before-registration' || phase === 'after-registration' || phase === 'before-handoff') {
    return snapshot(args.resources.filter(r => !args.approvedDispositions?.some(d => d.resource === r)).map(r => slugs[r]));
  }
  if (phase === 'scope') return { status: 'author', resource: target, slug: slugs[target], reason: 'fixture scope', evidence: ['coverage row'] };
  if (phase === 'research') return { ok: true, open: [], claims: [{ claim: 'Fixture proposition', url: 'https://learn.microsoft.com/azure/example', quote: 'Fixture quotation', section: 'Fixture', applicability: 'Fixture only', checkedOn: '2026-12-12' }] };
  if (phase === 'write' || phase === 'repair') return { ok: true, written: true, slug, snapshot: snapshot([slug]), unverified: [], engineeringGaps: ['fixture gap'], changes: ['candidate YAML'], commands: [cmd('generate', generate(slug)), cmd('claims', claim(slug))] };
  if (['facts', 'domain', 'security', 'engineering'].includes(phase)) return passReview();
  if (phase === 'validate') return { snapshot: snapshot([slug]), ok: true, open: [], commands: [cmd('claims', claim(slug)), cmd('standards', 'python3 scripts/check_resource_standards.py')] };
  if (phase === 'register') return { ok: true, open: [], registered: args.resources.filter(r => !args.approvedDispositions?.some(d => d.resource === r)).map(r => ({ resource: r, slug: slugs[r] })), dispositionsRecorded: (args.approvedDispositions ?? []).map(d => d.resource), commands: [
    cmd('generate-standards', 'python3 scripts/check_resource_standards.py --write'), cmd('generate-coverage', 'python3 scripts/check_resource_coverage.py --write'), cmd('standards', 'python3 scripts/check_resource_standards.py'), cmd('coverage', 'python3 scripts/check_resource_coverage.py'), cmd('links', 'python3 scripts/check_links.py'), cmd('public-safety', 'python3 scripts/check_public_safety.py'), cmd('docs', 'python3 scripts/validate_docs.py'), cmd('plain-writing', 'python3 scripts/check_plain_writing.py'), ...args.resources.filter(r => !args.approvedDispositions?.some(d => d.resource === r)).map(r => cmd(`claims:${slugs[r]}`, claim(slugs[r]))), cmd('offline', 'python3 scripts/check.py'),
  ] };
  throw new Error(`Unexpected label ${label} (${round})`);
};
async function run(args = { resources: [names[0]] }, alter = (label, value) => value) {
  const calls = [];
  const context = { args, agent: async (prompt, options) => { calls.push(options.label); return alter(options.label, resultFor(options.label, args), options, prompt); }, parallel: tasks => Promise.all(tasks.map(task => task())) };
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
  assert.equal(result.status, 'COMPLETE'); assert.ok(calls.some(c => c.startsWith('repair:'))); assert.equal(calls.filter(c => /^(facts|domain|security|engineering):[^:]+:2$/.test(c)).length, 4);
});
test('unresolved findings after repair block registration', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('domain:') ? { ...r, ok: false, open: ['unsupported'] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('one exact provisional index diagnostic is accepted only pending final full check', async () => {
  const { result } = await run(undefined, (l, r) => l.startsWith('validate:') ? { ...r, commands: [r.commands[0], cmd('standards', 'python3 scripts/check_resource_standards.py', 1, 'PROVISIONAL', 'architecture/standards/README.md: page is out of date\nresource standards: FAIL, 1 error(s)')] } : r);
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

// Regression tests for defects found while checking the candidate against the real scripts.
const STALE = 'architecture/standards/README.md: page is out of date';
const provisional = output => (l, r) => l.startsWith('validate:') ? { ...r, commands: [r.commands[0], cmd('standards', 'python3 scripts/check_resource_standards.py', 1, 'PROVISIONAL', output)] } : r;
test('regression: the stale-index diagnostic plus another error still blocks', async () => {
  const { result, calls } = await run(undefined, provisional(`${STALE}\narchitecture/standards/key-vault.yaml: missing topic\nresource standards: FAIL, 2 error(s)`));
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('regression: the stale-index diagnostic with a wrong summary line blocks', async () => {
  const { result } = await run(undefined, provisional(`${STALE}\nresource standards: FAIL, 3 error(s)`));
  assert.equal(result.status, 'INCOMPLETE');
});
test('regression: low findings alone do not block and are carried to the handover', async () => {
  const low = [{ severity: 'low', id: 'FIXTURE-LOW', problem: 'wording', evidence: 'fixture', fix: 'tidy' }];
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('domain:') ? { ...r, findings: low } : r);
  assert.equal(result.status, 'COMPLETE'); assert.ok(!calls.some(c => c.startsWith('repair:')));
  assert.equal(result.results[0].lowFindings.length, 1);
});
test('regression: a high or medium finding blocks even when the reviewer says ok', async () => {
  for (const severity of ['high', 'medium']) {
    const f = [{ severity, id: 'FIXTURE', problem: 'wrong', evidence: 'fixture', fix: 'fix' }];
    const { result, calls } = await run(undefined, (l, r) => l.startsWith('security:') ? { ...r, ok: true, findings: f } : r);
    assert.equal(result.status, 'INCOMPLETE', severity); assert.ok(!calls.includes('register'));
  }
});
test('incomplete review: a reviewer with no evidence is not a pass', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('engineering:') ? { ...r, evidence: [] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('unsupported claim: research from a non-primary source blocks authoring', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('research:') ? { ...r, claims: [{ ...r.claims[0], url: 'https://example.com/blog' }] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.some(c => c.startsWith('write:')));
});
test('failed validation: a failing claims check blocks completion', async () => {
  const { result, calls } = await run(undefined, (l, r) => l.startsWith('validate:') ? { ...r, commands: [cmd('claims', claim('network-fixture'), 1, 'FAIL', 'claims: FAIL'), r.commands[1]] } : r);
  assert.equal(result.status, 'INCOMPLETE'); assert.ok(!calls.includes('register'));
});
test('failed validation: a registrar that says ok but reports a failing exit code blocks', async () => {
  const { result } = await run(undefined, (l, r) => l === 'register' ? { ...r, commands: r.commands.map(c => c.name === 'offline' ? { ...c, exitCode: 1, status: 'FAIL' } : c) } : r);
  assert.equal(result.status, 'INCOMPLETE');
});

test('evidence, review roles and revisions reach both the registrar and the handover', async () => {
  let handoff;
  const { result } = await run(undefined, (label, reply, options, prompt) => {
    if (label === 'register') handoff = prompt;
    return label.startsWith('facts:') ? { ...reply, evidence: ['independent source evidence'] } : reply;
  });
  assert.equal(result.status, 'COMPLETE');
  assert.equal(result.parentVerification, 'REQUIRED');
  assert.equal(result.promotionAllowed, false);
  for (const value of ['Fixture quotation', '2026-12-12', 'independent source evidence', 'candidate YAML',
    generate('network-fixture'), 'a'.repeat(64), 'b'.repeat(64), 'c'.repeat(64)]) {
    assert.ok(handoff.includes(value), value);
    assert.ok(JSON.stringify(result.results).includes(value), value);
  }
  assert.deepEqual(Object.keys(result.results[0].attempts[0].review.byRole).sort(), ['domain', 'engineering', 'facts', 'security']);
});
test('a register:false handover keeps evidence and both versions of a repaired candidate', async () => {
  const { result } = await run({ resources: [names[0]], register: false }, (l, r) => {
    if (l.startsWith('domain:') && l.endsWith(':1')) return { ...r, ok: false, open: ['fix the limit'] };
    if (l.startsWith('write:')) return { ...r, snapshot: snapshot(['network-fixture'], 'd') };
    if (l === 'after-review:network-fixture:1') return snapshot(['network-fixture'], 'd');
    return r;
  });
  assert.equal(result.status, 'READY_TO_REGISTER');
  const [first, second] = result.results[0].attempts;
  assert.equal(first.review.byRole.domain.open[0], 'fix the limit');
  assert.equal(first.author.snapshot.output, first.afterReview.output);
  assert.notEqual(first.afterReview.output, second.afterReview.output);
  assert.equal(second.afterReview.output, result.results[0].validation.snapshot.output);
  assert.equal(result.results[0].research.claims[0].checkedOn, '2026-12-12');
});
test('contradictory, incomplete or unexpected command receipts block at every gate', async () => {
  for (const [stage, command, output] of [
    ['write', 'claims', 'claims: FAIL, 1 error(s)'],
    ['write', 'generate', 'resource coverage: OK'],
    ['validate', 'claims', 'claims: FAIL, 1 error(s)\nclaims: OK'],
    ['validate', 'standards', 'resource standards: OK ...'],
    ['register', 'offline', '22 of 23 checks passed'],
    ['register', 'offline', 'SKIPPED: OPA policy tests\n23 of 23 checks passed'],
    ['register', 'offline', '1 of 1 checks passed'],
    ['register', 'claims:network-fixture', 'claims: FAIL, 1 error(s)'],
    ['register', 'docs', 'OK'],
  ]) {
    const { result } = await run(undefined, (label, r) => label.split(':')[0] === stage
      ? { ...r, commands: r.commands.map(c => c.name === command ? { ...c, output } : c) } : r);
    assert.equal(result.status, 'INCOMPLETE', output);
  }
});
test('unknown additional commands cannot be hidden alongside successful commands', async () => {
  const { result } = await run(undefined, (l, r) => l === 'register'
    ? { ...r, commands: [...r.commands, cmd('extra', 'unexpected', 1, 'FAIL', 'failed')] } : r);
  assert.equal(result.status, 'INCOMPLETE');
});
test('single-line provisional output and unexpected exits are never provisional success', async () => {
  const one = await run(undefined, provisional(STALE));
  assert.equal(one.result.status, 'INCOMPLETE');
  const two = await run(undefined, (l, r) => l.startsWith('validate:') ? { ...r, commands: [r.commands[0],
    cmd('standards', 'python3 scripts/check_resource_standards.py', 2, 'PROVISIONAL', STALE + '\nresource standards: FAIL, 1 error(s)')] } : r);
  assert.equal(two.result.status, 'INCOMPLETE');
});
test('a missing or changed snapshot blocks at each handoff', async () => {
  for (const stage of ['write', 'after-review', 'validate', 'before-registration', 'after-registration']) {
    for (const bad of [null, snapshot(['network-fixture'], 'd')]) {
      const { result, calls } = await run(undefined, (l, r) => {
        if (l.split(':')[0] !== stage) return r;
        return ['write', 'validate'].includes(stage) ? { ...r, snapshot: bad } : bad;
      });
      assert.equal(result.status, 'INCOMPLETE', stage);
      if (stage !== 'after-registration') assert.ok(!calls.includes('register'));
    }
  }
});
test('invalid hashes, wrong subjects, duplicate slugs and partial batch snapshots fail closed', async () => {
  const good = snapshot(['network-fixture']);
  for (const bad of [
    { ...good, output: 'not JSON' }, { ...good, exitCode: 1 }, { ...good, status: 'FAIL' },
    { ...good, output: good.output.replace('a'.repeat(64), 'bad') },
    { ...good, output: good.output.replace('network-fixture', 'other') },
    { ...good, output: good.output.replace('facts', 'unknown') },
  ]) {
    const { result } = await run(undefined, (l, r) => l.startsWith('write:') ? { ...r, snapshot: bad } : r);
    assert.equal(result.status, 'INCOMPLETE');
  }
  for (const slugs of [['network-fixture'], ['network-fixture', 'network-fixture']]) {
    const { result, calls } = await run({ resources: names }, (l, r) => l === 'before-registration'
      ? { ...r, output: snapshot(slugs).output } : r);
    assert.equal(result.status, 'INCOMPLETE');
    assert.ok(!calls.includes('register'));
  }
});
test('no snapshot is requested for an approved disposition with no candidate files', async () => {
  const input = { resources: [names[0]], approvedDispositions: [{ resource: names[0], kind: 'reuse', reason: 'Fixture', approvalReference: 'issue/fixture' }] };
  const { result, calls } = await run(input, (l, r) => l.startsWith('scope:') ? { ...r, status: 'disposition', slug: '' } : r);
  assert.equal(result.status, 'COMPLETE');
  assert.deepEqual(calls, ['scope:Network fixture', 'register']);
});
test('a failed research gate retains the scope and the incomplete evidence packet', async () => {
  const { result } = await run(undefined, (l, r) => l.startsWith('research:') ? { ...r, ok: false, open: ['unavailable section'] } : r);
  assert.equal(result.status, 'INCOMPLETE');
  assert.equal(result.results[0].scope.reason, 'fixture scope');
  assert.equal(result.results[0].research.claims[0].quote, 'Fixture quotation');
  assert.equal(result.results[0].research.open[0], 'unavailable section');
});
test('malformed low findings block review even when the reviewer reports ok', async () => {
  const finding = { severity: 'low', id: 'FIXTURE', problem: 'wording', evidence: 'fixture', fix: 'tidy' };
  for (const field of ['id', 'problem', 'evidence', 'fix']) {
    const { result, calls } = await run(undefined, (l, r) => l.startsWith('security:')
      ? { ...r, findings: [{ ...finding, [field]: ' ' }] } : r);
    assert.equal(result.status, 'INCOMPLETE', field);
    assert.ok(!calls.includes('register'));
  }
});

test('snapshot receipts must match the helper format without duplicate or reordered keys', async () => {
  const good = snapshot(['network-fixture']);
  const [{ slug, standard, page, facts }] = JSON.parse(good.output);
  for (const output of [
    good.output.replace('"facts":', '"facts":"' + 'd'.repeat(64) + '","facts":'),
    JSON.stringify([{ slug, page, standard, facts }]),
    JSON.stringify([{ slug, standard, page, facts }], null, 2),
    good.output + '\n\n',
  ]) {
    const { result } = await run(undefined, (l, r) => l === 'after-registration' ? { ...r, output } : r);
    assert.equal(result.status, 'INCOMPLETE');
  }
  for (const ending of ['\n', '\r\n']) {
    const { result } = await run(undefined, (l, r) => l === 'after-registration'
      ? { ...r, output: good.output + ending } : r);
    assert.equal(result.status, 'COMPLETE');
  }
});

test('a blocked scope keeps the assigned evidence for both resources without unrelated fields', async () => {
  for (const status of ['blocked', 'author']) {
    const { result, calls } = await run({ resources: names }, (l, r) => l === 'scope:Storage fixture'
      ? { ...r, status, reason: status === 'author' ? '' : 'ambiguous', evidence: ['record 2'], debug: 'unrequested' } : r);
    assert.equal(result.status, 'INCOMPLETE');
    assert.equal(result.results.find(r => r.name === names[1]).scope.evidence[0], 'record 2');
    assert.equal(result.results.find(r => r.name === names[0]).scope.slug, 'network-fixture');
    assert.ok(!JSON.stringify(result).includes('unrequested'));
    assert.deepEqual(calls, ['scope:Network fixture', 'scope:Storage fixture']);
  }
});

test('a changed repair must document its changes, even if a single hash differs', async () => {
  for (const field of ['standard', 'page', 'facts']) {
    const [row] = JSON.parse(snapshot(['network-fixture']).output);
    const prior = { ...snapshot([row.slug]), output: JSON.stringify([{ ...row, [field]: 'd'.repeat(64) }]) };
    for (const changes of [[], [' ']]) {
      const { result, calls } = await run(undefined, (l, r) => {
        if (l === 'domain:network-fixture:1') return { ...r, ok: false, open: ['review the setting'] };
        if (l.startsWith('write:')) return { ...r, snapshot: prior };
        if (l === 'after-review:network-fixture:1') return prior;
        if (l.startsWith('repair:')) return { ...r, changes };
        return r;
      });
      assert.equal(result.status, 'INCOMPLETE', field);
      assert.equal(result.results[0].attempts.length, 2);
      assert.ok(!calls.includes('register'));
    }
  }
});

test('research dates must be real calendar dates, including leap days', async () => {
  for (const checkedOn of ['2026-02-31', '2025-02-29', '2026-13-01', '2026-04-31', '2024-02-29']) {
    const { result, calls } = await run(undefined, (l, r) => l.startsWith('research:')
      ? { ...r, claims: [{ ...r.claims[0], checkedOn }] } : r);
    const valid = checkedOn === '2024-02-29';
    assert.equal(result.status, valid ? 'COMPLETE' : 'INCOMPLETE', checkedOn);
    assert.equal(calls.includes('write:network-fixture'), valid);
  }
});

test('registration failures report the blocked stage without copying raw errors into the reason', async () => {
  for (const stage of ['before-registration', 'register', 'after-registration']) {
    const { result } = await run(undefined, (l, r) => l === stage ? { error: 'private diagnostic' } : r);
    assert.equal(result.status, 'INCOMPLETE');
    assert.equal(result.stillOpen.length, 1);
    assert.ok(result.stillOpen[0].open[0].includes(stage));
    assert.ok(!JSON.stringify(result.stillOpen).includes('private diagnostic'));
    assert.equal(result.results.length, 1);
    assert.deepEqual([...result.lost], []);
  }
});

test('a multi-resource register:false handoff rechecks earlier files before returning the batch', async () => {
  const input = { resources: names, register: false };
  const good = await run(input);
  assert.equal(good.result.status, 'READY_TO_REGISTER');
  assert.equal(good.calls.at(-1), 'before-handoff');
  assert.equal(good.result.snapshots.handoff.command, 'python3 scripts/resource_standard_snapshot.py network-fixture storage-fixture');
  const rows = JSON.parse(good.result.snapshots.handoff.output);
  rows[0].facts = 'e'.repeat(64);
  const { result, calls } = await run(input, (l, r) => l === 'before-handoff'
    ? { ...r, output: JSON.stringify(rows) } : r);
  assert.equal(result.status, 'INCOMPLETE');
  assert.ok(!('toRegister' in result) && !('dispositionsToRecord' in result));
  assert.ok(result.stillOpen[0].open[0].includes('before-handoff'));
  assert.ok(!calls.includes('register'));
});
