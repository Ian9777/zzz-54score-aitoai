#!/usr/bin/env python3
"""Verify v71 source HTML, packaged HTML, manifest, and final EXE identity."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

CANONICAL = Path("shared/app/ZZZ54Score_v70_Source.html")


def git_blob_sha(raw: bytes) -> str:
    # Match the repository Git blob across Windows CRLF checkout conversion.
    # Exact source-to-bundle bytes remain enforced by the SHA-256 checks below.
    canonical = raw.replace(b"\r\n", b"\n")
    return hashlib.sha1(f"blob {len(canonical)}\0".encode("ascii") + canonical).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify v71 source HTML, packaged HTML, manifest, and EXE SHA-256"
    )
    parser.add_argument("--source", required=True, help="Canonical HTML used for this build")
    parser.add_argument(
        "--bundle",
        required=True,
        help="Packaged app directory containing app/ZZZ54Score_v70_Source.html",
    )
    parser.add_argument("--manifest", required=True, help="Build manifest JSON")
    parser.add_argument("--exe", required=True, help="Final EXE file produced by this build")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    bundled = Path(args.bundle).resolve() / "app" / CANONICAL.name
    manifest_path = Path(args.manifest).resolve()
    exe_path = Path(args.exe).resolve()
    required_files = {
        "source": source,
        "bundled HTML": bundled,
        "manifest": manifest_path,
        "EXE": exe_path,
    }
    missing = [f"{label}: {path}" for label, path in required_files.items() if not path.is_file()]
    if missing:
        print("FAIL: required artifact file(s) missing: " + "; ".join(missing))
        return 2

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot read build manifest: {exc}")
        return 2
    if not isinstance(manifest, dict):
        print("FAIL: build manifest root must be a JSON object")
        return 2

    source_raw = source.read_bytes()
    bundle_raw = bundled.read_bytes()
    source_git = git_blob_sha(source_raw)
    source_sha = hashlib.sha256(source_raw).hexdigest()
    bundle_git = git_blob_sha(bundle_raw)
    bundle_sha = hashlib.sha256(bundle_raw).hexdigest()
    exe_sha = sha256_file(exe_path)

    expected_source = manifest.get("source")
    expected_artifact = manifest.get("artifact")
    if not isinstance(expected_source, dict):
        expected_source = {}
    if not isinstance(expected_artifact, dict):
        expected_artifact = {}

    checks = {
        "product_version": manifest.get("product_version") == "v71",
        "manifest_git_blob_matches_source": expected_source.get("git_blob_sha") == source_git,
        "manifest_sha256_matches_source": expected_source.get("sha256") == source_sha,
        "bundled_git_blob_matches_source": bundle_git == source_git,
        "bundled_sha256_matches_source": bundle_sha == source_sha,
        "manifest_exe_sha256_matches_exe": (
            isinstance(expected_artifact.get("exe_sha256"), str)
            and len(expected_artifact["exe_sha256"]) == 64
            and expected_artifact["exe_sha256"].lower() == exe_sha
        ),
    }
    result = {
        "schema_version": 2,
        "product_version": "v71",
        "checks": checks,
        "source": {"path": str(source), "git_blob_sha": source_git, "sha256": source_sha},
        "bundled_html": {
            "path": str(bundled),
            "git_blob_sha": bundle_git,
            "sha256": bundle_sha,
        },
        "exe": {"path": str(exe_path), "sha256": exe_sha},
        "aligned": all(checks.values()),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["aligned"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
