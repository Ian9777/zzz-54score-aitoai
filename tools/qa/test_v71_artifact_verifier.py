"""Regression tests for the v71 desktop artifact identity verifier."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
VERIFIER = REPO_ROOT / "desktop" / "build" / "python" / "ZZZ54Score_v71_Artifact_Verifier.py"
HTML_NAME = "ZZZ54Score_v70_Source.html"


def git_blob_sha(raw: bytes) -> str:
    canonical = raw.replace(b"\r\n", b"\n")
    return hashlib.sha1(f"blob {len(canonical)}\0".encode("ascii") + canonical).hexdigest()


class ArtifactVerifierTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / HTML_NAME
        self.bundle = self.root / "bundle"
        self.bundled_html = self.bundle / "app" / HTML_NAME
        self.exe = self.root / "ZZZ54Score.exe"
        self.manifest = self.root / "build-manifest.json"
        self.source.parent.mkdir(parents=True, exist_ok=True)
        self.bundled_html.parent.mkdir(parents=True, exist_ok=True)
        self.source_bytes = b"<!doctype html>\n<title>v71 test fixture</title>\n"
        self.exe_bytes = b"test-only exe fixture bytes"
        self.source.write_bytes(self.source_bytes)
        self.bundled_html.write_bytes(self.source_bytes)
        self.exe.write_bytes(self.exe_bytes)
        self.write_manifest()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_manifest(self, exe_sha: str | None = None) -> None:
        self.manifest.write_text(
            json.dumps(
                {
                    "product_version": "v71",
                    "source": {
                        "git_blob_sha": git_blob_sha(self.source_bytes),
                        "sha256": hashlib.sha256(self.source_bytes).hexdigest(),
                    },
                    "artifact": {
                        "exe_sha256": (
                            hashlib.sha256(self.exe_bytes).hexdigest()
                            if exe_sha is None else exe_sha
                        )
                    },
                }
            ),
            encoding="utf-8",
        )

    def run_verifier(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(VERIFIER),
                "--source", str(self.source),
                "--bundle", str(self.bundle),
                "--manifest", str(self.manifest),
                "--exe", str(self.exe),
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_accepts_matching_source_bundle_manifest_and_exe(self) -> None:
        result = self.run_verifier()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["aligned"])
        self.assertTrue(report["checks"]["manifest_exe_sha256_matches_exe"])

    def test_rejects_exe_changed_after_manifest_was_written(self) -> None:
        self.exe.write_bytes(self.exe_bytes + b"tampered")
        result = self.run_verifier()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["checks"]["manifest_exe_sha256_matches_exe"])
        self.assertFalse(report["aligned"])

    def test_rejects_manifest_without_exe_sha256(self) -> None:
        self.write_manifest(exe_sha="")
        result = self.run_verifier()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["checks"]["manifest_exe_sha256_matches_exe"])

    def test_rejects_bundle_html_mismatch(self) -> None:
        self.bundled_html.write_bytes(self.source_bytes + b"changed")
        result = self.run_verifier()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["checks"]["bundled_sha256_matches_source"])


if __name__ == "__main__":
    unittest.main()
