'use strict';
// Reference parser, validator and merger for FORGET.md (specification v0.1).
// JavaScript port of python/forget_md/core.py. No dependencies.

const SPEC_VERSION = '0.1';
const SECTIONS = ['never keep', 'fade', 'crystallize', 'retrieve', 'erase'];
const REQUIRED_SECTIONS = ['never keep', 'erase'];
const SCOPES = ['personal', 'organization', 'repository'];

const SCHEMA = {
  fade: {
    'half-life': ['duration'],
    'half-life.preferences': ['duration'],
    'archive-after': ['duration'],
    'expire-after': ['duration'],
  },
  crystallize: {
    'min-evidence': ['int'],
    'min-span': ['duration'],
    'confidence-floor': ['float'],
    'learn-from': ['enum', ['outcomes', 'statements', 'both']],
    approval: ['enum', ['propose', 'auto']],
    'require-provenance': ['fixed', ['true']],
  },
  retrieve: {
    'max-items': ['int'],
    'include-recent': ['int'],
    scope: ['enum', ['same-context', 'any']],
    'show-provenance': ['enum', ['always', 'on-request']],
    'preferences-widen-scope': ['fixed', ['never']],
  },
  erase: {
    'on-request': ['enum', ['delete', 'retire']],
    deadline: ['duration'],
    cascade: ['enum', ['true', 'false']],
    audit: ['enum', ['tombstone', 'none']],
    'requests-from-others': ['enum', ['honor', 'owner-only']],
  },
};

const DEFAULTS = {
  'half-life': '90d', 'archive-after': '30d', 'expire-after': 'never',
  'min-evidence': '3', 'min-span': '0d', 'confidence-floor': '0.5',
  'learn-from': 'outcomes', approval: 'propose', 'require-provenance': 'true',
  'max-items': '5', 'include-recent': '1', scope: 'same-context',
  'show-provenance': 'on-request', 'preferences-widen-scope': 'never',
  'on-request': 'delete', deadline: '30d', cascade: 'true', audit: 'tombstone',
  'requests-from-others': 'honor',
};

const HOURS = { h: 1, d: 24, w: 168, m: 720, y: 8760 };

function durationHours(value) {
  if (value === 'never') return Infinity;
  const m = /^(\d+)([hdwmy])$/.exec(value);
  if (!m) throw new Error(`not a duration: ${value}`);
  return Number(m[1]) * HOURS[m[2]];
}

function stripComment(text) {
  let idx = text.indexOf(' # ');
  if (idx < 0 && text.endsWith(' #')) idx = text.length - 2;
  return (idx >= 0 ? text.slice(0, idx) : text).trim();
}

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const issue = (level, line, message) => ({ level, line, message });

function parse(text) {
  const policy = { meta: {}, neverKeep: [], rules: {}, sections: [], ruleLines: {}, sectionOf: {} };
  const issues = [];
  const lines = text.split(/\r?\n/);
  let i = 0;
  while (i < lines.length && !lines[i].trim()) i++;
  let bodyStart;
  if (i >= lines.length || lines[i].trim() !== '---') {
    issues.push(issue('error', i < lines.length ? i + 1 : 0, "file must begin with a '---' front matter block"));
    bodyStart = i;
  } else {
    let j = i + 1;
    while (j < lines.length && lines[j].trim() !== '---') {
      const raw = lines[j].trim();
      if (raw && !raw.startsWith('#')) {
        const c = raw.indexOf(':');
        if (c < 0) issues.push(issue('error', j + 1, `front matter line is not 'key: value': ${raw}`));
        else policy.meta[raw.slice(0, c).trim().toLowerCase()] = raw.slice(c + 1).trim().replace(/^['"]|['"]$/g, '');
      }
      j++;
    }
    if (j >= lines.length) {
      issues.push(issue('error', i + 1, "front matter block is not closed with '---'"));
      bodyStart = j;
    } else bodyStart = j + 1;
  }

  let current = null;
  for (let n = bodyStart; n < lines.length; n++) {
    const s = lines[n].trim();
    if (s.startsWith('## ')) {
      const title = s.slice(3).trim();
      const name = title.toLowerCase();
      if (SECTIONS.includes(name)) {
        current = name;
        if (policy.sections.includes(name)) issues.push(issue('error', n + 1, `section '${title}' appears twice`));
        else policy.sections.push(name);
      } else {
        current = null;
        issues.push(issue('warning', n + 1, `unknown section '${title}' is ignored`));
      }
      continue;
    }
    if (s.startsWith('# ')) { current = null; continue; }
    if (s.startsWith('### ')) continue;
    if (current === null || !(s.startsWith('- ') || s.startsWith('* '))) continue;
    const item = stripComment(s.slice(2));
    if (!item) continue;
    if (current === 'never keep') { policy.neverKeep.push(item); continue; }
    const c = item.indexOf(':');
    if (c < 0) { issues.push(issue('error', n + 1, `rule must be 'key: value', got ${item}`)); continue; }
    const k = item.slice(0, c).trim().toLowerCase();
    const v = item.slice(c + 1).trim().toLowerCase();
    if (k in policy.rules) { issues.push(issue('error', n + 1, `key '${k}' is set twice`)); continue; }
    policy.rules[k] = v;
    policy.ruleLines[k] = n + 1;
    policy.sectionOf[k] = current;
  }
  return { policy, issues };
}

function validate(policy) {
  const out = [];
  const version = policy.meta['forget-md'];
  if (!version) out.push(issue('error', 0, "front matter must set 'forget-md' (specification version)"));
  else if (version !== SPEC_VERSION) out.push(issue('warning', 0, `file declares version ${version}; this validator implements ${SPEC_VERSION}`));
  const scope = policy.meta.scope;
  if (!scope) out.push(issue('error', 0, "front matter must set 'scope'"));
  else if (!SCOPES.includes(scope)) out.push(issue('error', 0, `scope must be one of ${SCOPES.join(', ')}; got '${scope}'`));
  const updated = policy.meta.updated;
  if (updated && !/^\d{4}-\d{2}-\d{2}$/.test(updated)) out.push(issue('warning', 0, `'updated' should be YYYY-MM-DD; got '${updated}'`));
  for (const sec of REQUIRED_SECTIONS) {
    if (!policy.sections.includes(sec)) out.push(issue('error', 0, `required section '## ${cap(sec)}' is missing`));
  }
  for (const [key, value] of Object.entries(policy.rules)) {
    const line = policy.ruleLines[key] || 0;
    const sec = policy.sectionOf[key] || '';
    const spec = (SCHEMA[sec] || {})[key];
    if (!spec) {
      const home = Object.keys(SCHEMA).find((s) => key in SCHEMA[s]);
      if (home) out.push(issue('error', line, `key '${key}' belongs in '## ${cap(home)}', not '## ${cap(sec)}'`));
      else out.push(issue('warning', line, `unknown key '${key}' is ignored`));
      continue;
    }
    const [kind, allowed] = spec;
    if (kind === 'duration') {
      try { durationHours(value); } catch (e) { out.push(issue('error', line, `'${key}' must be a duration like 90d or 'never'; got '${value}'`)); }
    } else if (kind === 'int') {
      if (!/^\d+$/.test(value)) out.push(issue('error', line, `'${key}' must be a whole number; got '${value}'`));
      else if (key === 'min-evidence' && Number(value) < 1) out.push(issue('error', line, "'min-evidence' must be at least 1"));
    } else if (kind === 'float') {
      const f = Number(value);
      if (value === '' || Number.isNaN(f) || f < 0 || f > 1) out.push(issue('error', line, `'${key}' must be a number from 0 to 1; got '${value}'`));
    } else if (kind === 'enum') {
      if (!allowed.includes(value)) out.push(issue('error', line, `'${key}' must be one of ${allowed.join(', ')}; got '${value}'`));
    } else if (kind === 'fixed') {
      if (!allowed.includes(value)) out.push(issue('error', line, `'${key}' is fixed by the specification and must be '${allowed[0]}'; got '${value}'`));
    }
  }
  const ir = policy.rules['include-recent'];
  const mi = policy.rules['max-items'];
  if (/^\d+$/.test(ir || '') && /^\d+$/.test(mi || '') && Number(ir) > Number(mi)) {
    out.push(issue('error', policy.ruleLines['include-recent'] || 0, "'include-recent' cannot exceed 'max-items'"));
  }
  if (policy.sections.includes('never keep') && policy.neverKeep.length === 0) {
    out.push(issue('warning', 0, "'## Never keep' lists no categories; traits-of-others still applies"));
  }
  return out;
}

function check(text) {
  const { policy, issues } = parse(text);
  const all = issues.concat(validate(policy)).sort((a, b) => a.line - b.line || a.level.localeCompare(b.level));
  return { policy, issues: all, valid: !all.some((x) => x.level === 'error') };
}

const uniq = (xs) => [...new Set(xs)];

function effective(policy) {
  const rules = { ...DEFAULTS, ...policy.rules };
  if (!rules['half-life.preferences']) rules['half-life.preferences'] = rules['half-life'];
  return { 'never-keep': uniq([...policy.neverKeep, 'traits-of-others']), ...rules };
}

const PREFER = {
  approval: 'propose', scope: 'same-context', 'show-provenance': 'always',
  'on-request': 'delete', cascade: 'true', audit: 'tombstone', 'requests-from-others': 'honor',
};

// Combine policies ordered from least to most specific (spec Section 7).
function merge(policies) {
  const explicit = policies.map((p) => p.rules);
  const result = effective({ neverKeep: [], rules: {} });
  result['never-keep'] = uniq([...policies.flatMap((p) => p.neverKeep), 'traits-of-others']);
  const values = (key) => {
    if (key === 'half-life.preferences') {
      return explicit.filter((r) => key in r || 'half-life' in r).map((r) => r[key] || r['half-life']);
    }
    return explicit.filter((r) => key in r).map((r) => r[key]);
  };
  const pick = (vs, f, better) => vs.reduce((a, b) => (better(f(b), f(a)) ? b : a));
  for (const key of ['half-life', 'half-life.preferences', 'archive-after', 'expire-after', 'deadline']) {
    const vs = values(key);
    if (vs.length) result[key] = pick(vs, durationHours, (x, y) => x < y);
  }
  for (const key of ['min-evidence']) {
    const vs = values(key);
    if (vs.length) result[key] = String(Math.max(...vs.map(Number)));
  }
  for (const key of ['min-span']) {
    const vs = values(key);
    if (vs.length) result[key] = pick(vs, durationHours, (x, y) => x > y);
  }
  for (const key of ['confidence-floor']) {
    const vs = values(key);
    if (vs.length) result[key] = pick(vs, Number, (x, y) => x > y);
  }
  for (const key of ['max-items', 'include-recent']) {
    const vs = values(key);
    if (vs.length) result[key] = String(Math.min(...vs.map(Number)));
  }
  for (const [key, strict] of Object.entries(PREFER)) {
    const vs = values(key);
    if (vs.length) result[key] = vs.includes(strict) ? strict : vs[vs.length - 1];
  }
  const lf = values('learn-from');
  if (lf.length) result['learn-from'] = lf[lf.length - 1];
  if (!values('half-life.preferences').length) result['half-life.preferences'] = result['half-life'];
  if (Number(result['include-recent']) > Number(result['max-items'])) result['include-recent'] = result['max-items'];
  return result;
}

module.exports = { SPEC_VERSION, DEFAULTS, parse, validate, check, effective, merge, durationHours };
