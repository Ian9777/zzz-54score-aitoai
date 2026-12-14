#!/usr/bin/env node
// Run from repository root: node tools/qa/v71-formula-inventory.mjs
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';

function matchingEnd(source, open, left, right) {
  let depth = 0, quote = null, escaped = false;
  for (let i = open; i < source.length; i++) {
    const ch = source[i];
    if (quote) {
      if (escaped) escaped = false;
      else if (ch === '\\') escaped = true;
      else if (ch === quote) quote = null;
      continue;
    }
    if (ch === "'" || ch === '"' || ch === '`') { quote = ch; continue; }
    if (ch === left) depth++;
    else if (ch === right && --depth === 0) return i + 1;
  }
  throw new Error('Unclosed source block');
}
function blockAfter(source, marker, left, right) {
  const at = source.indexOf(marker);
  if (at < 0) throw new Error('Missing marker: ' + marker);
  const open = source.indexOf(left, at + marker.length);
  return source.slice(open, matchingEnd(source, open, left, right));
}
function countScoreDefinitions(source) {
  let state = 'code', quote = '', escaped = false, count = 0;
  for (let i = 0; i < source.length; i++) {
    const ch = source[i], next = source[i + 1];
    if (state === 'line') { if (ch === '\n') state = 'code'; continue; }
    if (state === 'block') { if (ch === '*' && next === '/') { state = 'code'; i++; } continue; }
    if (state === 'string') {
      if (escaped) escaped = false;
      else if (ch === '\\') escaped = true;
      else if (ch === quote) state = 'code';
      continue;
    }
    if (ch === '/' && next === '/') { state = 'line'; i++; continue; }
    if (ch === '/' && next === '*') { state = 'block'; i++; continue; }
    if (ch === "'" || ch === '"' || ch === '`') { state = 'string'; quote = ch; continue; }
    if (/[A-Za-z0-9_$]/.test(ch)) continue;
    const match = source.slice(i + 1).match(/^score\s*\(\s*v\s*\)\s*\{/);
    if (match) {
      const before = source[i] || '';
      if (!/[A-Za-z0-9_$]/.test(before)) count++;
    }
  }
  return count;
}

const sourceConfig = JSON.parse(await readFile('tools/qa/v71-source-config.json', 'utf8'));
const html = await readFile(sourceConfig.canonical_html, 'utf8');
const scripts = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
  .map(m => m[1]).filter(s => s.trim());
if (scripts.length !== 2) throw new Error('Expected 2 inline scripts; got ' + scripts.length);
scripts.forEach((s, i) => new vm.Script(s, { filename: 'v71-' + i + '.js' }));
const js = scripts.join('\n');
const orderBlock = blockAfter(js, 'const ORDER_KEYS =', '[', ']');
const orderIds = [...orderBlock.matchAll(/'([a-z0-9_]+)'/g)].map(m => m[1]);
const theoryBlock = blockAfter(js, 'const THEORY_MEASURED_AGENT_IDS = new Set(', '[', ']');
const historicalTheoryIds = [...theoryBlock.matchAll(/'([a-z0-9_]+)'/g)].map(m => m[1]);
const sourceStatusEmpty = /const AGENT_DATA_SOURCE_STATUS = Object\.freeze\(\{\}\)/.test(js);
const scoreFunctions = countScoreDefinitions(js);
const sharedModels = ['makeAttackAgent', 'makeAnomalyAgent', 'makeRuptureAgent', 'makeSupportDefenseAgent'];
const modelPresence = Object.fromEntries(sharedModels.map(name => [name, new RegExp('function ' + name + '\\s*\\(').test(js)]));
const attackConfigs = blockAfter(js, 'const ATTACK_CONFIGS =', '[', ']');
const anomalyConfigs = blockAfter(js, 'const ANOM_CONFIGS =', '[', ']');
const countConfigIds = block => (block.match(/"id"\s*:/g) || []).length;
const report = {
  product_source: sourceConfig.canonical_html,
  unique_agent_ids: orderIds.length,
  unique_agent_ids_distinct: new Set(orderIds).size,
  historical_theory_measured_labels: historicalTheoryIds.length,
  historical_theory_labels_distinct: new Set(historicalTheoryIds).size,
  no_historical_theory_id_outside_order: historicalTheoryIds.every(id => orderIds.includes(id)),
  historically_unmeasured_count: orderIds.length - historicalTheoryIds.length,
  interpretation: 'Historical v70.15 status labels only; not a fresh formula or 54-roll legality verification.',
  source_status_registry_empty: sourceStatusEmpty,
  source_status_unverified_count: sourceStatusEmpty ? orderIds.length : null,
  inline_scripts: scripts.length,
  score_function_definitions: scoreFunctions,
  shared_model_factories: modelPresence,
  attack_config_count: countConfigIds(attackConfigs),
  anomaly_config_count: countConfigIds(anomalyConfigs),
};
const checks = [
  report.unique_agent_ids === 60 && report.unique_agent_ids_distinct === 60,
  report.historical_theory_measured_labels === 44 && report.historical_theory_labels_distinct === 44,
  report.no_historical_theory_id_outside_order,
  report.historically_unmeasured_count === 16,
  report.source_status_registry_empty,
  report.score_function_definitions === 40,
  Object.values(modelPresence).every(Boolean),
  report.attack_config_count === 14,
  report.anomaly_config_count === 9,
];
console.log(JSON.stringify(report, null, 2));
console.log('Inventory assertions: ' + checks.filter(Boolean).length + '/' + checks.length);
if (checks.some(ok => !ok)) process.exitCode = 1;
