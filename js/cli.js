#!/usr/bin/env node
'use strict';
const fs = require('fs');
const { check, merge } = require('./index');
const { version } = require('./package.json');

const USAGE = 'usage: forget-md validate [--strict] FILE...\n       forget-md merge FILE...   (least to most specific)';

function main(argv) {
  const [cmd, ...rest] = argv;
  if (cmd === '--version') { console.log(`forget-md ${version}`); return 0; }
  if (!['validate', 'merge'].includes(cmd) || rest.length === 0) { console.error(USAGE); return 2; }
  const strict = rest.includes('--strict');
  const files = rest.filter((a) => a !== '--strict');

  if (cmd === 'validate') {
    let failed = false;
    for (const f of files) {
      let text;
      try { text = fs.readFileSync(f, 'utf8'); } catch (e) { console.error(`${f}: cannot read: ${e.message}`); failed = true; continue; }
      const { issues } = check(text);
      const errors = issues.filter((i) => i.level === 'error');
      const warnings = issues.filter((i) => i.level === 'warning');
      for (const i of issues) console.log(`${f}: ${i.level}: ${i.line ? `line ${i.line}` : 'file'}: ${i.message}`);
      if (errors.length || (strict && warnings.length)) {
        failed = true;
        console.log(`${f}: INVALID (${errors.length} error(s), ${warnings.length} warning(s))`);
      } else console.log(`${f}: valid${warnings.length ? ` (${warnings.length} warning(s))` : ''}`);
    }
    return failed ? 1 : 0;
  }

  const policies = [];
  for (const f of files) {
    let text;
    try { text = fs.readFileSync(f, 'utf8'); } catch (e) { console.error(`${f}: cannot read: ${e.message}`); return 1; }
    const { policy, issues, valid } = check(text);
    if (!valid) {
      for (const i of issues.filter((x) => x.level === 'error')) console.error(`${f}: error: ${i.line ? `line ${i.line}` : 'file'}: ${i.message}`);
      console.error(`${f}: invalid files are treated as absent (spec 6.11); fix it first`);
      return 1;
    }
    policies.push(policy);
  }
  console.log(JSON.stringify(merge(policies), null, 2));
  return 0;
}

process.exitCode = main(process.argv.slice(2));
