# F-115｜Windows dependency-lock CI retest and candidate remediation

- Date: 2026-12-18 (Asia/Taipei)
- Scope: CI workflow / dependency-lock generator only
- Candidate source: PR #8 head `43a19eddda002c9af56676b39a98e3bacd2437ad`
- Candidate HTML Blob SHA: `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`

## Reproduced CI failure

GitHub Actions run `49623279532` (workflow: v71 Windows EXE toolchain compatibility preflight) completed with failure.

Both dependency-lock jobs failed at the same step:
- CPython 3.14.10 x64, job `152824107564`
- CPython 3.15.3 x64, job `152824108368`

The workflow installed `pip-tools==7.5.2` after upgrading pip to 26.3.1. Both failed while importing `piptools.scripts.sync`:

```
ImportError: cannot import name 'stdlib_pkgs' from 'pip._internal.utils.compat'
```

The independent Windows preflight jobs for CPython 3.14 and 3.15.3 passed, as did the synthetic artifact-verifier tests. Those passes do not validate dependency-lock generation or EXE compilation.

## Candidate remediation opened

A separate branch was created from PR #8 head:
- Branch: `work/f115-piptools-compat-2026-12-18`
- Commit: `c7288d0864cb066755f67c530ad6d555dfe0aca9`
- Changed file: `.github/workflows/v71-windows-exe-preflight.yml`
- Change: pin lock generator from `pip-tools==7.5.2` to `pip-tools==7.7.0`, with a compatibility comment.
- Draft PR #13: https://github.com/SRVSZiwei/zzz-54score-aitoai/pull/13
- PR #13 targets the v71 candidate branch, not main.

Upstream pip-tools 7.7.0 changelog states Python 3.15 support and that its CI tests against pip 26.3:
https://pip-tools.pypa.io/en/stable/changelog/

## PR #13 CI result

Workflow run `50115789733` (run #85) completed with mixed results:
- CPython 3.14 dependency-lock job: PASS; generated lock passed `pip install --dry-run --require-hashes`.
- CPython 3.15.3 dependency-lock job: PASS; generated lock passed `pip install --dry-run --require-hashes`.
- Both lock artifacts were uploaded:
  - 3.14 artifact `17145465500`, SHA-256 digest `73e24cc9a386f0350c1445a1586165b595b5a54ba29b7611f574b51261c9b424`.
  - 3.15.3 artifact `17145621432`, SHA-256 digest `2626b907709cdad60a31360f67375fa78a79cbfb7881cc310d3e844a348d32c4`.
- Both lock files contain 137 SHA-256 package hashes and retain direct pins pywebview 6.2.1, pythonnet 3.2.1, and PyInstaller 6.22.3.
- The separate Preflight jobs failed on both versions because `webview2_runtime.status=not-found`, even though the workflow's WebView2 installer/registry step passed. This is recorded as a separate false-negative detection issue and is being handled in draft PR #14.

Therefore the F-115 pip-tools incompatibility is **remediated in the candidate CI lock-generation path**, but the overall workflow is not green yet and EXE build/GUI acceptance remains outstanding.

## Scope and safety

- No product HTML, scoring formula, Builder, BAT, EXE, player data, or Google Sites changes.
- main unchanged.
- v70 FIX8 untouched.
- PR #13 remains Draft/Open; do not merge until both dependency-lock jobs complete successfully and generated locks pass pip hash enforcement.
- No Windows desktop GUI, actual EXE build, or player save/reopen verification was performed.

## Acceptance criteria

1. CPython 3.14.x x64 dependency-lock job passes.
2. CPython 3.15.3 x64 dependency-lock job passes.
3. Each generated lock validates with `pip install --dry-run --require-hashes`.
4. Generated artifacts are retained and their package versions / hashes are inspected.
5. Only then mark F-115's pip-tools CI blocker as remediated. EXE build and Windows GUI remain separate acceptance items.


## Combined PR #14 CI confirmation

After PR #14 was retargeted onto the PR #13 branch (so both candidate changes were present), workflow run `50116357652` (run #89) completed with **overall success**:
- CPython 3.14 Preflight: PASS.
- CPython 3.15.3 Preflight: PASS.
- CPython 3.14 dependency-lock generation and `--require-hashes` validation: PASS.
- CPython 3.15.3 dependency-lock generation and `--require-hashes` validation: PASS.

The combined run uploaded both lock artifacts and both Preflight JSON reports. Both lock files contain 137 SHA-256 hashes and preserve the pinned runtime dependencies. Both Preflight JSON reports identify WebView2 Runtime 158.0.4370.61, report `ready_for_windows_build=true`, and confirm the canonical HTML Blob SHA `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`.

Run #89 is CI preflight and hashed-lock validation only. It does not compile an EXE or validate the Windows desktop GUI, persistence, or player workflow. PR #13 and PR #14 remain Draft/Open and unmerged pending owner review.
