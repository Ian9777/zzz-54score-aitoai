#!/usr/bin/env python3
"""Execute selected production Builder save methods without importing Windows UI dependencies.

Run from repository root:
  python docs/testing/2026-12-19-v71-wp15-production-save-guard-tests.py

Only synthetic temporary files are used. The production source is parsed with AST and
its actual helper / ApiController methods are executed in a minimal test harness.
"""
import ast
import copy
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path

BUILDER = Path("desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py")


def log_stage(*args, **kwargs):
    return None


def load_production_methods():
    source = BUILDER.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(BUILDER))
    wanted_helpers = {
        "_reject_nonstandard_json_constant",
        "_strict_json_loads",
        "_is_valid_player_save_dict",
    }
    helper_nodes = [
        copy.deepcopy(node)
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in wanted_helpers
    ]
    api_class = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "ApiController"
    )
    methods = [
        copy.deepcopy(node)
        for node in api_class.body
        if isinstance(node, ast.FunctionDef) and node.name in {"load_save", "write_save"}
    ]
    if {node.name for node in helper_nodes} != wanted_helpers:
        raise AssertionError("Production save helper functions not found")
    if {node.name for node in methods} != {"load_save", "write_save"}:
        raise AssertionError("Production ApiController save methods not found")
    harness = ast.ClassDef(
        name="Harness", bases=[], keywords=[],
        body=methods, decorator_list=[]
    )
    module = ast.fix_missing_locations(ast.Module(body=helper_nodes + [harness], type_ignores=[]))
    namespace = {
        "json": json, "os": os, "tempfile": tempfile,
        "Path": Path, "log_stage": log_stage,
    }
    exec(compile(module, str(BUILDER), "exec"), namespace)
    return namespace["Harness"], namespace["_strict_json_loads"]


Harness, strict_json_loads = load_production_methods()


class ProductionSaveGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.save_path = self.root / "save.json"
        self.api = Harness()
        self.api._save_path = self.save_path
        self.api._save_lock = threading.RLock()

    def tearDown(self):
        self.temp.cleanup()

    def test_strict_parser_rejects_nan_and_infinities(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(token=token):
                with self.assertRaises(ValueError):
                    strict_json_loads('{"box": {}, "value": ' + token + '}')

    def test_strict_parser_accepts_standard_json_null(self):
        self.assertIsNone(strict_json_loads('{"box": {}, "value": null}')["value"])

    def test_missing_native_save_is_distinct_from_read_error(self):
        self.assertIsNone(self.api.load_save())

    def test_existing_native_save_reads_exact_content(self):
        payload = '{"version":"v70","box":{"synthetic":{"pct":50}}}'
        self.save_path.write_text(payload, encoding="utf-8")
        self.assertEqual(self.api.load_save(), payload)

    def test_native_read_error_raises_instead_of_returning_empty_save(self):
        self.save_path.mkdir()
        with self.assertRaises(RuntimeError):
            self.api.load_save()

    def test_write_save_rejects_nonstandard_number_without_overwriting(self):
        self.save_path.write_text('{"box":{"keep":true}}', encoding="utf-8")
        self.assertFalse(self.api.write_save('{"box": {}, "value": NaN}'))
        self.assertEqual(self.save_path.read_text(encoding="utf-8"), '{"box":{"keep":true}}')

    def test_write_save_accepts_standard_full_payload(self):
        payload = '{"version":"v70","box":{},"notes":{},"prefs":{}}'
        self.assertTrue(self.api.write_save(payload))
        self.assertEqual(self.save_path.read_text(encoding="utf-8"), payload)

    def test_write_save_rejects_missing_box(self):
        self.assertFalse(self.api.write_save('{"version":"v70"}'))
        self.assertFalse(self.save_path.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
