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
EXPECTED_GIT_BLOB_SHA = "ff0cdb2d67acef67ee91f77402f3af4684dd2172"
EXPECTED_PYTHON = (3, 14, 11)
PINNED_PACKAGES = {
    "pywebview": "6.2.1",
    "pythonnet": "3.2.1",
    "pyinstaller": "6.22.3",
}


def git_blob_sha(raw: bytes) -> str:
    header = f"blob {len(raw)}\0".encode("ascii")
    return hashlib.sha1(header + raw).hexdigest()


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
    target = (repo_root / html_arg).resolve() if html_arg else (repo_root / CANONICAL_RELATIVE).resolve()
    try:
        target.relative_to(repo_root.resolve())
    except ValueError:
        raise ValueError("HTML source must remain inside the repository root")
    if target.is_symlink() or not target.is_file():
        raise FileNotFoundError(f"HTML source is missing or is a symlink: {target}")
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
        "ok": sys.version_info[:3] == EXPECTED_PYTHON,
        "actual": platform.python_version(),
        "expected": ".".join(map(str, EXPECTED_PYTHON)),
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


def all_checks_pass(checks: dict) -> bool:
    if not all(checks[key]["ok"] for key in ("windows", "cpython", "python_version", "python_64bit", "pip_check")):
        return False
    return all(item["ok"] for item in checks["packages"].values())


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
    parser = argparse.ArgumentParser(description="ZZZ 54 Score v71 non-destructive Windows build preflight")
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
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "repository_root": str(repo_root),
        "builder_file_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "expected_python": ".".join(map(str, EXPECTED_PYTHON)),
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
