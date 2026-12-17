# F-168｜Custom W-Engine preset compatibility matrix has role-only filtering and silently ignored deltas

- Date: 2026-12-18 (Asia/Taipei)
- Scope: v71 candidate custom W-Engine preset registry, role filtering, field inputs, effective-variant mapping
- Candidate HTML Blob SHA: `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- Related: F-167 (Shunguang + Drill Rig example)
- Classification: UI preset applicability / silent no-op; not yet a scoring-formula error

## Root cause

The custom preset selector divides entries into:
```js
const matchPresets = allPresets.filter(([pk, pv]) => pk === '' || pv.role === a.role);
const otherPresets = allPresets.filter(([pk, pv]) => pk !== '' && pv.role !== a.role);
```
The "matching specialty" group checks only the agent role, not whether every key in `pv.deltas` exists in the selected variant's `fields`.

The panel creates numeric inputs only for the selected variant's field keys. `getEffectiveVariant` likewise maps changes over `baseV.fields` and builds its ratio map from those keys. A delta key absent from the selected variant is silently ignored, while the preset can still be selected and shown as active.

The other-specialty group is explicitly described as base/main stats only, so cross-role selection is an intentional separate category. This report focuses on presets presented as matching-specialty options whose delta keys are not represented by a same-role character.

## Static compatibility matrix

The following results were derived from the actual v71 candidate source, including the generated field schemas in `makeAttackAgent`, `makeAnomalyAgent`, `makeSupportDefenseAgent`, and `makeRuptureAgent`, plus each configured agent's fields.

| Role / preset | Delta keys | Agents with missing key(s) | Count |
|---|---|---|---:|
| 強攻 / `drill_rig` | `er` | 艾蓮、朱鳶、貓又、「11號」、淺羽悠真、伊芙琳、零號·安比、雨果、「席德」、佩洛伊斯、希格莉德、賽維里安 | 12 / 14 |
| 擊破 / `hellfire`, `restrained` | `imp` | 琉音、南宮羽、諾姆、洛克茜 | 4 / 11 |
| 擊破 / `steam` | `er` | 萊卡恩、青衣、萊特、「扳機」、橘福福、南宮羽、波可娜 | 7 / 11 |
| 支援 / `cradle`, `slice` | `pen_p` | 耀嘉音、浮波柚葉、盧西婭、千夏、妮可、露西、蒼角 | 7 / 8 |
| 防護 / `transmorpher` | `hp` | 凱撒 | 1 / 3 |
| 防護 / `peacekeeper`, `spring_embrace` | `atk` | 照、知更鳥 | 2 / 3 |
| 防護 / `tremor_trigram` | `er` | 凱撒 | 1 / 3 |
| 防護 / `reel_projector` | `imp` | 照、知更鳥 | 2 / 3 |

The matrix contains 49 incompatible agent × preset combinations across the listed same-role groups (counting each preset separately where two presets share the same missing field). These are configuration/UI mismatches, not 49 distinct scoring-formula defects.

The role populations in this source snapshot are: 強攻 14, 擊破 11, 支援 8, 防護 3. The following same-role preset families were also checked and their declared delta keys are represented by the corresponding role's field schemas in this candidate source:
- 異常: `atk`, `ap`, `pen`
- 命破: `hp`, `atk`
- 鋒御: `def`, `cr`

This is a static key-compatibility check. It does not validate the correctness of the underlying weapon stat values, game effects, or delta magnitudes.
## Reproduction examples

1. Select 葉瞬光 (`shunguang`), set W0, choose custom, then select `drill_rig`. The selector shows a matching-specialty A-rank alternative with +50% ER, but Shunguang has no `er` field. This is the original F-167 reproduction.
2. Select 南宮羽 (`nangongyu`), set W0, choose custom, then select `steam`. The matching-specialty Breaker preset has `er: 0.60`, but Nangongyu's fields are `am/ap/atk/pen`; no ER input or score target changes.
3. Select 耀嘉音 (`astra`), set W0, choose custom, then select `cradle`. The matching-specialty Support preset has `pen_p: 0`, but Astra's fields are `atk/er/cr/cd`; the preset's PEN Ratio delta is silently ignored.
4. Select 照 (`zhao`), set W0, choose custom, then select `reel_projector`. The matching-specialty Defense preset has `imp: -4`, but Zhao's fields are `hp/er/cr/cd`; the delta is silently ignored.

## Additional behavior observed

The preset change handler copies the preset's complete `deltas` object into `state.raterW0Custom` and calls `selectAgent`. The custom selection is not validated against the selected variant's field keys before being marked active. The current selector's role-only grouping therefore allows the above same-role no-op cases.

## Recommended remediation

1. Build a compatibility predicate from the selected variant's actual field keys:
   `Object.keys(pv.deltas).every(key => fieldKeySet.has(key))`.
2. For same-role presets with missing keys, do not label them as matching/applicable. Either hide them from the applicable group or show an explicit "not modeled for this agent" state and disable selection.
3. On character or Mindscape variant change, revalidate the selected preset. Clear an incompatible preset or retain it only with a visible warning; never silently show it as active.
4. Keep cross-role choices separate and explicitly describe which supported base/main-stat deltas are actually applied.
5. Add automated matrix tests for all agents × all presets, asserting that every active preset delta key is supported by the selected variant's fields.
6. Add regression tests for the four reproduction cases above and for valid cases such as Shunguang + an `atk`-only alternative.

## Acceptance criteria

- No same-role preset can be selected as applicable when any non-zero delta key is absent from the current variant.
- Zero-valued delta keys are also surfaced for review when the preset label claims a stat effect; they must not silently imply a modeled effect.
- Character/Mindscape switching cannot leave an incompatible preset marked active.
- The full compatibility matrix is generated from the actual runtime `AGENTS` registry, not a manually maintained duplicate list.
- Valid presets still recalculate their target values and score.

## Status / safety

- Static source audit only; no browser interaction test or game verification.
- No product HTML, scoring formula, Builder, BAT, EXE, or player data changed.
- main unchanged; v70 FIX8 untouched.
- Google Sites unchanged and unpublished.
- This report is an audit finding and proposed acceptance contract, not a code fix.


## Follow-up findings

- [F-169｜W0 custom preset zero-delta entries require per-agent signature baselines](2026-12-18-v71-f169-custom-w0-zero-delta-baseline-audit.md): seven of 43 presets contain a zero delta for a labelled non-zero weapon main stat; each requires per-agent signature-baseline verification.
- [F-170｜Anomaly W0 Compiler preset maps PEN Ratio to flat PEN](2026-12-18-v71-f170-compiler-pen-ratio-key-mismatch.md): confirmed semantic mismatch, `+24% PEN Ratio` label stored as `pen: 120` (flat PEN), not `pen_p`.
