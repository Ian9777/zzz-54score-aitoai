import fs from 'node:fs';
import http from 'node:http';
import vm from 'node:vm';
import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const sourceConfig = JSON.parse(fs.readFileSync('tools/qa/v71-source-config.json', 'utf8'));
const html = fs.readFileSync(sourceConfig.canonical_html, 'utf8');
const scripts = [...html.matchAll(/<script\\b([^>]*)>([\\s\\S]*?)<\\/script\\s*>/gi)];
let checked = 0;
for (const [, attrs, body] of scripts) {
  if (/\\bsrc\\s*=/.test(attrs)) continue;
  const type = (attrs.match(/\\btype\\s*=\\s*["']([^"']+)["']/i) || [])[1] || '';
  if (type && !/(javascript|ecmascript)/i.test(type)) continue;
  if (!body.trim()) continue;
  checked++;
  new vm.Script(body, { filename: 'v71-inline-' + checked + '.js' });
}
assert.equal(checked, 2, 'Expected exactly two inline JavaScript blocks');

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

  // Verify the actual localStorage round-trip for the active single-player panel.
  const firstInput = page.locator('#input-grid input[data-key]').first();
  const fieldKey = await firstInput.getAttribute('data-key');
  await firstInput.fill('12345');
  await page.waitForTimeout(700);
  let prefs = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_prefs_v1') || '{}'));
  assert.equal(Number(prefs.raterValues?.[fieldKey]), 12345);
  const agentId = prefs.raterValuesAgent || prefs.agent;
  assert.ok(agentId, 'Saved preferences did not identify the active agent');

  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#input-grid input[data-key]', { timeout: 30000 });
  assert.equal(await page.locator('#input-grid input[data-key="' + fieldKey + '"]').inputValue(), '12345');

  // Verify Box save and browser-restart persistence.
  await page.locator('#btn-save-box').click();
  await page.waitForTimeout(200);
  let box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(box[agentId], 'Saving the active panel did not create a Box entry');
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#score-pct', { timeout: 30000 });
  box = await page.evaluate(() => JSON.parse(localStorage.getItem('zzz_v34_box_v1') || '{}'));
  assert.ok(box[agentId], 'Box entry was not retained after reload');

  // Verify the model can exceed 105 while the user-facing score remains capped.
  const inputs = page.locator('#input-grid input[data-key]');
  const count = await inputs.count();
  for (let i = 0; i < count; i++) await inputs.nth(i).fill('999999');
  await page.waitForTimeout(150);
  const scoreState = await page.evaluate(() => ({
    model: eval('lastComputedModelPct'),
    display: Number((document.querySelector('#score-pct')?.textContent || '').replace('%', ''))
  }));
  assert.ok(Number.isFinite(scoreState.model), 'Uncapped model output is not finite');
  assert.ok(scoreState.model > 105, 'Test inputs did not exercise the uncapped-above-105 path');
  assert.ok(scoreState.display <= 105, 'Display score exceeded the 105% cap');
  assert.equal(scoreState.display, 105, 'Display should remain at the 105% cap for this test case');

  assert.deepEqual(pageErrors, [], 'Browser emitted uncaught page errors');
  console.log(JSON.stringify({
    result: 'PASS',
    canonical_html: sourceConfig.canonical_html,
    localStorage_rater_roundtrip: 'PASS',
    localStorage_box_roundtrip: 'PASS',
    raw_model_above_105: scoreState.model,
    display_cap: scoreState.display,
    inline_scripts_checked: checked
  }, null, 2));
} finally {
  await browser.close();
  await new Promise(resolve => server.close(resolve));
}
