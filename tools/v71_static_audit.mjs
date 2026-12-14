#!/usr/bin/env node
/**
 * ZZZ 54 Score v71 static pre-test audit.
 *
 * Run from repository root:
 *   node tools/v71_static_audit.mjs
 *   node tools/v71_static_audit.mjs --html path/to/candidate.html --homepage site/index.html
 *
 * This is a static audit only. It does not replace browser, Google Sites,
 * WebView2, Windows, player-save migration, or gameplay formula validation.
 */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const ROOT = process.cwd();
const args = process.argv.slice(2);
function arg(name, fallback) {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
}
const htmlPath = path.resolve(ROOT, arg('--html', 'shared/app/ZZZ54Score_v70_Source.html'));
const homePath = path.resolve(ROOT, arg('--homepage', 'site/index.html'));
const reportPath = arg('--report', '');
const results = [];
const add = (id, status, detail) => results.push({ id, status, detail });
const has = (s, needle) => s.includes(needle);
const count = (s, re) => [...s.matchAll(re)].length;

function readUtf8(file, label) {
  try {
    const bytes = fs.readFileSync(file);
    const text = bytes.toString('utf8');
    if (text.includes('\uFFFD')) add(label + '_utf8', 'FAIL', 'Replacement character found; check file encoding.');
    else add(label + '_utf8', 'PASS', `${bytes.length} bytes; UTF-8 decoded.`);
    return text;
  } catch (error) {
    add(label + '_read', 'FAIL', String(error));
    return '';
  }
}

function compileInlineScripts(source, label) {
  const tags = [...source.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi)];
  let checked = 0;
  for (let i = 0; i < tags.length; i++) {
    const attrs = tags[i][1] || '';
    const body = tags[i][2] || '';
    if (/\bsrc\s*=/.test(attrs) || !body.trim()) continue;
    const type = (attrs.match(/\btype\s*=\s*["']([^"']+)["']/i) || [])[1] || 'text/javascript';
    if (!/(javascript|ecmascript|module)/i.test(type)) continue;
    try {
      new vm.Script(body, { filename: `${label}-inline-${i + 1}.js` });
      checked++;
    } catch (error) {
      add(label + '_inline_js_' + (i + 1), 'FAIL', String(error));
    }
  }
  if (!results.some(x => x.id.startsWith(label + '_inline_js_') && x.status === 'FAIL')) {
    add(label + '_inline_js_syntax', 'PASS', `${checked} inline JavaScript block(s) compiled.`);
  }
}

const html = readUtf8(htmlPath, 'product_html');
const home = readUtf8(homePath, 'homepage');

if (html) {
  add('html_doctype', /^\s*<!doctype html>/i.test(html), 'HTML5 doctype present.');
  compileInlineScripts(html, 'product_html');

  const variants = count(html, /score\(v\)\s*\{/g);
  add('score_variant_inventory', variants === 40 ? 'PASS' : 'WARN', `Found ${variants} score(v) definitions; 40 is the current candidate inventory, not proof of formula correctness.`);

  add('raw_display_separation',
    has(html, 'const modelPct = Number.isFinite(Number(res.pct))') &&
    has(html, 'const displayPct = stage === \'extreme\' ? Math.min(105, modelPct)'),
    'Model score is computed separately from the 105% display cap.');

  add('primary_box_save_modelpct', has(html, 'modelPct: lastModelPct'),
    'Primary Box save path carries the uncapped model score.');
  add('mini_pet_box_save_modelpct',
    has(html, 'userBox[state.agent] = { owned: true, pct: curPct, modelPct,'),
    'Mini-pet Box save path carries modelPct independently of display pct.');

  add('box_sanitizer_modelpct',
    has(html, 'modelPct: Number.isFinite(Number(v.modelPct)) ? Math.max(0, Number(v.modelPct))'),
    'Box sanitizer preserves modelPct and provides a legacy fallback.');
  add('share_modelpct_roundtrip',
    has(html, 'e.modelPct ?? e.pct ?? 80') &&
    has(html, 'const rawModelPct = Number(arr[3])') &&
    has(html, ': pct;'),
    'Share payload carries a fourth modelPct field and falls back for legacy three-field data.');

  add('preview_search_gate',
    has(html, 'if (PREVIEW_AGENTS[key] && !explicitAgentSearch) return false;'),
    'Preview agents remain hidden unless explicitly searched.');
  add('preview_role_count_exclusion',
    has(html, 'if (PREVIEW_AGENTS[k]) return false;'),
    'Preview agents are excluded from normal role counts.');
  add('preview_tier_exclusion',
    has(html, 'ORDER_KEYS.filter(k => !PREVIEW_AGENTS[k] && AGENTS[k].tier === tierName'),
    'Preview agents are excluded from ordinary tier lists.');

  const payloadStart = html.indexOf('function buildFullDesktopPayload()');
  const payloadEnd = payloadStart >= 0 ? html.indexOf('function syncDesktopDiskSave()', payloadStart) : -1;
  const payload = payloadStart >= 0 ? html.slice(payloadStart, payloadEnd > payloadStart ? payloadEnd : payloadStart + 2500) : '';
  add('desktop_payload_fields',
    ['box: userBox', 'notes: userNotes', 'portraits: userPortraits', 'prefs:'].every(x => has(payload, x)),
    'Desktop JSON payload includes Box, notes, portraits, and preferences.');

  const scriptTags = [...html.matchAll(/<script\b([^>]*)>/gi)];
  const remoteScripts = scriptTags.filter(m => /\bsrc\s*=\s*["']https?:/i.test(m[1] || '')).length;
  const remoteStyles = count(html, /<link\b[^>]*href\s*=\s*["']https?:/gi);
  add('offline_external_assets', remoteScripts === 0 && remoteStyles === 0 ? 'PASS' : 'WARN',
    `External script tags: ${remoteScripts}; external stylesheet links: ${remoteStyles}. Check any remote assets before claiming offline-complete.`);

  const marker = /function\s+(?:validate|verify)[A-Za-z0-9_]*(?:54|Disc|Substat|Roll)[A-Za-z0-9_]*\s*\(/i.test(html);
  add('54_word_legality_validator', marker ? 'PASS' : 'GAP',
    marker ? 'A likely 54-word/drive-disc validator entry point exists; inspect implementation and tests.' :
      'No clearly named 54-word/drive-disc legality validator found in canonical HTML. This remains an engineering gap; do not infer legality from score formulas.');
  add('desktop_product_version_marker',
    has(payload, "version: 'v70'") ? 'WARN' : 'PASS',
    has(payload, "version: 'v70'") ? 'Desktop payload still labels its version field v70. Determine whether this is a legacy schema marker before changing it.' :
      'No v70 literal found in desktop payload version field.');
}

if (home) {
  add('homepage_doctype', /^\s*<!doctype html>/i.test(home), 'HTML5 doctype present.');
  compileInlineScripts(home, 'homepage');
  add('homepage_feedback_limit', has(home, 'id="fb-detail" maxlength="450"'),
    'Public feedback detail remains limited to 450 characters under D-020.');
  add('homepage_no_silent_draft_truncation',
    !has(home, 'data.filter(valid).slice(0,30)') && !has(home, '.filter(valid).slice(0,30)'),
    'Draft loading/saving no longer silently truncates records at 30.');
  add('homepage_draft_limit_guard', has(home, "if(items.length>=30){toast('draftLimit');return;}"),
    'A new draft is visibly refused at the 30-record limit instead of silently dropping older drafts.');
  add('homepage_cross_tab_stale_guard',
    has(home, 'JSON.stringify(current)!==JSON.stringify(draftRenderSnapshot)') &&
    has(home, "window.addEventListener('storage'"),
    'Cross-tab draft changes refresh the list and stale actions are rejected.');
  add('homepage_accessibility_i18n',
    has(home, 'data-i18n-aria="entriesAria"') && count(home, /entriesAria:/g) === 4,
    'Main navigation aria-label is localized in all four languages.');
  add('homepage_public_disclosure', has(home, 'fb-public-confirm') && has(home, 'GitHub'),
    'Public GitHub disclosure remains present.');
  add('homepage_private_backend_disabled',
    /manualFeedbackUrl:\s*""/.test(home) && /APPS_SCRIPT_URL:\s*""/.test(home),
    'Unverified manual endpoint and Apps Script endpoint remain disabled.');
}

const failed = results.filter(x => x.status === 'FAIL');
const warnings = results.filter(x => x.status === 'WARN' || x.status === 'GAP');
const summary = {
  generatedAt: new Date().toISOString(),
  mode: 'static-only',
  htmlPath,
  homepagePath: homePath,
  passed: results.filter(x => x.status === 'PASS').length,
  warnings: warnings.length,
  failed: failed.length,
  results
};
const output = JSON.stringify(summary, null, 2);
console.log(output);
if (reportPath) fs.writeFileSync(path.resolve(ROOT, reportPath), output + '\n', 'utf8');
if (failed.length) process.exitCode = 1;
