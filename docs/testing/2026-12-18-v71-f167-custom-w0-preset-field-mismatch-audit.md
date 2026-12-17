# F-167｜W0 custom preset can be selected when its stat is absent from the character panel

- Date: 2026-12-18 (Asia/Taipei)
- Scope: v71 candidate custom W-Engine preset UI / effective-variant mapping
- Candidate HTML Blob SHA: `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- Classification: UI preset applicability / silent no-op; not yet a scoring-formula error

## Reproducible case

Character: 葉瞬光 (`shunguang`), role `強攻`.

Its only base variant `m0` exposes these fields:
- `atk`
- `cr`
- `cd`
- `pen`

It has no `er` field.

The custom preset registry contains:
```js
'drill_rig': {
  role: '強攻',
  label: '[強攻] 可歪 A：旋鑽機-赤軸 (+50% 回能)',
  deltas: { er: 0.60 }
}
```

The custom preset menu filters its "matching specialty" group only by role:
```js
const matchPresets = allPresets.filter(([pk, pv]) => pk === '' || pv.role === a.role);
```
Therefore `drill_rig` is offered to Shunguang as a matching-specialty preset even though the character panel has no ER field.

Selecting the preset stores `deltas: { er: 0.60 }` and calls `selectAgent`. The custom panel itself creates inputs only from `baseFields`, so no ER input appears.

The effective-variant code then maps changes only over `baseV.fields`:
- `newFields = baseV.fields.map(... totalCh[f.key] ...)`
- `ratioMap` is built only from those same base fields.
- The score wrapper only rescales values by keys present in the current `vals` object.

Since Shunguang has no `er` field, the `er: 0.60` delta is silently ignored. Selecting the preset leaves the effective target fields and score unchanged while the UI marks the preset active.

## Reproduction steps

1. Select 葉瞬光 (`shunguang`).
2. Set W-Engine investment to W0.
3. Open the custom alternative W-Engine panel.
4. Select `旋鑽機-赤軸` (`drill_rig`) from the matching `強攻` specialty list.
5. Observe that the panel has no ER field, while the preset is selected as active.
6. Compare effective target fields and score before/after: no value changes because the only preset delta key (`er`) is absent from the variant.

## Impact

This is a misleading configuration affordance and silent no-op. It can make a player believe a W0 alternative weapon has been modeled when its only stat delta is not represented by the selected character's scoring fields. It does not establish that Shunguang's base scoring formula is wrong.

The role-only filtering pattern may affect other custom presets and characters with heterogeneous field sets; a full role-by-agent compatibility matrix remains to be generated.

## Recommended remediation direction

- Filter preset options against the selected variant's available field keys, not role alone.
- Do not mark an incompatible preset active after switching characters.
- If a preset is intentionally retained for its non-panel weapon effect, display an explicit "not modeled in this character score" notice rather than silently applying a no-op.
- Add automated tests for role match plus field-key compatibility, including Shunguang + `drill_rig`.

## Acceptance criteria

1. Shunguang's custom menu does not offer `drill_rig` as an applicable preset, or clearly labels it as not modeled and does not imply a score adjustment.
2. A preset with all delta keys present continues to recalculate its target fields and score.
3. Switching characters cannot leave an incompatible preset silently marked active.
4. Add role × preset × field-key compatibility coverage for all supported agents.

## Status / safety

- Static source audit only; no browser interaction test or game verification.
- No product HTML changes made.
- No formula or weapon data changed.
- main unchanged; v70 FIX8 untouched.
- Google Sites unchanged and unpublished.

## Related follow-up

The role-wide compatibility expansion is documented separately in F-168: `docs/testing/2026-12-18-v71-f168-custom-w0-preset-compatibility-matrix.md`.
