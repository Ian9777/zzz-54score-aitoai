#!/usr/bin/env python3
"""Exercise the production legacy migration function and its rollback path.

Run from repository root:
  python docs/testing/2026-12-19-v71-wp08-migration-rollback-tests.py

Uses only synthetic temporary files. It parses production Builder source with AST,
then executes the actual helper functions and copy_and_verify_legacy_save method.
No player files or Windows APIs are accessed.
"""
import ast
import copy
import datetime
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

BUILDER = Path("desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py")
NAMES = {
    "_reject_nonstandard_json_constant",
    "_strict_json_loads",
    "_is_valid_player_save_dict",
    "_normalize_path_str",
    "_atomic_write_verified_bytes",
    "_now_iso",
    "write_migration_state",
    "copy_and_verify_legacy_save",
}


def log_stage(*args, **kwargs):
    return None


def load_production_functions():
    tree = ast.parse(BUILDER.read_text(encoding="utf-8"), filename=str(BUILDER))
    nodes = [
        copy.deepcopy(node)
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in NAMES
    ]
    found = {node.name for node in nodes}
    if found != NAMES:
        raise AssertionError("Missing production migration helpers: " + repr(sorted(NAMES - found)))
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    namespace = {
        "datetime": datetime,
        "hashlib": hashlib,
        "json": json,
        "os": os,
        "tempfile": tempfile,
        "Path": Path,
        "log_stage": log_stage,
    }
    exec(compile(module, str(BUILDER), "exec"), namespace)
    return namespace


PROD = load_production_functions()


class MigrationRollbackTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.src = self.root / "legacy.json"
        self.dst = self.root / "portable.json"
        self.source_bytes = b'{"version":"v70","box":{"synthetic":{"pct":75}}}'
        self.src.write_bytes(self.source_bytes)

    def tearDown(self):
        self.temp.cleanup()

    def inject_post_replace_mismatch(self, fail_calls):
        original = PROD["_atomic_write_verified_bytes"]
        state = {"calls": 0}

        def injected(target, raw_bytes, expected_sha256):
            state["calls"] += 1
            result = original(target, raw_bytes, expected_sha256)
            if state["calls"] in set(fail_calls):
                raise IOError("injected post-replace readback mismatch")
            return result

        PROD["_atomic_write_verified_bytes"] = injected
        return original, state

    def test_existing_destination_is_restored_from_verified_backup(self):
        previous = b'{"version":"v70","box":{"keep":{"pct":88}}}'
        self.dst.write_bytes(previous)
        original, state = self.inject_post_replace_mismatch({2})
        try:
            result = PROD["copy_and_verify_legacy_save"](self.src, self.dst, overwrite=True)
        finally:
            PROD["_atomic_write_verified_bytes"] = original

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "sha256_mismatch")
        self.assertEqual(result["rollback_status"], "restored_previous_destination")
        self.assertEqual(self.dst.read_bytes(), previous)
        self.assertTrue(Path(result["backup_path"]).exists())
        self.assertEqual(hashlib.sha256(Path(result["backup_path"]).read_bytes()).hexdigest(),
                         result["backup_sha256"])
        self.assertEqual(self.src.read_bytes(), self.source_bytes)
        self.assertEqual(state["calls"], 3)

    def test_first_migration_quarantines_unverified_destination(self):
        original, state = self.inject_post_replace_mismatch({1})
        try:
            result = PROD["copy_and_verify_legacy_save"](self.src, self.dst, overwrite=False)
        finally:
            PROD["_atomic_write_verified_bytes"] = original

        self.assertFalse(result["ok"])
        self.assertEqual(result["rollback_status"], "quarantined_unverified_destination")
        self.assertFalse(self.dst.exists())
        quarantine = Path(result["quarantine_path"])
        self.assertTrue(quarantine.exists())
        self.assertEqual(quarantine.read_bytes(), self.source_bytes)
        self.assertEqual(self.src.read_bytes(), self.source_bytes)
        self.assertEqual(state["calls"], 1)

    def test_restore_failure_quarantines_active_destination_and_keeps_backup(self):
        previous = b'{"version":"v70","box":{"keep":{"pct":88}}}'
        self.dst.write_bytes(previous)
        original, state = self.inject_post_replace_mismatch({2, 3})
        try:
            result = PROD["copy_and_verify_legacy_save"](self.src, self.dst, overwrite=True)
        finally:
            PROD["_atomic_write_verified_bytes"] = original

        self.assertFalse(result["ok"])
        self.assertEqual(result["rollback_status"], "restore_failed_quarantined")
        self.assertFalse(self.dst.exists())
        self.assertTrue(Path(result["quarantine_path"]).exists())
        self.assertTrue(Path(result["backup_path"]).exists())
        self.assertEqual(Path(result["backup_path"]).read_bytes(), previous)
        self.assertEqual(self.src.read_bytes(), self.source_bytes)
        self.assertEqual(state["calls"], 3)

    def test_normal_first_migration_keeps_verified_destination(self):
        result = PROD["copy_and_verify_legacy_save"](self.src, self.dst, overwrite=False)
        self.assertTrue(result["ok"])
        self.assertEqual(self.dst.read_bytes(), self.source_bytes)
        self.assertEqual(self.src.read_bytes(), self.source_bytes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
