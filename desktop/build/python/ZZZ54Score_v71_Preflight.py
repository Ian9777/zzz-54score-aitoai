#!/usr/bin/env python3
"""Non-destructive Windows build preflight for the v71 canonical HTML.

Run from any directory:
  py -3.14 desktop/build/python/ZZZ54Score_v71_Preflight.py

This script DOES NOT install packages, alter PATH, build an EXE, or touch player data.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

CANONICAL_RELATIVE = Path("shared/app/ZZZ54Score_v70_Source.html")
EXPECTED_GIT_BLOB_SHA = "a0749c9caadf4e1acdcff00ea109d5c0ca36933e"
MIN_PYTHON = (3, 14)
MAX_PYTHON_INCLUSIVE = (3, 15, 3)
PINNED_PACKAGES = {
    "pywebview": "6.2.1",
    "pythonnet": "3.2.1",
    "pyinstaller": "6.22.3",
}


def git_blob_sha(raw: bytes) -> str:
    # Windows checkout may expand repository LF endings to CRLF. Git blob IDs
    # represent repository bytes, so normalize CRLF only for this identifier.
    # Keep raw-byte SHA-256 separately to enforce exact build/bundle identity.
    canonical = raw.replace(b"\r\n", b"\n")
    header = f"blob {len(canonical)}\0".encode("ascii")
    return hashlib.sha1(header + canonical).hexdigest()


def package_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not-installed"


def locate_repo_root() -> Path:
    # This file lives in <repo>/desktop/build/python/.
    candidate = Path(__file__).resolve().parents[3]
    if (candidate / CANONICAL_RELATIVE).is_file():
        return candidate
    raise FileNotFoundError(
        f"Cannot locate repository root from {Path(__file__).resolve()}; "
        f"expected {CANONICAL_RELATIVE}"
    )


def check_source(repo_root: Path, html_arg: str | None, expected_sha: str) -> dict:
    candidate = (repo_root / html_arg) if html_arg else (repo_root / CANONICAL_RELATIVE)
    if candidate.is_symlink():
        raise ValueError(f"HTML source must not be a symlink: {candidate}")
    target = candidate.resolve()
    try:
        target.relative_to(repo_root.resolve())
    except ValueError:
        raise ValueError("HTML source must remain inside the repository root")
    if not target.is_file():
        raise FileNotFoundError(f"HTML source is missing: {target}")
    raw = target.read_bytes()
    actual_blob = git_blob_sha(raw)
    if actual_blob.lower() != expected_sha.lower():
        raise ValueError(
            "Canonical HTML Git blob SHA mismatch: "
            f"expected={expected_sha} actual={actual_blob}. Stop; do not fall back to another HTML."
        )
    return {
        "path": str(target.relative_to(repo_root.resolve())).replace("\\", "/"),
        "bytes": len(raw),
        "git_blob_sha": actual_blob,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "product_version": "v71",
        "artifact_identity": f"v71:{actual_blob}:{hashlib.sha256(raw).hexdigest()}",
    }


def check_environment() -> dict:
    checks: dict[str, dict] = {}
    checks["windows"] = {"ok": os.name == "nt", "actual": os.name, "expected": "nt"}
    checks["cpython"] = {
        "ok": platform.python_implementation() == "CPython",
        "actual": platform.python_implementation(),
        "expected": "CPython",
    }
    checks["python_version"] = {
        "ok": MIN_PYTHON <= sys.version_info[:2] and sys.version_info[:3] <= MAX_PYTHON_INCLUSIVE,
        "actual": platform.python_version(),
        "expected": "CPython 3.14.x–3.15.3 (inclusive; patch-level compatibility tested)",
    }
    checks["python_64bit"] = {
        "ok": sys.maxsize > 2**32,
        "actual_bits": 64 if sys.maxsize > 2**32 else 32,
        "expected_bits": 64,
    }
    checks["packages"] = {}
    for name, expected in PINNED_PACKAGES.items():
        actual = package_version(name)
        checks["packages"][name] = {
            "ok": actual == expected,
            "actual": actual,
            "expected": expected,
        }
    checks["imports"] = import_probes()
    checks["webview2_runtime"] = webview2_runtime_probe()
    try:
        pip = subprocess.run(
            [sys.executable, "-m", "pip", "check"],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        checks["pip_check"] = {
            "ok": pip.returncode == 0,
            "returncode": pip.returncode,
            "stdout": pip.stdout.strip(),
            "stderr": pip.stderr.strip(),
        }
    except Exception as exc:
        checks["pip_check"] = {"ok": False, "error": repr(exc)}
    return checks



def import_probes() -> dict:
    results = {}
    for name, module in (
        ("pywebview", "webview"),
        ("pythonnet", "clr"),
        ("pyinstaller", "PyInstaller"),
    ):
        try:
            imported = __import__(module)
            results[name] = {"ok": True, "module": module,
                             "version": getattr(imported, "__version__", None)}
        except Exception as exc:
            results[name] = {"ok": False, "module": module, "error": repr(exc)}
    return results


def webview2_runtime_probe() -> dict:
    if os.name != "nt":
        return {"ok": False, "status": "not-windows"}
    try:
        import winreg
    except Exception as exc:
        return {"ok": False, "status": "registry-unavailable", "error": repr(exc)}

    # Keep this probe aligned with the CI workflow's GUID-based Runtime verification.
    # Prefer the documented EdgeUpdate client GUID used by the CI installer.
    # Some Windows images expose the product version (pv) but omit the optional
    # display-name value; requiring "name" alone creates a false negative.
    runtime_guid = "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
    guid_roots = (
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{runtime_guid}"),
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{runtime_guid}"),
        (winreg.HKEY_CURRENT_USER, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{runtime_guid}"),
    )
    found = []
    for hive, path in guid_roots:
        try:
            with winreg.OpenKey(hive, path) as item:
                version = str(winreg.QueryValueEx(item, "pv")[0])
            if version not in ("", "0.0.0.0"):
                found.append({"name": "Microsoft Edge WebView2 Runtime", "version": version,
                              "key": runtime_guid, "detection": "known-guid"})
        except OSError:
            continue
    if found:
        return {"ok": True, "status": "found", "matches": found[:5]}

    # Fallback for installations whose EdgeUpdate client uses a different GUID.
    roots = (
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\EdgeUpdate\Clients"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\EdgeUpdate\Clients"),
    )
    for hive, path in roots:
        try:
            with winreg.OpenKey(hive, path) as root:
                count = winreg.QueryInfoKey(root)[0]
                for index in range(count):
                    try:
                        subkey = winreg.EnumKey(root, index)
                        with winreg.OpenKey(root, subkey) as item:
                            name = winreg.QueryValueEx(item, "name")[0]
                            version = winreg.QueryValueEx(item, "pv")[0]
                        if "webview2" in str(name).lower() and str(version) not in ("", "0.0.0.0"):
                            found.append({"name": str(name), "version": str(version),
                                          "key": subkey, "detection": "display-name"})
                    except OSError:
                        continue
        except OSError:
            continue
    return {"ok": bool(found), "status": "found" if found else "not-found", "matches": found[:5]}


def all_checks_pass(checks: dict) -> bool:
    if not all(checks[key]["ok"] for key in ("windows", "cpython", "python_version", "python_64bit", "pip_check")):
        return False
    if not all(item["ok"] for item in checks["packages"].values()):
        return False
    if not all(item["ok"] for item in checks["imports"].values()):
        return False
    return bool(checks["webview2_runtime"]["ok"])


def write_report(repo_root: Path, report: dict, output_arg: str | None) -> Path:
    report_dir = repo_root / "desktop" / "build" / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    if output_arg:
        output = Path(output_arg)
        if not output.is_absolute():
            output = repo_root / output
    else:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        output = report_dir / f"v71-preflight-{stamp}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8")
    with output.open("xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="ZZZ 54 Score v71 non-destructive Windows build preflight (CPython 3.14.x–3.15.3)")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--html", default=None, help="Optional repository-relative HTML override")
    parser.add_argument("--expected-blob-sha", default=None, help="Required with --html")
    parser.add_argument("--report", default=None, help="Optional report path; existing files are never overwritten")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve() if args.repo_root else locate_repo_root()
    expected_sha = args.expected_blob_sha or EXPECTED_GIT_BLOB_SHA
    if args.html and not args.expected_blob_sha:
        parser.error("--html override requires --expected-blob-sha; silent source substitution is forbidden")

    report = {
        "schema_version": 1,
        "purpose": "preflight-only; no EXE build performed",
        "artifact_alignment_policy": "EXE must embed the exact canonical HTML whose Git blob SHA and SHA-256 are recorded in source; mismatch blocks packaging and delivery.",
        "product_version": "v71",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "repository_root": str(repo_root),
        "builder_file_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "supported_python_range": "CPython >=3.14,<=3.15.3 (64-bit Windows; compatibility subject to dependency checks)",
        "actual_python": platform.python_version(),
        "pinned_packages": PINNED_PACKAGES,
    }
    try:
        report["source"] = check_source(repo_root, args.html, expected_sha)
        report["source_check"] = {"ok": True, "expected_git_blob_sha": expected_sha}
    except Exception as exc:
        report["source_check"] = {"ok": False, "error": repr(exc)}
    report["environment"] = check_environment()
    report["ready_for_windows_build"] = bool(
        report["source_check"]["ok"] and all_checks_pass(report["environment"])
    )
    output = write_report(repo_root, report, args.report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Preflight report: {output}")
    print("READY" if report["ready_for_windows_build"] else "NOT READY")
    return 0 if report["ready_for_windows_build"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
