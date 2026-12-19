from __future__ import annotations

import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_module(name: str, relative_path: str):
    path = ROOT / relative_path
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PREFLIGHT = load_module(
    "v71_preflight_under_test",
    "desktop/build/python/ZZZ54Score_v71_Preflight.py",
)
VERIFIER = load_module(
    "v71_artifact_verifier_under_test",
    "desktop/build/python/ZZZ54Score_v71_Artifact_Verifier.py",
)


class WindowsGitBlobNormalizationTests(unittest.TestCase):
    def setUp(self):
        self.repository_bytes = b"<!doctype html>\n<title>v71</title>\n"
        self.windows_checkout_bytes = self.repository_bytes.replace(b"\n", b"\r\n")

    def test_preflight_git_blob_sha_matches_lf_and_crlf(self):
        self.assertEqual(
            PREFLIGHT.git_blob_sha(self.repository_bytes),
            PREFLIGHT.git_blob_sha(self.windows_checkout_bytes),
        )

    def test_artifact_verifier_git_blob_sha_matches_lf_and_crlf(self):
        self.assertEqual(
            VERIFIER.git_blob_sha(self.repository_bytes),
            VERIFIER.git_blob_sha(self.windows_checkout_bytes),
        )

    def test_preflight_keeps_raw_sha256_while_validating_git_blob(self):
        expected_blob = PREFLIGHT.git_blob_sha(self.repository_bytes)
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            source = repo_root / PREFLIGHT.CANONICAL_RELATIVE
            source.parent.mkdir(parents=True)
            source.write_bytes(self.windows_checkout_bytes)

            result = PREFLIGHT.check_source(repo_root, None, expected_blob)

        self.assertEqual(result["git_blob_sha"], expected_blob)
        self.assertEqual(
            result["sha256"],
            hashlib.sha256(self.windows_checkout_bytes).hexdigest(),
        )
        self.assertNotEqual(
            hashlib.sha256(self.repository_bytes).hexdigest(),
            result["sha256"],
            "Raw-byte SHA-256 must remain sensitive to line-ending differences.",
        )


if __name__ == "__main__":
    unittest.main()
