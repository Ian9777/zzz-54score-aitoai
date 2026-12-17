# F-170｜Anomaly W0 Compiler preset maps PEN Ratio to flat PEN

- Date: 2026-12-18 (Asia/Taipei)
- Scope: v71 Candidate `W0_CUSTOM_PRESETS.compiler`, anomaly-agent fields and score functions
- Candidate HTML Blob SHA: `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- Related: F-102 PEN / PEN Ratio semantic distinction; F-168 preset compatibility; F-169 zero-delta baseline audit
- Status: Confirmed static field-semantic mismatch; product fix pending.

## Finding

The custom W0 preset for the S-rank W-Engine `compiler` is declared as:

```js
'compiler': {
  role: '異常',
  label: '[異常] 常駐 S：嵌合編譯器 (+24% 穿透率)',
  deltas: { pen: 120 }
}
```

The label describes **+24% PEN Ratio**, but the stored delta uses `pen: 120`.

The Candidate source distinguishes these fields:
- `pen`: flat PEN / 穿透值. Anomaly-agent fields label it as `穿透值`, and their score functions subtract it from the enemy DEF term (e.g. `953 - s.pen`).
- `pen_p`: PEN Ratio / 穿透率. The source's field explanation explicitly maps this key to PEN Ratio and percentage values.

Therefore `pen: 120` is not a representation of +24% PEN Ratio. It injects 120 flat PEN into any active anomaly variant that exposes the `pen` field. If the active variant has no matching `pen` field, the delta is silently ignored (the behavior already documented in F-168).

## Impact

- The preset can materially inflate the flat-PEN input in anomaly score calculations instead of adjusting PEN Ratio.
- This is a unit/semantic mismatch, not merely an uncertain signature-relative baseline.
- The precise score impact varies by anomaly agent and their `pen` field / score function.
- A safe correction cannot be made by mechanically changing the key to `pen_p`: the active anomaly variants may not expose that field, and the game-data conversion / baseline must first be established.
- The preset is a shared specialty preset. The +24% main stat must also be compared against each selected agent's own 0+1 signature baseline (see F-169).

## Evidence

1. `W0_CUSTOM_PRESETS` near byte offset 351,730 contains the label and `pen: 120`.
2. `makeAnomalyAgent` near byte offset 121,744 declares `pen` as `穿透值`.
3. Anomaly score functions use `s.pen` as flat penetration in the DEF multiplier.
4. The source's stat explanation near byte offset 266,490 distinguishes `pen` as Flat PEN and `pen_p` as PEN Ratio.
5. The custom delta is passed to `getEffectiveVariant`, which applies it by exact field key and does not perform a unit conversion.

## Required follow-up

1. Trace the weapon's +24% PEN Ratio source and its exact out-of-combat display semantics.
2. Establish how (or whether) each affected agent's score model consumes PEN Ratio; do not convert 24% to a flat PEN number without a documented game formula and enemy-level assumption.
3. Rebuild the compiler preset per agent relative to that agent's 0+1 signature, or disable it until the comparison is verified.
4. Add a static test that checks each preset's delta key against the stat semantic declared by its label (flat PEN vs PEN Ratio, percentage vs points, and so on).
5. Add a runtime/UI guard so an incompatible or semantically unsupported preset cannot appear as successfully active.

## Scope and verification

- Candidate source refetched from `work/2026-12-14-v71-rebuild-v70.15-reference`.
- Candidate Blob SHA: `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`.
- Static code inspection only; no product HTML modified.
- No v70 FIX8 changes, no Google Sites changes or publication, no player data accessed.
- No browser interaction or in-game validation performed.
