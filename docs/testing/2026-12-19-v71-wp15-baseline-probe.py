#!/usr/bin/env python3
"""WP-15 synthetic baseline probe. Standard library only; never reads player files.

Run:
  python docs/testing/2026-12-19-v71-wp15-baseline-probe.py
This characterizes selected Python JSON/writer-gate semantics. It does NOT import,
invoke, or modify the production Builder and is not a product acceptance test.
"""
import json
import math
import unittest


def current_builder_gate(parsed):
    """Faithful mirror of current _is_valid_player_save_dict."""
    return isinstance(parsed, dict) and isinstance(parsed.get("box"), dict)


def parse_like_current_builder(payload):
    """Faithful mirror of json.loads(payload) without parse_constant override."""
    return json.loads(payload)


def parse_strict_json(payload):
    """Candidate strict JSON syntax probe; rejects Python's NaN/Infinity extensions."""
    def reject_constant(token):
        raise ValueError(f"Non-standard JSON constant: {token}")
    return json.loads(payload, parse_constant=reject_constant)


class SyntheticBaselineProbe(unittest.TestCase):
    def test_valid_full_payload_passes_current_gate(self):
        value = {"version": "v70", "savedAt": "synthetic", "box": {}, "prefs": {}}
        self.assertTrue(current_builder_gate(value))

    def test_box_only_payload_also_passes_current_gate(self):
        self.assertTrue(current_builder_gate({"box": {"synthetic-agent": {"pct": 1}}}))

    def test_missing_version_still_passes_current_gate(self):
        self.assertTrue(current_builder_gate({"box": {}}))

    def test_missing_prefs_still_passes_current_gate(self):
        self.assertTrue(current_builder_gate({"version": "v70", "box": {}}))

    def test_unknown_root_fields_pass_current_gate(self):
        self.assertTrue(current_builder_gate({"box": {}, "unexpected": {"x": 1}}))

    def test_array_root_is_rejected(self):
        self.assertFalse(current_builder_gate([{"box": {}}]))

    def test_null_box_is_rejected(self):
        self.assertFalse(current_builder_gate({"box": None}))

    def test_array_box_is_rejected(self):
        self.assertFalse(current_builder_gate({"box": []}))

    def test_malformed_json_is_rejected_by_parser(self):
        with self.assertRaises(json.JSONDecodeError):
            parse_like_current_builder('{"box":')

    def test_python_json_loader_accepts_nan_extension(self):
        parsed = parse_like_current_builder('{"box": {}, "x": NaN}')
        self.assertTrue(math.isnan(parsed["x"]))
        self.assertTrue(current_builder_gate(parsed))

    def test_strict_probe_rejects_nan_extension(self):
        with self.assertRaises(ValueError):
            parse_strict_json('{"box": {}, "x": NaN}')

    def test_strict_probe_rejects_positive_infinity(self):
        with self.assertRaises(ValueError):
            parse_strict_json('{"box": {}, "x": Infinity}')

    def test_strict_probe_accepts_standard_json_null(self):
        self.assertIsNone(parse_strict_json('{"box": {}, "x": null}')["x"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
