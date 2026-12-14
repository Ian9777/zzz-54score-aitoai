import fs from 'node:fs';
import http from 'node:http';
import vm from 'node:vm';
import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const sourceConfig = JSON.parse(fs.readFileSync('tools/qa/v71-source-config.json', 'utf8'));
const html = fs.readFileSync(sourceConfig.canonical_html, 'utf8');
const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi)];
let checked = 0;
for (const [, attrs, body] of scripts) {
  if (/\bsrc\s*=/.test(attrs)) continue;
  const type = (attrs.match(/\btype\s*=\s*["']([^"']+)["']/i) || [])[1] || '';
  if (type && !/(javascript|ecmascript)/i.test(type)) continue;
  if (!body.trim()) continue;
  checked++;
  new vm.Script(body, { filename: 'v71-inline-' + checked + '.js' });
}
assert.equal(checked, 2, 'Expected exactly two inline JavaScript blocks');
assert.ok(html.includes('zzz-54score-v71-offline.html'), 'Offline HTML filename is not v71');
assert.ok(html.includes('.ver_v71_schema2'), 'BAT launcher marker is not v71 schema v2');
assert.ok(html.includes('ZZZ-Profile-v71'), 'BAT browser profile is not isolated for v71');
assert.ok(!html.includes('zzz-54score-v70-offline.html'), 'Legacy offline HTML filename remains');
assert.ok(!html.includes('.ver_v70_fix8_pkg1'), 'Legacy FIX8 launcher marker remains');
assert.ok(html.includes('schema: "zzz54score.desktop"') || html.includes("schema: 'zzz54score.desktop'"), 'Desktop payload schema is missing');

const server = http.createServer((req, res) => {
  res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
  res.end(html);
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const address = server.address();
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1365, height: 900 } });
const pageErrors = [];
page.on('pageerror', error => pageErrors.push(String(error)));

try {
  await page.goto('http://127.0.0.1:' + address.port + '/', { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#score-pct', { timeout: 30000 });
  await page.waitForSelector('#input-grid input[data-key]', { timeout: 30000 });

  // Single-rater values must persist across reloads.
  const firstInput = page.locator('#input-grid input[data-key]').first();
  const fieldKey = await firstInput.getAttribute('data-key');
  await firstInput.fill('12345');
  await page.waitForTimeout(700);
  const prefs = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_prefs_v1') || '{}'));
  assert.equal(Number(prefs.raterValues?.[fieldKey]), 12345);
  const agentId = prefs.raterValuesAgent || prefs.agent;
  assert.ok(agentId, 'Saved preferences did not identify the active agent');
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#input-grid input[data-key]', { timeout: 30000 });
  assert.equal(await page.locator('#input-grid input[data-key="' + fieldKey + '"]').inputValue(), '12345');

  // Normal Box save: both modelPct and display pct must be present.
  await page.locator('#btn-save-box').click();
  await page.waitForTimeout(200);
  let box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(box[agentId], 'Saving the active panel did not create a Box entry');
  assert.ok(Number.isFinite(box[agentId].modelPct), 'Box did not persist modelPct');
  assert.ok(box[agentId].pct <= 105, 'Box display pct exceeded 105');
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#score-pct', { timeout: 30000 });
  box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(Number.isFinite(box[agentId]?.modelPct), 'Box modelPct was lost after reload');

  // Exercise the uncapped model path and save it into Box.
  const inputs = page.locator('#input-grid input[data-key]');
  const count = await inputs.count();
  for (let i = 0; i < count; i++) await inputs.nth(i).fill('999999');
  await page.waitForTimeout(150);
  const scoreState = await page.evaluate(() => ({
    model: eval('lastComputedModelPct'),
    display: Number((document.querySelector('#score-pct')?.textContent || '').replace('%', ''))
  }));
  assert.ok(Number.isFinite(scoreState.model) && scoreState.model > 105, 'Model score did not exceed 105');
  assert.equal(scoreState.display, 105, 'Display score should remain capped at 105');
  await page.locator('#btn-save-box').click();
  await page.waitForTimeout(200);
  box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(box[agentId].modelPct > 105, 'Box must retain uncapped modelPct');
  assert.equal(box[agentId].pct, 105, 'Box must retain capped display pct separately');

  // Share URL v15 must round-trip both values without clamping modelPct.
  const shareState = await page.evaluate(() => {
    const hash = encodeSharePayload();
    const payload = JSON.parse(decodeURIComponent(escape(atob(hash.slice(7)))));
    const decoded = decodeSharePayload(hash);
    const id = Object.keys(decoded.box)[0];
    return {
      version: payload.v,
      schema: payload.schema,
      modelPct: decoded.box[id].modelPct,
      pct: decoded.box[id].pct,
      id
    };
  });
  assert.equal(shareState.version, 15);
  assert.equal(shareState.schema, 'zzz54score.share');
  assert.ok(shareState.modelPct > 105, 'Share URL lost uncapped modelPct');
  assert.equal(shareState.pct, 105, 'Share URL display pct should remain capped');
  const legacyShareAccepted = await page.evaluate(() => {
    const legacy = { v: 14, view: 'box', box: { sunbringer: [0, 1, 105] }, team: null };
    const encoded = btoa(unescape(encodeURIComponent(JSON.stringify(legacy))));
    return decodeSharePayload('#share=' + encoded) !== null;
  });
  assert.equal(legacyShareAccepted, false, 'v71 must not accept legacy v14 share payloads');
  const desktopPayload = await page.evaluate((id) => buildFullDesktopPayload(), agentId);
  assert.equal(desktopPayload.version, 'v71');
  assert.equal(desktopPayload.schema, 'zzz54score.desktop');
  assert.equal(desktopPayload.schemaVersion, 2);
  assert.ok(desktopPayload.box[agentId].modelPct > 105);

  // JSON backup v2 must export/import the new schema and preserve both values.
  await page.evaluate(() => openIoModal('export'));
  const backupText = await page.locator('#io-modal-text').inputValue();
  const backup = JSON.parse(backupText);
  assert.equal(backup.schema, 'zzz54score.backup');
  assert.equal(backup.schemaVersion, 2);
  assert.ok(backup.box[agentId].modelPct > 105);
  await page.evaluate(() => openIoModal('import'));
  await page.locator('#io-modal-text').fill(JSON.stringify({ box: backup.box }));
  await page.locator('#btn-io-confirm').click();
  await page.waitForTimeout(100);
  assert.notEqual(await page.locator('#io-modal-error').textContent(), '', 'Legacy/unversioned JSON should be rejected');
  await page.locator('#io-modal-text').fill(backupText);
  await page.locator('#btn-io-confirm').click();
  await page.waitForTimeout(200);
  box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(box[agentId].modelPct > 105, 'JSON import lost uncapped modelPct');
  assert.equal(box[agentId].pct, 105, 'JSON import lost display pct');

  assert.deepEqual(pageErrors, [], 'Browser emitted uncaught page errors');
  console.log(JSON.stringify({
    result: 'PASS',
    canonical_html: sourceConfig.canonical_html,
    localStorage_rater_roundtrip: 'PASS',
    localStorage_box_modelPct_roundtrip: 'PASS',
    raw_model_above_105: scoreState.model,
    display_cap: scoreState.display,
    share_schema_v15_roundtrip: 'PASS',
    backup_schema_v2_roundtrip: 'PASS',
    legacy_schema_rejection: 'PASS',
    desktop_payload_schema_v2: 'PASS',
    v71_offline_package_isolation: 'PASS',
    inline_scripts_checked: checked
  }, null, 2));
} finally {
  await browser.close();
  await new Promise(resolve => server.close(resolve));
}
