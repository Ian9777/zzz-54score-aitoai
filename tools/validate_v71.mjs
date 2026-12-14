import fs from 'node:fs';
import http from 'node:http';
import vm from 'node:vm';
import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const htmlPath = 'shared/app/ZZZ54Score_v70_Source.html';
const html = fs.readFileSync(htmlPath, 'utf8');

// Static syntax validation for every inline JavaScript block.
const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi)];
let checked = 0;
for (const [, attrs, body] of scripts) {
  if (/\bsrc\s*=/.test(attrs)) continue;
  const type = (attrs.match(/\btype\s*=\s*["']([^"']+)["']/i) || [])[1] || '';
  if (type && !/(javascript|ecmascript)/i.test(type)) continue;
  if (!body.trim()) continue;
  checked += 1;
  new vm.Script(body, { filename: 'inline-script-' + checked + '.js' });
}
assert.ok(checked > 0, 'No inline JavaScript blocks were syntax-checked');

// Serve the real single-file app from a stable local origin so localStorage is available.
const server = http.createServer((req, res) => {
  res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
  res.end(html);
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const address = server.address();
const url = 'http://127.0.0.1:' + address.port + '/';
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1365, height: 900 } });
const pageErrors = [];
page.on('pageerror', error => pageErrors.push(String(error)));

try {
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#score-pct', { timeout: 30000 });
  await page.waitForSelector('#input-grid input[data-key]', { timeout: 30000 });

  // Edit a single-player panel value and verify debounced persistence.
  const firstInput = page.locator('#input-grid input[data-key]').first();
  const fieldKey = await firstInput.getAttribute('data-key');
  await firstInput.fill('12345');
  await page.waitForTimeout(700);
  const savedPrefs = await page.evaluate((key) => JSON.parse(localStorage.getItem('zzz_v34_prefs_v1') || '{}'), fieldKey);
  assert.equal(savedPrefs.raterValuesAgent, 'sunbringer');
  assert.equal(Number(savedPrefs.raterValues?.[fieldKey]), 12345);

  // Reload in the same origin/profile and verify the actual form value returns.
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#input-grid input[data-key]', { timeout: 30000 });
  const restoredInput = page.locator('#input-grid input[data-key="' + fieldKey + '"]');
  assert.equal(await restoredInput.inputValue(), '12345');

  // Save current panel into Box and confirm Box data remains in local storage.
  await page.locator('#btn-save-box').click();
  await page.waitForTimeout(150);
  let box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(box.sunbringer, 'Saving the current panel did not create a Box entry');

  // The new export must include panel preferences and single-player values, not only Box rows.
  await page.locator('.nav-btn[data-view="box"]').click();
  await page.locator('#btn-box-export').click();
  const exported = await page.locator('#io-modal-text').inputValue();
  const exportedPayload = JSON.parse(exported);
  assert.ok(exportedPayload.prefs && exportedPayload.prefs.raterValues, 'Full backup export omitted single-player panel data');
  await page.locator('#btn-close-io-modal').click();

  // Import a full backup and verify merge semantics preserve unrelated local Box entries.
  const importedPayload = {
    version: 'v71-candidate', schemaVersion: 2,
    savedAt: new Date().toISOString(),
    lang: 'zh-TW',
    box: { nekomata: { owned: true, pct: 88, modelPct: 112.3, m: 1, w: 1 } },
    prefs: {
      view: 'rater', agent: 'sunbringer', variantIdx: 0,
      raterM: 0, raterW: 1, raterStage: 'extreme',
      raterValuesAgent: 'sunbringer', raterValuesVariantIdx: 0,
      raterValues: { [fieldKey]: 23456 }
    }
  };
  await page.locator('#btn-box-import').click();
  await page.locator('#io-modal-text').fill(JSON.stringify(importedPayload));
  await page.locator('#btn-io-confirm').click();
  await page.waitForTimeout(450);
  box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(box.sunbringer && box.nekomata, 'Full JSON import did not merge with existing Box records');
  const importedPrefs = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_prefs_v1') || '{}'));
  assert.equal(Number(importedPrefs.raterValues?.[fieldKey]), 23456);

  // Invalid JSON and unsupported schema versions must not replace existing local data.
  const beforeInvalidImport = await page.evaluate(() => localStorage.getItem('zzz_v34_box_v1'));
  await page.locator('.nav-btn[data-view="box"]').click();
  await page.locator('#btn-box-import').click();
  await page.locator('#io-modal-text').fill('{not valid json');
  await page.locator('#btn-io-confirm').click();
  assert.equal(await page.evaluate(() => localStorage.getItem('zzz_v34_box_v1')), beforeInvalidImport);
  assert.ok(!(await page.locator('#io-modal-error').evaluate(el => el.classList.contains('hidden'))),
    'Invalid JSON should display a validation error');
  await page.locator('#io-modal-text').fill(JSON.stringify({ schemaVersion: 999, box: { nekomata: { owned: true, pct: 100 } } }));
  await page.locator('#btn-io-confirm').click();
  assert.equal(await page.evaluate(() => localStorage.getItem('zzz_v34_box_v1')), beforeInvalidImport);
  await page.locator('#btn-close-io-modal').click();

  // Reload again to verify imported single-player values survive the next session.
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.locator('.nav-btn[data-view="rater"]').click();
  await page.waitForSelector('#input-grid input[data-key]', { timeout: 30000 });
  assert.equal(await page.locator('#input-grid input[data-key="' + fieldKey + '"]').inputValue(), '23456');

  // A share URL must render the shared Box in a clean browser context without local saves.
  await page.locator('.nav-btn[data-view="box"]').click();
  await page.locator('#btn-box-share-url').click();
  const shareHash = await page.evaluate(() => location.hash);
  assert.ok(shareHash.startsWith('#share='), 'Share URL hash was not generated');
  const sharePage = await browser.newPage({ viewport: { width: 1365, height: 900 } });
  sharePage.on('pageerror', error => pageErrors.push(String(error)));
  await sharePage.goto(url + shareHash, { waitUntil: 'domcontentloaded' });
  await sharePage.waitForSelector('#box-owned-count', { timeout: 30000 });
  assert.equal(await sharePage.locator('#view-box').evaluate(el => !el.classList.contains('hidden')), true,
    'Shared Box view did not render in a clean context');
  const sharePayload = JSON.parse(Buffer.from(shareHash.slice(7), 'base64').toString('utf8'));
  assert.equal(sharePayload.box.nekomata[3], 112.3, 'Share URL dropped the unclamped model score');
  const legacyShareJson = JSON.stringify({ v: 14, view: 'box', box: { nekomata: [1, 1, 88] }, team: null });
  const legacyShareHash = '#share=' + Buffer.from(legacyShareJson, 'utf8').toString('base64');
  await sharePage.goto(url + legacyShareHash, { waitUntil: 'domcontentloaded' });
  await sharePage.waitForSelector('#box-owned-count', { timeout: 30000 });
  assert.equal(await sharePage.locator('#view-box').evaluate(el => !el.classList.contains('hidden')), true,
    'Legacy 3-field share URL did not render');
  await sharePage.close();
  await page.locator('#btn-close-share-modal').click();

  // Desktop modal must not expose unverified Windows BAT / EXE Builder controls.
  await page.locator('#btn-desktop-dl').click();
  assert.equal(await page.locator('#btn-dl-offline-html').evaluate(el => !el.classList.contains('hidden')), true);
  for (const id of ['btn-dl-win-bat', 'btn-dl-exe-builder', 'btn-bind-local-save', 'btn-dl-readme-txt']) {
    assert.equal(await page.locator('#' + id).evaluate(el => el.classList.contains('hidden')), true,
      'Unverified desktop control should be hidden: ' + id);
  }
  await page.locator('#btn-close-desktop-modal').click();

  // Responsive overflow matrix across all five views. 250/280px are diagnostic
  // widths matching unusually narrow split previews; the supported mobile floor is 320px.
  const responsiveDiagnostics = [];
  for (const view of ['rater', 'team', 'box', 'tier', 'team-tier']) {
    await page.locator('.nav-btn[data-view="' + view + '"]').click();
    for (const width of [1920, 1365, 1280, 1024, 768, 640, 414, 390, 375, 360, 320, 280, 250]) {
      await page.setViewportSize({ width, height: 844 });
      const dimensions = await page.evaluate(() => ({
        viewport: document.documentElement.clientWidth,
        content: document.documentElement.scrollWidth,
        body: document.body.scrollWidth
      }));
      responsiveDiagnostics.push({ view, width, ...dimensions,
        overflow: dimensions.content > dimensions.viewport + 2 });
      if (width >= 320) {
        assert.ok(dimensions.content <= dimensions.viewport + 2,
          'Horizontal overflow in ' + view + ' at ' + width + ': ' + JSON.stringify(dimensions));
      }
    }
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('.nav-btn[data-view="team-tier"]').click();
  const tierNameMetrics = await page.locator('#team-tier-container .team-tier-jump .text-white')
    .evaluateAll(els => els.map(el => ({
      writingMode: getComputedStyle(el).writingMode,
      wordBreak: getComputedStyle(el).wordBreak,
      width: el.getBoundingClientRect().width
    })));
  assert.ok(tierNameMetrics.every(item => item.writingMode === 'horizontal-tb' && item.wordBreak !== 'break-all' && item.width >= 200),
    'T-tier team names must remain horizontal and have usable mobile width: ' + JSON.stringify(tierNameMetrics));
  await page.setViewportSize({ width: 1365, height: 900 });

  // Verify v70.15 dynamic faction builder and v71 model/display score split are present.
  assert.ok(html.includes('function buildFactionSearchPresets()') && html.includes('...buildFactionSearchPresets()'),
    'Dynamic faction search builder was not ported');
  assert.equal((html.split('score(v) {').length - 1), 40, 'Expected all 40 v71 score variants');
  assert.equal((html.split('const pct = Math.min(105,').length - 1), 0, 'A score formula still clamps model output at 105');
  assert.ok(html.includes('const modelPct = Number.isFinite(Number(res.pct))') && html.includes('lastModelPct = modelPct'),
    'Model score and display score are not separated');
  assert.ok(html.includes('e.modelPct ?? e.pct ?? 80') && html.includes('schemaVersion: 2'),
    'Model score share field or schema version is missing');
  assert.ok(!html.includes('TRY_EXPLICIT_3153'), 'Machine-specific Python fallback label remains in generated BAT');
  assert.ok(!pageErrors.length, 'Browser page errors: ' + pageErrors.join(' | '));

  console.log(JSON.stringify({
    status: 'PASS',
    syntaxBlocks: checked,
    singlePanelSaveReload: 'PASS',
    boxSave: 'PASS',
    fullJsonExport: 'PASS',
    fullJsonImportMerge: 'PASS',
    panelValueRestoreAfterImport: 'PASS',
    invalidJsonAndSchemaPreserveData: 'PASS',
    shareLinkCleanContext: 'PASS',
    shareModelScoreFourthField: 'PASS',
    legacyShareBackwardCompatibility: 'PASS',
    dynamicFactionBuilder: 'PASS',
    modelDisplayScoreSplit40Variants: 'PASS',
    machineSpecificPathRemoved: 'PASS',
    desktopBuilderGate: 'PASS',
    responsiveAllFiveViews: 'PASS',\n    responsiveDiagnostics,
    tTierNamesHorizontal: 'PASS',
    pageErrors
  }, null, 2));
} finally {
  await browser.close();
  await new Promise(resolve => server.close(resolve));
}
