#!/usr/bin/env node
/**
 * v71 HTML save-guard and manual-input compatibility regression checks.
 * Run from repository root:
 *   node docs/testing/2026-12-19-v71-wp07-html-save-guard-static-tests.mjs
 *
 * Compiles inline JavaScript and executes production sanitizers / compatibility
 * helpers with synthetic inputs. Not a substitute for browser or Windows tests.
 */
const fs = require('node:fs');
const assert = require('node:assert/strict');

const htmlPath = 'shared/app/ZZZ54Score_v70_Source.html';
const html = fs.readFileSync(htmlPath, 'utf8');
const scripts = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
  .map(match => match[1])
  .filter(body => body.trim());

assert.ok(scripts.length > 0, 'Expected inline application scripts');
scripts.forEach((body, index) => {
  assert.doesNotThrow(() => new Function(body), 'Inline script ' + index + ' must parse');
});

const helperMatch = html.match(/function sanitizeTeamSlots\(rawSlots\) \{[\s\S]*?\n    \}/);
assert.ok(helperMatch, 'Production sanitizeTeamSlots function must exist');
const buildHelper = new Function('AGENTS', 'return (' + helperMatch[0] + ');');
const sanitizeTeamSlots = buildHelper({ alpha: {}, beta: {}, gamma: {} });

const helperStart = html.indexOf('function makeRuptureAgent(');
const agentStart = html.indexOf('const AGENTS = {', helperStart);
const agentEnd = html.indexOf('\n    };', agentStart);
assert.ok(helperStart >= 0 && agentStart > helperStart && agentEnd > agentStart,
  'Production AGENTS data and helper functions must be locatable');
const agentSource = html.slice(helperStart, agentEnd + 7);
const AGENTS = new Function(agentSource + '\nreturn AGENTS;')();
const compatibilityStart = html.indexOf('function canPreserveSameAgentVariantValues(');
const compatibilityEnd = html.indexOf('\n    }', compatibilityStart) + 6;
assert.ok(compatibilityStart >= 0 && compatibilityEnd > compatibilityStart,
  'Production variant compatibility helper must exist');
const canPreserve = new Function('AGENTS',
  'return (' + html.slice(compatibilityStart, compatibilityEnd) + ');')(AGENTS);
for (const [agent, from, to] of [
  ['miyabi', 0, 1], ['miyabi', 1, 0], ['yixuan', 0, 1], ['yixuan', 1, 0],
]) {
  assert.equal(canPreserve(agent, from, to), true, agent + ' compatible M variant transition');
}
assert.equal(canPreserve('miyabi', 0, 8), false, 'Invalid variant must not preserve values');
const compatibleVariantCases = 4;

const valid = [
  { id: 'alpha', pct: 85, m: 2, w: 1 },
  { id: 'beta', pct: 0, m: 0, w: 0 },
  { id: 'gamma', pct: 105, m: 6, w: 5 },
];
const cases = [
  ['valid slots', valid, true],
  ['wrong slot count', valid.slice(0, 2), false],
  ['unknown agent', [{ ...valid[0], id: 'unknown' }, valid[1], valid[2]], false],
  ['NaN percentage', [{ ...valid[0], pct: NaN }, valid[1], valid[2]], false],
  ['infinite percentage', [{ ...valid[0], pct: Infinity }, valid[1], valid[2]], false],
  ['percentage over cap', [{ ...valid[0], pct: 105.1 }, valid[1], valid[2]], false],
  ['fractional mindscape', [{ ...valid[0], m: 2.5 }, valid[1], valid[2]], false],
  ['refinement over cap', [{ ...valid[0], w: 6 }, valid[1], valid[2]], false],
  ['array slot', [valid[0], [], valid[2]], false],
];
for (const [name, input, expected] of cases) {
  assert.equal(Boolean(sanitizeTeamSlots(input)), expected, name);
}

const preservedSameVariantCalls = html.split("selectAgent(state.agent, state.variantIdx, 'keep')").length - 1;
assert.equal(preservedSameVariantCalls, 5,
  'W selection, three W0 same-variant actions, and language refresh preserve panel values');

for (const token of [
  'notesStorageReadBlocked',
  'portraitsStorageReadBlocked',
  'prefsStorageReadBlocked',
  'if (boxStorageReadBlocked || notesStorageReadBlocked || portraitsStorageReadBlocked || prefsStorageReadBlocked)',
  'Invalid player save section:',
  'Linked JSON contains an invalid ',
  'Native save root/Box schema is invalid.',
  '目前數值高於此配置的參考上限；已保留原值，不會自動降低。',
  'canPreserveSameAgentVariantValues',
]) {
  assert.ok(html.includes(token), 'Missing save protection invariant: ' + token);
}

console.log('PASS: ' + scripts.length + ' inline scripts parse; ' +
  cases.length + ' team-slot fixtures pass; ' + compatibleVariantCases +
  ' C1 variant pairs pass; same-variant keep callsites=' + preservedSameVariantCalls + '.');
