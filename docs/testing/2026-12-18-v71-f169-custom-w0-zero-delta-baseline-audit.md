# F-169｜W0 custom preset zero-delta entries require per-agent signature baselines

- Date: 2026-12-18 (Asia/Taipei)
- Scope: v71 Candidate `W0_CUSTOM_PRESETS`, custom W-Engine selector, `getEffectiveVariant`
- Candidate HTML Blob SHA: `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- Related: F-168 custom W0 preset compatibility matrix
- Status: Static finding; weapon-data verification and product fix are pending.

## Summary

The custom W0 panel explicitly describes its numeric inputs as out-of-combat stat deltas **relative to the active agent's 0+1 signature**. However, the preset registry contains seven entries whose only delta is zero for a weapon whose label advertises a non-zero main stat:

| Preset | Specialty | Labelled weapon stat | Stored delta |
|---|---|---:|---:|
| `tusks_of_fury` | Defense | +18% Impact | `imp: 0` |
| `dream_lit_hearth` | Support | +30% HP | `hp: 0` |
| `hellfire` | Stun | +18% Impact | `imp: 0` |
| `restrained` | Stun | +18% Impact | `imp: 0` |
| `cradle` | Support | +24% PEN Ratio | `pen_p: 0` |
| `qingyi_ding` | Rupture | +25% HP | `hp: 0` |
| `radiowave` | Rupture | +25% HP | `hp: 0` |

A zero delta can be correct when the selected weapon is exactly equivalent to that particular agent's signature for that stat. It is not automatically correct when the same preset is offered to every agent of that specialty. The registry currently stores one specialty-level preset, not an agent-specific comparison.

## Reproduction path

1. Set W investment to W0 and choose the custom W-Engine panel.
2. Select one of the presets above.
3. The UI groups presets by specialty, so the same preset can be selected on other agents of that specialty.
4. The selector stores the preset's static `deltas` object and passes it directly to `getEffectiveVariant`.
5. `getEffectiveVariant` adjusts only fields present in the active variant. It has no weapon identity / active-agent signature-baseline lookup and no validation that a zero delta represents the selected agent's actual signature-relative difference.

Relevant code locations in Candidate:
- `W0_CUSTOM_PRESETS` near byte offset 351,730.
- `getEffectiveVariant` near byte offset 254,747.
- Custom selector and apply handlers near byte offset 390,486–397,187.
- Custom panel heading states the comparison is against the 0+1 signature; other-specialty options are separately described as base/main stats only.

## Assessment

- Confirmed: seven preset records encode zero for a non-zero weapon main-stat label.
- Confirmed: those presets are shared across same-specialty agents; the registry key is weapon/preset, not agent.
- Confirmed: the scoring layer consumes the stored delta without recalculating it against the active agent's signature.
- Not yet proven: each listed zero is wrong for every other agent of the same specialty. Some could coincidentally have an equivalent signature stat.
- Therefore this is a **high-priority data-baseline validation gap**, not yet a fully verified numeric gameplay bug. A definitive fix requires a per-agent comparison table using traceable weapon base-stat data and matching refinement assumptions.

## Required follow-up

1. Build an agent × preset matrix for the seven zero-delta entries and compare the selected weapon's out-of-combat main stat against that agent's 0+1 signature.
2. Verify weapon base stats, main-stat percentages, refinement, and which effects are in-combat-only. Do not infer a net panel delta from the display label alone.
3. Where the difference varies by agent, replace the shared static delta with an agent-aware derived delta or disable the preset for agents without verified comparison data.
4. Keep other-specialty options limited to verified base/main-stat effects; do not apply signature passive effects across specialties.
5. Add automated assertions that every preset delta has a documented comparison baseline and that zero is explicit/justified rather than an accidental placeholder.

## Scope and safety

- No product HTML modified.
- No v70 FIX8 changes.
- No Google Sites changes or publication.
- No player data accessed.
- Static source inspection only; no browser interaction or in-game validation.

## Verification

- Candidate source refetched from branch `work/2026-12-14-v71-rebuild-v70.15-reference`.
- Candidate Blob SHA: `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`.
- Static extraction found 43 custom presets; 7 have a zero delta for a labelled non-zero weapon main stat.
- This is a screening result, not proof that all seven produce incorrect scores.
