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

const sharedHelperStart = html.indexOf('function getCritRateStatusNote(');
const helperStart = html.indexOf('function makeAttackAgent(');
const agentEnd = html.indexOf('const ROLES =', helperStart);
assert.ok(sharedHelperStart >= 0 && helperStart > sharedHelperStart && agentEnd > helperStart,
  'Production CRIT helpers, AGENTS factories and generated agent configs must be locatable');
const agentSource = html.slice(sharedHelperStart, agentEnd);
const AGENTS = new Function('currentLang', agentSource + '\nreturn AGENTS;')('zh-TW');
const critHelperStart = html.indexOf('function getCritRateStatusNote(');
const critHelperEnd = html.indexOf('\n    }', critHelperStart) + 6;
assert.ok(critHelperStart >= 0 && critHelperEnd > critHelperStart,
  'Shared CRIT status helper must exist');
const getCritRateStatusNote = new Function(
  'return (' + html.slice(critHelperStart, critHelperEnd) + ');'
)();
const critUnderNote = getCritRateStatusNote(84.9, 15, 85);
const critExactNote = getCritRateStatusNote(85, 15, 85);
const critOverNote = getCritRateStatusNote(87, 15, 85);
assert.ok(critUnderNote.includes('未暴擊風險'), 'CRIT below 100% must warn about missed critical hits');
assert.ok(critExactNote.includes('正好 100%'), 'CRIT at 100% must be described as exact');
assert.ok(critOverNote.includes('超出 100%') && critOverNote.includes('不會直接扣分'),
  'CRIT over 100% must explain overflow without inventing a score penalty');
assert.ok(getCritRateStatusNote(99.9, 0.1, 99.9).includes('正好 100%'),
  'One-decimal floating point sums must not misclassify an exact 100% threshold');

const variantCritNotes = [
  'getCritRateStatusNote(v.cr, 12, 88)',
  'getCritRateStatusNote(v.cr, 27, 73)',
  'getCritRateStatusNote(v.cr, 32, 68)',
  'getCritRateStatusNote(v.cr, 42, 58)',
  'getCritRateStatusNote(v.cr, crInBonus, targetCr)',
  'getCritRateStatusNote(v.cr, 50, 50)',
  'getCritRateStatusNote(v.cr, 24, 76)',
  'getCritThresholdStatusNote(v.cr, 44, 200, \'二次銳暴率\')',
  'getCritThresholdStatusNote(v.cr, 43, 200, \'二次銳暴率\')',
  '超出|超額',
  '局外 50.6% 對應進戰 100.6%',
  '局外 43.4% 對應進戰 100.4%',
  '局外74.6%加進戰25%為99.6%',
  '進戰為99.0%，仍差1.0%',
  '局外33.8%對應進戰99.8%',
  '局外80.2%對應進戰100.2%',
];
variantCritNotes.forEach(token => assert.ok(html.includes(token), 'Missing CRIT helper use: ' + token));
const sharedCritStatusCases = 7;

const critThresholdStart = html.indexOf('function getCritThresholdStatusNote(');
const critThresholdEnd = html.indexOf('\n    }', critThresholdStart) + 6;
assert.ok(critThresholdStart >= 0 && critThresholdEnd > critThresholdStart,
  'Generic CRIT conversion threshold helper must exist');
const getCritThresholdStatusNote = new Function(
  'return (' + html.slice(critThresholdStart, critThresholdEnd) + ');'
)();
assert.ok(getCritThresholdStatusNote(154.5, 44, 200, '二次銳暴率').includes('還差 1.5%'),
  '198.5% must not be described as reaching a 200% cap');
assert.ok(getCritThresholdStatusNote(156, 44, 200, '二次銳暴率').includes('正好達到 200%'),
  'Exactly 200% must be described accurately');
assert.ok(getCritThresholdStatusNote(157, 44, 200, '二次銳暴率').includes('超額不增加轉化收益'),
  'Over 200% must explain that excess has no conversion benefit');
assert.ok(getCritThresholdStatusNote(199.9, 0.1, 200, '二次銳暴率').includes('正好達到 200%'),
  'One-decimal sums must not misclassify an exact 200% conversion threshold');
const sharpCritCases = 4;

const attackFactoryStart = html.indexOf('function makeAttackAgent(');
const attackFactoryEnd = html.indexOf('function makeAnomalyAgent(', attackFactoryStart);
assert.ok(attackFactoryStart >= 0 && attackFactoryEnd > attackFactoryStart,
  'Production attack-agent factory must be locatable');
const makeAttackAgent = new Function('cfg', 'currentLang',
  html.slice(critHelperStart, critHelperEnd) +
  html.slice(attackFactoryStart, attackFactoryEnd) + '\nreturn makeAttackAgent(cfg);');
const attackFixture = {
  name: 'Crit fixture', tag: 'fixture', role: '強攻', accent: 'blue', crIn: 15,
  discs: [], tier: 'T0', label: 'fixture', sub: '', reason: '',
  atk: 3000, cr: 85, cd: 200, pen: 20, cdIn: 40, isPen5: false,
};
const attackScore = makeAttackAgent(attackFixture, 'zh-TW').variants[0].score;
const critAtCap = attackScore({ atk: 3000, cr: 85, cd: 200, pen: 20 });
const critUnder = attackScore({ atk: 3000, cr: 84.9, cd: 200, pen: 20 });
const critOver = attackScore({ atk: 3000, cr: 87, cd: 200, pen: 20 });
assert.ok(critUnder.notes.some(note => note.includes('尚未達 100%') && note.includes('未暴擊風險')),
  'Below 100% in-combat CRIT must warn about missed critical hits');
assert.ok(critAtCap.notes.some(note => note.includes('正好 100%')),
  'Exactly 100% in-combat CRIT must be described accurately');
assert.ok(critOver.notes.some(note => note.includes('超出 100%') && note.includes('不會直接扣分')),
  'CRIT overflow must be disclosed without claiming a direct score penalty');
assert.equal(critOver.pct, critAtCap.pct,
  'CRIT above 100% must not score above the capped 100% rate');
const critTruthCases = 4;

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

const persistenceStart = html.indexOf('function syncDesktopDiskSave()');
const persistenceEnd = html.indexOf('let isBootstrapping = true;', persistenceStart);
assert.ok(persistenceStart >= 0 && persistenceEnd > persistenceStart,
  'Production native/linked persistence queue functions must be locatable');
const persistenceSource = html.slice(persistenceStart, persistenceEnd);

function makeFlushHarness(options) {
  const state = { nativeWrites: 0, linkedWrites: 0, cleared: [], timers: [], toasts: [] };
  const nativeApi = {
    write_save: async function () {
      state.nativeWrites += 1;
      return options.nativeFail ? false : true;
    },
  };
  const linkedHandle = {
    createWritable: async function () {
      return {
        write: async function () {
          state.linkedWrites += 1;
          if (options.linkedFail) throw new Error('synthetic linked write failure');
        },
        close: async function () {},
        abort: async function () {},
      };
    },
  };
  const deps = {
    window: {
      pywebview: { api: nativeApi },
      addEventListener: function (name, callback) { state.listeners = state.listeners || {}; state.listeners[name] = callback; },
    },
    isViewingSharedSnapshot: !!options.snapshot,
    boxStorageReadBlocked: !!options.blocked,
    notesStorageReadBlocked: false,
    portraitsStorageReadBlocked: false,
    prefsStorageReadBlocked: false,
    boxStorageRecoveryWarned: false,
    desktopDiskSaveWarned: false,
    linkedFileSaveWarned: false,
    desktopDiskSaveLastOk: true,
    linkedFileSaveLastOk: true,
    desktopDiskSaveChain: Promise.resolve(),
    linkedFileSaveChain: Promise.resolve(),
    linkedFileHandle: linkedHandle,
    fileSaveTimer: null,
    setTimeout: function (callback) { state.timers.push(callback); return 42; },
    clearTimeout: function (id) { state.cleared.push(id); },
    showShareToast: function (message) { state.toasts.push(message); },
    currentLang: 'zh-TW',
    localizeText: function (message) { return message; },
    buildFullDesktopPayload: function () { return { box: { synthetic: true } }; },
  };
  const factory = new Function('deps',
    'const {window,isViewingSharedSnapshot,boxStorageReadBlocked,notesStorageReadBlocked,portraitsStorageReadBlocked,prefsStorageReadBlocked,boxStorageRecoveryWarned}=deps;' +
    'let {desktopDiskSaveWarned,linkedFileSaveWarned,desktopDiskSaveLastOk,linkedFileSaveLastOk,desktopDiskSaveChain,linkedFileSaveChain,linkedFileHandle,fileSaveTimer}=deps;' +
    'const {setTimeout,clearTimeout,showShareToast,currentLang,localizeText,buildFullDesktopPayload}=deps;' +
    persistenceSource +
    'return {flushPendingSaves,getStatus:function(){return {desktopDiskSaveLastOk,linkedFileSaveLastOk};}};');
  return { api: factory(deps), state: state };
}

const flushSuccess = makeFlushHarness({});
assert.equal(await flushSuccess.api.flushPendingSaves(), true, 'Native and linked flush success');
assert.equal(flushSuccess.state.nativeWrites, 1);
assert.equal(flushSuccess.state.linkedWrites, 1);
const flushNativeFailure = makeFlushHarness({ nativeFail: true });
assert.equal(await flushNativeFailure.api.flushPendingSaves(), false, 'Native write failure blocks close');
const flushLinkedFailure = makeFlushHarness({ linkedFail: true });
assert.equal(await flushLinkedFailure.api.flushPendingSaves(), false, 'Linked write failure blocks close');
const flushBlocked = makeFlushHarness({ blocked: true });
assert.equal(await flushBlocked.api.flushPendingSaves(), true, 'Corruption guard does not issue overwrite writes');
assert.equal(flushBlocked.state.nativeWrites + flushBlocked.state.linkedWrites, 0);
const flushSnapshot = makeFlushHarness({ snapshot: true });
assert.equal(await flushSnapshot.api.flushPendingSaves(), true, 'Shared snapshot close does not write player data');
assert.equal(flushSnapshot.state.nativeWrites + flushSnapshot.state.linkedWrites, 0);
const flushCases = 5;

const validatorsStart = html.indexOf('function isValidBoxData(');
const validatorsEnd = html.indexOf('function sanitizeNotesData(', validatorsStart);
assert.ok(validatorsStart >= 0 && validatorsEnd > validatorsStart,
  'Production player-data section validators must exist');
const validatorSource = html.slice(validatorsStart, validatorsEnd);
const validators = new Function('AGENTS', 'sanitizeTeamSlots',
  validatorSource + '\nreturn { isValidBoxData, isValidNotesData, isValidPortraitsData, isValidPrefsData, isValidDesktopPayload, isValidW0ByVariant };'
)(AGENTS, sanitizeTeamSlots);
const presetsStart = html.indexOf('const W0_CUSTOM_PRESETS = {');
const presetsEnd = html.indexOf('\n    };', presetsStart);
assert.ok(presetsStart >= 0 && presetsEnd > presetsStart, 'W0 preset table must be locatable');
const W0_CUSTOM_PRESETS = new Function('return (' +
  html.slice(html.indexOf('{', presetsStart), presetsEnd + 6) + ');')();
const w0HelperStart = html.indexOf('function getW0ContextKey(');
const w0HelperEnd = html.indexOf('// 0+0 ~ 6+5', w0HelperStart);
assert.ok(w0HelperStart >= 0 && w0HelperEnd > w0HelperStart, 'Per-variant W0 helper functions must exist');
const w0State = {
  agent: 'miyabi', variantIdx: 0, raterW0Tier: 'f2pRank',
  raterW0Custom: { preset: '', presetName: '', deltas: {} },
  raterW0ByVariant: {},
};
let w0SaveCalls = 0;
const w0Helpers = new Function('state', 'AGENTS', 'W0_CUSTOM_PRESETS', 'savePrefs',
  html.slice(w0HelperStart, w0HelperEnd) +
  '\nreturn { getW0ContextKey, activateW0Variant, saveW0VariantSettings };'
)(w0State, AGENTS, W0_CUSTOM_PRESETS, function () { w0SaveCalls += 1; });
w0State.raterW0Tier = 'custom';
w0State.raterW0Custom = { preset: '', presetName: 'Manual', deltas: { ap: 45 } };
assert.equal(w0Helpers.saveW0VariantSettings(), true);
w0State.agent = 'yixuan';
w0State.variantIdx = 0;
w0Helpers.activateW0Variant();
assert.equal(w0State.raterW0Tier, 'f2pRank', 'W0 settings must not leak to another agent');
w0State.agent = 'miyabi';
w0State.variantIdx = 0;
w0Helpers.activateW0Variant();
assert.equal(w0State.raterW0Custom.deltas.ap, 45, 'W0 settings restore for the same agent and variant');
w0State.variantIdx = 1;
w0Helpers.activateW0Variant();
assert.equal(w0State.raterW0Tier, 'f2pRank', 'W0 settings remain isolated by variant');
assert.equal(w0SaveCalls, 1);
w0State.agent = 'zhao';
w0State.variantIdx = 0;
w0State.raterW0Tier = 'custom';
w0State.raterW0Custom = {
  preset: 'tusks_of_fury', presetName: 'Test preset', deltas: { imp: 0 },
};
assert.equal(w0Helpers.saveW0VariantSettings(), true);
assert.equal(Object.hasOwn(w0State.raterW0ByVariant['zhao::m0'].custom.deltas, 'imp'), false,
  'Role preset fields absent from the active variant must not poison the saved prefs schema');
assert.equal(validators.isValidW0ByVariant(w0State.raterW0ByVariant), true,
  'Saved W0 map must pass its own exact-variant schema validator');
const w0PresetCompatibilityCases = 2;
const w0MapValid = validators.isValidW0ByVariant({
  'miyabi::m0': { tier: 'custom', custom: { preset: '', presetName: 'Manual', deltas: { ap: 45 } } },
});
assert.equal(w0MapValid, true);
assert.equal(validators.isValidW0ByVariant({ 'unknown::m0': { tier: 'custom' } }), false);
assert.equal(validators.isValidW0ByVariant({ 'miyabi::m0': { tier: 'custom', custom: { deltas: { future: 45 } } } }), false);
const miyabiM0Keys = new Set(AGENTS.miyabi.variants.find(v => v.id === 'm0').fields.map(field => field.key));
const foreignVariantKey = Object.values(AGENTS).flatMap(agent =>
  (agent.variants || []).flatMap(variant => (variant.fields || []).map(field => field.key))
).find(key => !miyabiM0Keys.has(key));
if (foreignVariantKey) {
  assert.equal(validators.isValidW0ByVariant({
    'miyabi::m0': { tier: 'custom', custom: { deltas: { [foreignVariantKey]: 45 } } },
  }), false, 'W0 deltas must be valid for the exact agent variant');
}
const w0IsolationCases = 7;

const remielNotes = (values) => AGENTS.remiel.variants[0].score(values).notes;
const remielLowAp = remielNotes({ atk: 3997, ap: 0, pen: 54 });
assert.ok(remielLowAp.some(note => note.includes('異常精通 0') && note.includes('尚有空間')));
assert.ok(remielLowAp.some(note => note.includes('穿透值已達 54')));
const remielOverAtk = remielNotes({ atk: 4001, ap: 574, pen: 54 });
assert.ok(remielOverAtk.some(note => note.includes('已超過 4,000 核心上限')));
assert.ok(remielOverAtk.some(note => note.includes('異常精通已達 574')));
assert.ok(remielOverAtk.some(note => note.includes('穿透值已達 54')));
const kafkaApOnly = AGENTS.kafka.variants[0].score({ atk: 2999, ap: 518, er: 1.2, pen: 54 }).notes;
assert.ok(kafkaApOnly.some(note => note.includes('異常精通已達前瞻參考基準 518')));
assert.ok(kafkaApOnly.some(note => note.includes('尚有空間') && note.includes('2.16')));
const kafkaErOnly = AGENTS.kafka.variants[0].score({ atk: 2999, ap: 0, er: 2.16, pen: 54 }).notes;
assert.ok(kafkaErOnly.some(note => note.includes('異常精通 0')));
assert.ok(kafkaErOnly.some(note => note.includes('能量自動回復已達前瞻參考基準 2.16')));
const astraAtkOnly = AGENTS.astra.variants[0].score({ atk: 3429, er: 0, cr: 0, cd: 0 }).notes;
assert.ok(astraAtkOnly.some(note => note.includes('吃滿 +1,200 攻擊增益')));
assert.ok(astraAtkOnly.some(note => note.includes('尚未達 2.40')));
const astraErOnly = AGENTS.astra.variants[0].score({ atk: 0, er: 2.4, cr: 0, cd: 0 }).notes;
assert.ok(astraErOnly.some(note => note.includes('尚未達 3,429')));
assert.ok(astraErOnly.some(note => note.includes('已達 2.40')));
const robinHpOnly = AGENTS.robin.variants[0].score({ hp: 26000, er: 0, cr: 0, cd: 0 }).notes;
assert.ok(robinHpOnly.some(note => note.includes('生命已達 26,000')));
assert.ok(robinHpOnly.some(note => note.includes('尚未達 1.92')));
const robinErOnly = AGENTS.robin.variants[0].score({ hp: 0, er: 1.92, cr: 0, cd: 0 }).notes;
assert.ok(robinErOnly.some(note => note.includes('未達 26,000')));
assert.ok(robinErOnly.some(note => note.includes('能量自動回復已達 1.92')));
const lucyAtkOnly = AGENTS.lucy.variants[0].score({ atk: 2500, er: 0, cr: 0 }).notes;
assert.ok(lucyAtkOnly.some(note => note.includes('攻擊力已達 2,500')));
assert.ok(lucyAtkOnly.some(note => note.includes('尚未達 2.50')));
const lucyErOnly = AGENTS.lucy.variants[0].score({ atk: 0, er: 2.5, cr: 0 }).notes;
assert.ok(lucyErOnly.some(note => note.includes('攻擊力未達 2,500')));
assert.ok(lucyErOnly.some(note => note.includes('已達 2.50')));
const pulchraCritOnly = AGENTS.pulchra.variants[0].score({ cr: 50, imp: 0, atk: 0 }).notes;
assert.ok(pulchraCritOnly.some(note => note.includes('符合山大王')));
assert.ok(pulchraCritOnly.some(note => note.includes('衝擊力 0')));
const pulchraImpactOnly = AGENTS.pulchra.variants[0].score({ cr: 0, imp: 168, atk: 0 }).notes;
assert.ok(pulchraImpactOnly.some(note => note.includes('尚未達 50%')));
assert.ok(pulchraImpactOnly.some(note => note.includes('衝擊力已達 168')));
const piperAtGraduation = AGENTS.piper.variants[0].score({ atk: 2550, ap: 344, pen: 27 }).notes;
assert.ok(piperAtGraduation.some(note => note.includes('80% 大畢業參考區間') && note.includes('尚未到極限 430')));
const piperAtCap = AGENTS.piper.variants[0].score({ atk: 2550, ap: 430, pen: 27 }).notes;
assert.ok(piperAtCap.some(note => note.includes('已達 30 詞理論參考上限 430')));
const piperBelowGraduation = AGENTS.piper.variants[0].score({ atk: 2550, ap: 343, pen: 27 }).notes;
assert.ok(piperBelowGraduation.some(note => note.includes('距離大畢業參考線 344')));
const compoundThresholdCases = 22;

let runtimeAgentCount = 0;
let runtimeVariantCount = 0;
let runtimeFieldCount = 0;
let runtimeScoreChecks = 0;
for (const [agentId, agent] of Object.entries(AGENTS)) {
  runtimeAgentCount += 1;
  for (const variant of agent.variants || []) {
    runtimeVariantCount += 1;
    runtimeFieldCount += (variant.fields || []).length;
    for (const mode of ['zero', 'max']) {
      const values = Object.fromEntries((variant.fields || []).map(field => [
        field.key, mode === 'zero' ? 0 : field.maxVal,
      ]));
      const result = variant.score(values);
      runtimeScoreChecks += 1;
      assert.ok(Number.isFinite(result.pct),
        agentId + '/' + variant.id + ' ' + mode + ' score must be finite');
      if (mode === 'max') {
        assert.ok(Math.abs(result.pct - 100) <= 0.05,
          agentId + '/' + variant.id + ' theoretical max fields must normalize to 100%');
      }
      assert.ok(Array.isArray(result.notes),
        agentId + '/' + variant.id + ' ' + mode + ' notes must be an array');
      for (const bar of result.bars || []) {
        assert.ok(Number.isFinite(bar.cur) && Number.isFinite(bar.max),
          agentId + '/' + variant.id + ' ' + mode + ' bar values must be finite');
      }
    }
  }
}
assert.equal(runtimeAgentCount, 60, 'Runtime AGENTS count changed; refresh the inventory baseline');
assert.equal(runtimeVariantCount, 62, 'Runtime variant count changed; refresh the inventory baseline');
assert.equal(runtimeFieldCount, 245, 'Runtime field-instance count changed; refresh the inventory baseline');
assert.equal(runtimeScoreChecks, 124, 'Each variant must pass zero/max score fixtures');
const fullRuntimeSmokeCases = runtimeScoreChecks;

const rollBreakdownStart = html.indexOf('const AGENT_ROLL_BREAKDOWNS =');
const rollObjectStart = html.indexOf('{', rollBreakdownStart);
assert.ok(rollBreakdownStart >= 0 && rollObjectStart > rollBreakdownStart,
  'AGENT_ROLL_BREAKDOWNS source must be locatable');
let rollDepth = 0;
let rollQuote = null;
let rollEscape = false;
let rollObjectEnd = -1;
for (let i = rollObjectStart; i < html.length; i += 1) {
  const ch = html[i];
  if (rollQuote) {
    if (rollEscape) rollEscape = false;
    else if (ch === '\\') rollEscape = true;
    else if (ch === rollQuote) rollQuote = null;
    continue;
  }
  if (ch === "'" || ch === '"' || ch === '`') { rollQuote = ch; continue; }
  if (ch === '{') rollDepth += 1;
  else if (ch === '}') {
    rollDepth -= 1;
    if (rollDepth === 0) { rollObjectEnd = i + 1; break; }
  }
}
assert.ok(rollObjectEnd > rollObjectStart, 'Roll breakdown object must parse');
const rollBreakdowns = new Function('return (' +
  html.slice(rollObjectStart, rollObjectEnd) + ');')();
let rollBreakdownCount = 0;
for (const [agentId, entry] of Object.entries(rollBreakdowns)) {
  rollBreakdownCount += 1;
  const counts = [...entry.text.matchAll(/(\\d+)(?=(?:大攻|小攻|大防|小防|大生|小生|暴率|暴傷|暴擊率|暴擊傷害|精通|掌控|穿透值|穿透率|生命|防禦|衝擊力|回能))/g)]
    .map(match => Number(match[1]));
  assert.ok(counts.length > 0, agentId + ' must expose numeric roll breakdown');
  assert.equal(counts.reduce((sum, value) => sum + value, 0), entry.total,
    agentId + ' displayed roll counts must equal its declared total');
  assert.ok(Number.isInteger(entry.total) && entry.total >= 0 && entry.total <= 54,
    agentId + ' roll total must be within the 54-roll cap');
}
assert.equal(rollBreakdownCount, 62, 'Roll breakdown inventory count changed');
const rollArithmeticCases = rollBreakdownCount;

const sectionCases = [
  ['valid minimal desktop payload', validators.isValidDesktopPayload({ box: {} }), true],
  ['valid full desktop payload', validators.isValidDesktopPayload({ version: 'v70', box: {}, notes: {}, portraits: {}, prefs: {}, lang: 'zh-TW' }), true],
  ['unsupported desktop payload version', validators.isValidDesktopPayload({ version: 'v71', box: {} }), false],
  ['valid per-variant W0 save', validators.isValidDesktopPayload({ box: {}, prefs: { w0ByVariant: { 'miyabi::m0': { tier: 'custom', custom: { deltas: { ap: 45 } } } } } }), true],
  ['invalid per-variant W0 save', validators.isValidDesktopPayload({ box: {}, prefs: { w0ByVariant: { 'unknown::m0': { tier: 'custom' } } } }), false],
  ['unknown desktop root field', validators.isValidDesktopPayload({ box: {}, future: true }), false],
  ['invalid desktop notes section', validators.isValidDesktopPayload({ box: {}, notes: [] }), false],
  ['invalid desktop prefs section', validators.isValidDesktopPayload({ box: {}, prefs: { uiFontScale: NaN } }), false],
  ['valid Box', validators.isValidBoxData({ miyabi: { owned: true, pct: 75, m: 2, w: 1 } }), true],
  ['empty Box', validators.isValidBoxData({}), true],
  ['unknown Box agent', validators.isValidBoxData({ future_agent: { owned: true } }), false],
  ['NaN Box percentage', validators.isValidBoxData({ miyabi: { pct: NaN } }), false],
  ['Box percentage over cap', validators.isValidBoxData({ miyabi: { pct: 106 } }), false],
  ['fractional Box mindscape', validators.isValidBoxData({ miyabi: { m: 2.5 } }), false],
  ['Box refinement over cap', validators.isValidBoxData({ miyabi: { w: 6 } }), false],
  ['unknown Box record field', validators.isValidBoxData({ miyabi: { owned: true, future: 1 } }), false],
  ['valid notes', validators.isValidNotesData({ miyabi: 'test note' }), true],
  ['unknown notes agent', validators.isValidNotesData({ future_agent: 'note' }), false],
  ['oversized note', validators.isValidNotesData({ miyabi: 'x'.repeat(501) }), false],
  ['valid portrait', validators.isValidPortraitsData({ miyabi: 'data:image/png;base64,abc' }), true],
  ['invalid portrait data', validators.isValidPortraitsData({ miyabi: 'file:///portrait.png' }), false],
  ['unknown portrait agent', validators.isValidPortraitsData({ future_agent: 'data:image/png;base64,abc' }), false],
  ['valid prefs', validators.isValidPrefsData({ agent: 'miyabi', variantIdx: 0, raterM: 0, raterW: 1, raterStage: 'extreme', view: 'rater' }), true],
  ['unknown prefs field', validators.isValidPrefsData({ agent: 'miyabi', unknown: true }), false],
  ['nonfinite prefs', validators.isValidPrefsData({ uiFontScale: NaN }), false],
  ['orphan variant index', validators.isValidPrefsData({ variantIdx: 1 }), false],
];
for (const [name, actual, expected] of sectionCases) {
  assert.equal(actual, expected, name);
}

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

for (const saveFunction of ['savePrefs', 'saveStorage', 'savePortraits', 'saveNotes']) {
  const start = html.indexOf('function ' + saveFunction + '(');
  const end = html.indexOf('\n    }', start);
  assert.ok(start >= 0 && end > start &&
    html.slice(start, end).includes('storageBlockedWarned = false;'),
  saveFunction + ' must reset the browser storage warning after a successful write');
}
const storageWarningRecoveryCases = 4;

const prefsWrites = [...html.matchAll(/localStorage\.setItem\(PREFS_KEY/g)];
assert.equal(prefsWrites.length, 2, 'Expected only savePrefs and native-hydrate prefs writes');
for (const match of prefsWrites) {
  const prefix = html.slice(Math.max(0, match.index - 260), match.index);
  assert.ok(prefix.includes('prefsStorageReadBlocked'),
    'Every direct prefs write must be protected by the corruption guard');
}

for (const token of [
  'isValidBoxData',
  'isValidDesktopPayload',
  'notesStorageReadBlocked',
  'portraitsStorageReadBlocked',
  'prefsStorageReadBlocked',
  'if (boxStorageReadBlocked || notesStorageReadBlocked || portraitsStorageReadBlocked || prefsStorageReadBlocked)',
  'Invalid player save section:',
  'Linked JSON contains an invalid ',
  'Native save root or player-data schema is invalid.',
  '目前數值高於此配置的參考上限；已保留原值，不會自動降低。',
  'canPreserveSameAgentVariantValues',
  'applyPrefsSnapshot(parsed.prefs)',
  'w0ByVariant: typeof state !== \'undefined\' ? state.raterW0ByVariant : {}',
  'activateW0Variant(key, variantIdx)',
  '進戰暴率正好 100%，已滿百暴。',
  'window.__ZZZ54_FLUSH_SAVES = flushPendingSaves',
  'await desktopDiskSaveChain',
  'await linkedFileSaveChain',
  "window.addEventListener('pagehide'",
]) {
  assert.ok(html.includes(token), 'Missing save protection invariant: ' + token);
}

console.log('PASS: ' + scripts.length + ' inline scripts parse; ' +
  cases.length + ' team-slot fixtures pass; ' + compatibleVariantCases +
  ' C1 variant pairs pass; same-variant keep callsites=' + preservedSameVariantCalls + '.');
