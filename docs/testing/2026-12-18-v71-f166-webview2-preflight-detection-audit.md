# F-166｜WebView2 Runtime preflight false-negative

- Date: 2026-12-18 (Asia/Taipei)
- Severity: CI/build-preflight blocker; false-negative environment detection
- Candidate: PR #8 v71 source branch
- Related CI run: #85 / `50115789733`

## Observed evidence

In workflow run `50115789733`:
- The workflow step "Ensure WebView2 Evergreen Runtime is available on CI runner" completed successfully on CPython 3.14 and 3.15.3 runners.
- The subsequent Preflight step failed on both versions.
- Both uploaded Preflight JSON reports set `environment.webview2_runtime.ok=false`, `status=not-found`, and `matches=[]`.
- All Python package pins and import probes passed; `pip check` also passed.

The workflow installer checks the known EdgeUpdate Runtime client GUID `{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}` and its non-zero `pv` value. The existing Preflight probe instead enumerates EdgeUpdate client keys and requires the optional `name` value to contain "webview2". This detection-path mismatch is consistent with the false-negative result; the CI artifacts do not expose the raw registry values, so the exact missing registry value is not independently observed.

## Candidate remediation

Draft PR #14:
https://github.com/SRVSZiwei/zzz-54score-aitoai/pull/14

Branch: `work/f166-webview2-probe-2026-12-18`
Commit: `77720a870359380136c0c20b60942dad7de3779b`

Changed only `desktop/build/python/ZZZ54Score_v71_Preflight.py`:
- First check the known Runtime GUID directly in HKLM, HKLM WOW6432Node, and HKCU, accepting a non-empty/non-zero `pv` version.
- Preserve the previous display-name enumeration as a fallback for other client GUIDs.
- No Builder, BAT, EXE, product HTML, scoring formula, player data, main, v70 FIX8, or Google Sites changes.

## PR #14 CI result

Workflow run `50116108085` (run #87) completed:
- CPython 3.14 Preflight: PASS.
- CPython 3.15.3 Preflight: PASS.
- Both JSON reports show WebView2 Runtime `status=found`, version `158.0.4370.61`, detection `known-guid`, and `ready_for_windows_build=true`.
- Artifacts:
  - 3.14: `17143858921`, SHA-256 digest `45a9c4e324de66358443e1182f241f0a91592c3ebfa36e1adb9681c4507ce2f4`.
  - 3.15.3: `17144592410`, SHA-256 digest `dea70736069287b56712f7ae5ebff7366947d6de52bde702b9c9aa4096ce25cb`.

The same run's dependency-lock jobs failed because that run was created before PR #14 was retargeted onto the PR #13 branch containing the pip-tools 7.7.0 change. PR #14 now targets `work/f115-piptools-compat-2026-12-18`; a combined rerun is still required before the whole workflow can be called green.

The Preflight success only means the candidate source and environment checks passed. It does not build or certify an EXE.

## Acceptance criteria

1. CPython 3.14 Preflight passes and reports WebView2 Runtime `status=found`.
2. CPython 3.15.3 Preflight passes and reports WebView2 Runtime `status=found`.
3. Both reports retain source Blob SHA `a0749c9caadf4e1acdcff00ea109d5c0ca36933e` and all pinned package/import checks.
4. Verify no EXE build is implied by Preflight success.

## Scope

This is a static/CI tooling defect, not a player-facing scoring formula defect. PR #14 remains Draft/Open and must not be merged until its matrix is green and both JSON reports are inspected.


## Combined CI confirmation

After retargeting PR #14 onto the PR #13 branch (which contains the pip-tools 7.7.0 fix), combined workflow run `50116357652` (run #89) completed **overall success** across all four jobs:
- CPython 3.14 Preflight: PASS; WebView2 158.0.4370.61 found; `ready_for_windows_build=true`.
- CPython 3.15.3 Preflight: PASS; WebView2 158.0.4370.61 found; `ready_for_windows_build=true`.
- CPython 3.14 hashed dependency lock: PASS.
- CPython 3.15.3 hashed dependency lock: PASS.

Both Preflight reports confirm canonical HTML Blob SHA `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`. The generated lock artifacts contain 137 SHA-256 hashes each. This validates the candidate CI preflight/lock path only; no EXE was built.
