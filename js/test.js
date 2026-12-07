'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { check, merge, parse, effective, durationHours } = require('./index');

const EX = path.join(__dirname, '..', 'examples');
const read = (name) => fs.readFileSync(path.join(EX, name, 'FORGET.md'), 'utf8');

test('valid examples have no errors', () => {
  for (const name of ['personal', 'organization', 'repository']) {
    const r = check(read(name));
    assert.ok(r.valid, `${name}: ${JSON.stringify(r.issues)}`);
  }
});

test('invalid example reports each problem with line numbers', () => {
  const r = check(read('invalid'));
  const text = r.issues.filter((i) => i.level === 'error').map((i) => i.message).join('\n');
  for (const s of ['scope must be one of', "'## Never keep' is missing", "'## Erase' is missing",
    "'half-life' must be a duration", "'min-evidence' must be at least 1",
    "'require-provenance' is fixed", "'approval' must be one of", "'preferences-widen-scope' is fixed"]) {
    assert.ok(text.includes(s), s);
  }
  assert.strictEqual(r.issues.find((i) => i.message.includes('half-life')).line, 10);
  assert.ok(r.issues.some((i) => i.level === 'warning' && i.message.includes("unknown key 'favourite-colour'")));
});

test('durations', () => {
  assert.strictEqual(durationHours('1y'), 8760);
  assert.strictEqual(durationHours('never'), Infinity);
  assert.throws(() => durationHours('90 days'));
});

test('traits-of-others always implied', () => {
  const { policy } = parse('---\nforget-md: 0.1\nscope: personal\n---\n## Never keep\n## Erase\n');
  assert.ok(effective(policy)['never-keep'].includes('traits-of-others'));
});

test('merge: most restrictive wins, same as the Python reference', () => {
  const m = merge([check(read('organization')).policy, check(read('personal')).policy]);
  assert.strictEqual(m['half-life'], '60d');
  assert.strictEqual(m['half-life.preferences'], '60d');
  assert.strictEqual(m.deadline, '7d');
  assert.strictEqual(m['expire-after'], '180d');
  assert.strictEqual(m['min-evidence'], '5');
  assert.strictEqual(m['on-request'], 'delete');
  assert.strictEqual(m['show-provenance'], 'always');
  assert.ok(m['never-keep'].includes('health'));
});

test('a more specific file cannot loosen', () => {
  const a = parse('---\nforget-md: 0.1\nscope: organization\n---\n## Never keep\n- health\n## Retrieve\n- scope: same-context\n## Erase\n- deadline: 7d\n').policy;
  const b = parse('---\nforget-md: 0.1\nscope: repository\n---\n## Never keep\n## Retrieve\n- scope: any\n## Erase\n- deadline: 1y\n').policy;
  const m = merge([a, b]);
  assert.strictEqual(m.scope, 'same-context');
  assert.strictEqual(m.deadline, '7d');
});

test('cli exit codes', () => {
  const cli = path.join(__dirname, 'cli.js');
  execFileSync('node', [cli, 'validate', path.join(EX, 'personal', 'FORGET.md')]);
  assert.throws(() => execFileSync('node', [cli, 'validate', path.join(EX, 'invalid', 'FORGET.md')], { stdio: 'pipe' }));
});
