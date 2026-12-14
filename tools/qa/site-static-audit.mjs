#!/usr/bin/env node
// Dependency-free static QA for the FP homepage and Ver-P pages.
// Run from repository root: node tools/qa/site-static-audit.mjs
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import vm from 'node:vm';

const failures = [];
const checks = [];
function check(name, condition, detail = '') {
  checks.push({ name, ok: Boolean(condition), detail });
  if (!condition) failures.push(name);
}
async function read(path) { return readFile(path, 'utf8'); }
function scripts(html) {
  return [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
    .map(match => match[1]).filter(source => source.trim());
}
function gitBlobSha(text) {
  const bytes = Buffer.from(text, 'utf8');
  return createHash('sha1').update(Buffer.concat([
    Buffer.from(`blob ${bytes.length}\0`), bytes
  ])).digest('hex');
}

const home = await read('site/index.html');
const embed = await read('site/GOOGLE_SITES_EMBED_CODE.html');
const versions = await read('site/versions/index.html');
const registryText = await read('site/versions/VERSION_REGISTRY.json');
const registry = JSON.parse(registryText);

for (const [name, html] of [['homepage', home], ['embed', embed], ['versions', versions]]) {
  const blocks = scripts(html);
  check(`${name}: exactly one inline application script`, blocks.length === 1, `count=${blocks.length}`);
  for (let i = 0; i < blocks.length; i++) {
    try { new vm.Script(blocks[i], { filename: `${name}-inline-${i}.js` }); }
    catch (error) { check(`${name}: inline script ${i} parses`, false, String(error)); }
  }
  if (blocks.length === 1) check(`${name}: inline script parses`, true);
}
const homeScripts = scripts(home);
const embedScripts = scripts(embed);
check('homepage and Google Sites embed application scripts are byte-identical',
  homeScripts.length === 1 && embedScripts.length === 1 && homeScripts[0] === embedScripts[0]);
const expectedSourceSha = gitBlobSha(home);
check('embed records current homepage Git blob SHA',
  embed.includes(`source Blob SHA: ${expectedSourceSha}`),
  `expected=${expectedSourceSha}`);
check('homepage has no Tailwind Play CDN dependency',
  !/cdn\.tailwindcss\.com|tailwindcss\/.*play/i.test(home));
check('embed has no Tailwind Play CDN dependency',
  !/cdn\.tailwindcss\.com|tailwindcss\/.*play/i.test(embed));

// Local drafts: never silently discard older entries; cap only new additions.
for (const [name, html] of [['homepage', home], ['embed', embed]]) {
  check(`${name}: explicit 30-draft cap exists`, html.includes('MAX_DRAFTS=30'));
  check(`${name}: no silent slice(0,30) remains`, !/\.slice\(\s*0\s*,\s*30\s*\)/.test(html));
  check(`${name}: full valid draft array is retained`,
    /data\.filter\(valid\)\.map\(cleanDraft\)/.test(html));
  check(`${name}: new draft limit is checked before insertion`,
    /items\.length>=MAX_DRAFTS\)\{toast\('draftLimit'\);return;\}items\.unshift\(latest\)/.test(html));
  for (const locale of ['草稿已達 30 筆上限', '草稿已达 30 条上限',
    'The 30-draft limit', '下書きは最大 30 件']) {
    check(`${name}: localized draft-limit message: ${locale}`, html.includes(locale));
  }
}
check('homepage GitHub feedback link opens public Issues',
  home.includes('https://github.com/SRVSZiwei/zzz-54score-aitoai/issues/new?'));
check('homepage external GitHub link uses noopener',
  home.includes("link.rel='noopener noreferrer'"));
check('feedback form keeps explicit public disclosure checkbox',
  /id="fb-public-confirm"[^>]*required/.test(home));
check('homepage navigation landmark has a localized aria label',
  /<section class="entries"[^>]*data-i18n-aria="entriesAria"/.test(home));
for (const label of ['主要入口', 'Main navigation', 'メインナビゲーション']) {
  check('navigation landmark translation exists: ' + label,
    home.includes("entriesAria:'" + label + "'"));
}
check('feedback detail stays within approved 450-character limit',
  /id="fb-detail"[^>]*maxlength="450"/.test(home));

// Registry consistency: no v71 is represented as a released stable artifact.
check('version registry schema parses', registry.schemaVersion === '1.0');
check('latest official slot remains the owner-designated v63',
  registry.slots?.latestOfficial?.id === 'v63' &&
  registry.slots?.latestOfficial?.status === 'released');
check('latest semi slot remains explicitly incomplete',
  registry.slots?.latestSemi?.id === 'v70.15' &&
  registry.slots?.latestSemi?.status === 'incomplete');
check('working slot is explicitly an owner override, not a date-derived claim',
  registry.derived?.showWorking === true &&
  registry.derived?.mode === 'owner-override');

console.log('ZZZ 54 Score site static QA');
for (const item of checks) {
  console.log(`${item.ok ? 'PASS' : 'FAIL'}  ${item.name}${item.detail ? ' — ' + item.detail : ''}`);
}
console.log(`\nResult: ${checks.filter(x => x.ok).length}/${checks.length} checks passed.`);
if (failures.length) {
  console.error('Failed checks:', failures.join(', '));
  process.exitCode = 1;
}
