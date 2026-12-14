#!/usr/bin/env node
// v71 provenance and raw/display score audit. Run from repository root.
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import vm from 'node:vm';

const config = JSON.parse(await readFile('tools/qa/v71-source-config.json', 'utf8'));
const failures = [];
const checks = [];
function check(name, ok, detail = '') {
  checks.push({ name, ok: Boolean(ok), detail });
  if (!ok) failures.push(name);
}
function gitBlobSha(text) {
  const bytes = Buffer.from(text, 'utf8');
  return createHash('sha1').update(Buffer.concat([
    Buffer.from(`blob ${bytes.length}\\0`), bytes
  ])).digest('hex');
}
function extractScripts(html) {
  return [...html.matchAll(/<script\\b[^>]*>([\\s\\S]*?)<\\/script>/gi)]
    .map(match => match[1]).filter(source => source.trim());
}
function extractScoreBlocks(source) {
  const matches = [...source.matchAll(/score\\s*\\(\\s*v\\s*\\)\\s*\\{/g)];
  return matches.map(match => {
    const open = match.index + match[0].lastIndexOf('{');
    let depth = 0, quote = null, escaped = false, lineComment = false, blockComment = false, template = false;
    for (let i = open; i < source.length; i++) {
      const ch = source[i], next = source[i + 1];
      if (lineComment) { if (ch === '\\n') lineComment = false; continue; }
      if (blockComment) { if (ch === '*' && next === '/') { blockComment = false; i++; } continue; }
      if (quote) {
        if (escaped) escaped = false;
        else if (ch === '\\\\') escaped = true;
        else if (ch === quote) quote = null;
        continue;
      }
      if (template) {
        if (escaped) escaped = false;
        else if (ch === '\\\\') escaped = true;
        else if (ch === '`') template = false;
        continue;
      }
      if (ch === '/' && next === '/') { lineComment = true; i++; continue; }
      if (ch === '/' && next === '*') { blockComment = true; i++; continue; }
      if (ch === "'" || ch === '"') { quote = ch; continue; }
      if (ch === '`') { template = true; continue; }
      if (ch === '{') depth++;
      else if (ch === '}' && --depth === 0) return source.slice(match.index, i + 1);
    }
    throw new Error('Unclosed score(v) block');
  });
}

const [html, protectedHtml] = await Promise.all([
  readFile(config.canonical_html, 'utf8'),
  readFile(config.protected_base_html, 'utf8')
]);
const protectedSha = gitBlobSha(protectedHtml);
check('protected v70.15 Git Blob SHA unchanged',
  protectedSha === config.protected_base_git_blob_sha,
  `actual=${protectedSha} expected=${config.protected_base_git_blob_sha}`);

const scripts = extractScripts(html);
check('exactly two inline JavaScript blocks', scripts.length === 2, `count=${scripts.length}`);
for (let i = 0; i < scripts.length; i++) {
  try { new vm.Script(scripts[i], { filename: `v71-inline-${i}.js` }); check(`inline JS ${i} syntax`, true); }
  catch (error) { check(`inline JS ${i} syntax`, false, String(error)); }
}
const baselineScripts = extractScripts(protectedHtml);
const baselineBlocks = extractScoreBlocks(baselineScripts.join('\\n'));
const candidateBlocks = extractScoreBlocks(scripts.join('\\n'));
check('40 score(v) functions retained', baselineBlocks.length === 40 && candidateBlocks.length === 40,
  `base=${baselineBlocks.length} candidate=${candidateBlocks.length}`);

let transformed = 0, preserved = 0;
if (baselineBlocks.length === candidateBlocks.length) {
  for (let i = 0; i < baselineBlocks.length; i++) {
    const baseBlock = baselineBlocks[i], candidateBlock = candidateBlocks[i];
    if (baseBlock.includes('const pct = Math.min(105,')) {
      const normalized = candidateBlock.replace(
        /const rawPct = ([\\s\\S]*?);\\s*const displayPct = Math\\.min\\(105, rawPct\\);\\s*const pct = displayPct;/,
        'const pct = Math.min(105, $1);'
      );
      if (normalized === baseBlock) { transformed++; preserved++; }
      else check(`score formula ${i} preserved`, false, 'Formula or surrounding logic differs from v70.15');
    } else {
      if (candidateBlock === baseBlock) preserved++;
      else check(`score formula ${i} preserved`, false, 'Unapproved change in an unclamped v70.15 score function');
    }
  }
}
check('27 score functions expose rawPct and capped displayPct', transformed === 27, `transformed=${transformed}`);
check('all 40 score functions otherwise preserve v70.15 formulas', preserved === 40, `preserved=${preserved}`);
check('rawPct and displayPct are separate in updateScore',
  html.includes('const modelPct = Number.isFinite(res.rawPct) ? res.rawPct : res.pct;') &&
  html.includes('const displayPct = Math.max(0, Math.min(105, Number.isFinite(res.displayPct) ? res.displayPct : modelPct));'));
check('uncapped model result is retained at full precision',
  html.includes('lastComputedModelPct = Number.isFinite(modelPct) ? modelPct : 0;') &&
  html.includes('let lastComputedModelPct = 100.0;'));
check('display score remains capped at 105%',
  html.includes('const pct = stage === \'extreme\' ? displayPct : Math.min(105, +(displayPct / sf).toFixed(1));'));

console.log(JSON.stringify({
  canonical_html: config.canonical_html,
  canonical_git_blob_sha: gitBlobSha(html),
  protected_base_git_blob_sha: protectedSha,
  score_functions: candidateBlocks.length,
  raw_display_transforms: transformed,
  baseline_formulas_preserved: preserved,
  checks
}, null, 2));
if (failures.length) {
  console.error('FAIL: ' + failures.join(', '));
  process.exitCode = 1;
} else {
  console.log('PASS: v70.15 provenance and raw/display score invariants');
}
