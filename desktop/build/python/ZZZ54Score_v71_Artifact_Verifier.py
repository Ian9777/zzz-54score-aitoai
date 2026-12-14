#!/usr/bin/env python3
"""Verify that a packaged v71 desktop artifact contains the exact canonical HTML."""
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

def main() -> int:
    parser = argparse.ArgumentParser(description="Verify v71 HTML/EXE artifact identity")
    parser.add_argument("--source", required=True, help="Canonical HTML used for this build")
    parser.add_argument("--bundle", required=True, help="Packaged app directory containing app/ZZZ54Score_v70_Source.html")
    parser.add_argument("--manifest", required=True, help="Build manifest JSON")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    bundled = (Path(args.bundle).resolve() / "app" / CANONICAL.name)
    manifest_path = Path(args.manifest).resolve()
    if not source.is_file() or not bundled.is_file() or not manifest_path.is_file():
        raise SystemExit("FAIL: source, bundled HTML, or manifest is missing")

    source_raw = source.read_bytes()
    bundle_raw = bundled.read_bytes()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_git = git_blob_sha(source_raw)
    source_sha = hashlib.sha256(source_raw).hexdigest()
    bundle_git = git_blob_sha(bundle_raw)
    bundle_sha = hashlib.sha256(bundle_raw).hexdigest()

    expected = manifest.get("source", {})
    checks = {
        "product_version": manifest.get("product_version") == "v71",
        "manifest_git_blob_matches_source": expected.get("git_blob_sha") == source_git,
        "manifest_sha256_matches_source": expected.get("sha256") == source_sha,
        "bundled_git_blob_matches_source": bundle_git == source_git,
        "bundled_sha256_matches_source": bundle_sha == source_sha,
    }
    result = {
        "schema_version": 1,
        "product_version": "v71",
        "checks": checks,
        "source": {"path": str(source), "git_blob_sha": source_git, "sha256": source_sha},
        "bundled_html": {"path": str(bundled), "git_blob_sha": bundle_git, "sha256": bundle_sha},
        "aligned": all(checks.values()),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["aligned"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
