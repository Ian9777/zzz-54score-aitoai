#!/usr/bin/env node
// v71 candidate static audit. Run from repository root:
// node tools/qa/v71-static-audit.mjs
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import vm from 'node:vm';

const TARGET = 'shared/app/ZZZ54Score_v70_Source.html';
const EXPECTED_GIT_BLOB_SHA = '23a1e69779fafcc1ba55502124567f9ecd3083b4';
const failures = [];
const checks = [];
function check(name, condition, detail = '') {
  checks.push({ name, ok: Boolean(condition), detail });
  if (!condition) failures.push(name);
}
function gitBlobSha(text) {
  const bytes = Buffer.from(text, 'utf8');
  return createHash('sha1').update(Buffer.concat([
    Buffer.from(`blob ${bytes.length}\0`), bytes
  ])).digest('hex');
}
function extractScripts(html) {
  return [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
    .map(match => match[1]).filter(source => source.trim());
}
function extractScoreBlocks(html) {
  const matches = [...html.matchAll(/score\s*\(\s*v\s*\)\s*\{/g)];
  return matches.map(match => {
    const open = match.index + match[0].lastIndexOf('{');
    let depth = 0, quote = null, escaped = false;
    for (let i = open; i < html.length; i++) {
      const ch = html[i];
      if (quote) {
        if (escaped) escaped = false;
        else if (ch === '\\') escaped = true;
        else if (ch === quote) quote = null;
        continue;
      }
      if (ch === "'" || ch === '"' || ch === '`') { quote = ch; continue; }
      if (ch === '{') depth++;
      else if (ch === '}' && --depth === 0) return html.slice(open, i + 1);
    }
    return '';
  });
}

const html = await readFile(TARGET, 'utf8');
const blobSha = gitBlobSha(html);
check('canonical HTML Git blob SHA is pinned', blobSha === EXPECTED_GIT_BLOB_SHA,
  `actual=${blobSha} expected=${EXPECTED_GIT_BLOB_SHA}`);

const inline = extractScripts(html);
check('exactly two inline JavaScript blocks', inline.length === 2, `count=${inline.length}`);
for (let i = 0; i < inline.length; i++) {
  try { new vm.Script(inline[i], { filename: `v71-inline-${i}.js` }); check(`inline JS ${i} syntax`, true); }
  catch (error) { check(`inline JS ${i} syntax`, false, String(error)); }
}

const scoreBlocks = extractScoreBlocks(html);
check('40 score(v) functions are present', scoreBlocks.length === 40, `count=${scoreBlocks.length}`);
check('no score function has the removed outer 105% clamp',
  scoreBlocks.every(block => !/Math\.min\s*\(\s*105\s*,/.test(block)));
check('105% display cap remains in updateScore',
  /const displayPct = stage === 'extreme' \? Math\.min\(105, modelPct\)/.test(html));
check('modelPct is computed independently of displayPct',
  /const modelPct = Number\.isFinite\(Number\(res\.pct\)\)/.test(html));
check('raw model value is retained without one-decimal rounding',
  /lastModelPct = modelPct;/.test(html) && !/lastModelPct = \+modelPct\.toFixed\(1\)/.test(html));
check('Box save keeps display and model values separate',
  /pct: lastComputedPct, modelPct: lastModelPct/.test(html));
check('Box sanitizer preserves modelPct and legacy fallback',
  /modelPct: Number\.isFinite\(Number\(v\.modelPct\)\)[\s\S]{0,180}Number\(v\.pct\)/.test(html));
check('share payload writes fourth modelPct field',
  /\[e\.m \?\? 0, e\.w \?\? 1, e\.pct \?\? 80, e\.modelPct \?\? e\.pct \?\? 80\]/.test(html));
check('legacy three-field share falls back to display pct',
  /Number\.isFinite\(rawModelPct\) \? Math\.max\(0, rawModelPct\) : pct/.test(html));
check('desktop save identifies candidate product and schema',
  /version: 'v71-candidate',[\s\S]{0,80}schemaVersion: 2/.test(html));

check('Sunbringer uses +72 combat CRIT',
  /const crBase = s\.cr \+ 72;[\s\S]{0,1200}const effCr = v\.cr \+ 72;/.test(html));
check('Claret uses +71 combat CRIT',
  /const crBase = s\.cr \+ 71;[\s\S]{0,1200}const effCr = v\.cr \+ 71;/.test(html));
check('both cap notes use the exact 200% threshold',
  (html.match(/effCr < 200/g) || []).length === 2 &&
  !html.includes('effCr < 198'));
check('preview agents require explicit name or ID search',
  /if \(PREVIEW_AGENTS\[key\] && !explicitAgentSearch\) return false;/.test(html));
check('legacy benchmark inventory is not labeled theory-measured',
  html.includes('LEGACY_RECORDED_BENCHMARK_AGENT_IDS') &&
  !html.includes('THEORY_MEASURED_AGENT_IDS') &&
  html.includes("return LEGACY_RECORDED_BENCHMARK_AGENT_IDS.has(agentId) ? 'recorded' : 'unmeasured';"));
check('theory status UI explicitly says benchmark recorded, legality unverified',
  html.includes('Benchmark Recorded') &&
  html.includes('six-disc legality and theoretical optimality are not verified'));


const externalScripts = [...html.matchAll(/<script\b[^>]*src=["']([^"']+)["']/gi)];
const externalLinks = [...html.matchAll(/<link\b[^>]*href=["'](https?:[^"']+)["']/gi)];
check('single-file app has no external script dependency', externalScripts.length === 0);
check('single-file app has no external stylesheet/link dependency', externalLinks.length === 0);
check('single-file app has no fetch/XHR dependency', !/\bfetch\s*\(|XMLHttpRequest/.test(html));

console.log('ZZZ 54 Score v71 candidate static audit');
for (const item of checks) console.log(`${item.ok ? 'PASS' : 'FAIL'}  ${item.name}${item.detail ? ' — ' + item.detail : ''}`);
console.log(`\nResult: ${checks.filter(x => x.ok).length}/${checks.length} checks passed.`);
if (failures.length) { console.error('Failed:', failures.join(', ')); process.exitCode = 1; }
