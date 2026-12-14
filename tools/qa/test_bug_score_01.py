#!/usr/bin/env python3
"""Regression tests for BUG-SCORE-01. Run: python -m unittest tools.qa.test_bug_score_01"""
from pathlib import Path
import unittest

SOURCE = Path("shared/app/ZZZ54Score_v70_Source.html")


def armorer_score(defense: float, crit_rate: float, pen: float, combat_bonus: float,
                  defense_ignore: float = 0.0) -> float:
    effective_def = max(0.0, defense) * 1.15
    combat_cr = crit_rate + combat_bonus
    p1 = min(1.0, max(0.0, combat_cr / 100.0))
    p2 = min(1.0, max(0.0, (combat_cr - 100.0) / 100.0))
    sharp_crit = (1.0 + p1 * 1.50) * (1.0 + p2 * 1.50)
    defense_multiplier = 794.0 / (max(1.0, 953.0 * (1.0 - defense_ignore) - max(0.0, pen)) + 794.0)
    return effective_def * sharp_crit * defense_multiplier


def relative_score(defense: float, crit_rate: float, pen: float, bonus: float,
                   defense_ignore: float, reference_cr: float) -> float:
    reference = armorer_score(defense, reference_cr, pen, bonus, defense_ignore)
    return armorer_score(defense, crit_rate, pen, bonus, defense_ignore) / reference * 100.0

def second_laceration_chance(combat_cr: float) -> float:
    return min(1.0, max(0.0, (combat_cr - 100.0) / 100.0))


class BugScore01Tests(unittest.TestCase):
    def test_sunbringer_128_is_second_laceration_cap(self):
        values = [relative_score(3023, cr, 27, 72, 0.20, 129.3)
                  for cr in (127.9, 128.0, 128.1, 129.3)]
        self.assertAlmostEqual(values[0], 99.94, places=2)
        for value in values[1:]:
            self.assertAlmostEqual(value, 100.0, places=7)

    def test_claret_129_is_second_laceration_cap(self):
        values = [relative_score(2980, cr, 27, 71, 0.0, 130.5)
                  for cr in (128.9, 129.0, 129.1, 130.5)]
        self.assertAlmostEqual(values[0], 99.94, places=2)
        for value in values[1:]:
            self.assertAlmostEqual(value, 100.0, places=7)

    def test_threshold_is_exactly_200_percent(self):
        self.assertAlmostEqual(second_laceration_chance(199.9), 0.999, places=7)
        self.assertEqual(second_laceration_chance(200.0), 1.0)
        self.assertEqual(second_laceration_chance(201.3), 1.0)

    def test_source_uses_documented_combat_bonuses(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("const crBase = s.cr + 72;", source)
        self.assertIn("const crBase = s.cr + 71;", source)
        self.assertIn("const effCr = v.cr + 72;", source)
        self.assertIn("const effCr = v.cr + 71;", source)
        self.assertEqual(source.count("effCr < 200"), 2)
        self.assertIn("lastModelPct = modelPct;", source)
        self.assertIn("version: 'v71-candidate'", source)
        self.assertIn("schemaVersion: 2", source)
        self.assertNotIn("crBase = s.cr + 44", source)
        self.assertNotIn("crBase = s.cr + 43", source)
        self.assertNotIn("effCr < 198", source)
        self.assertIn("暴率 129.3%（進戰 201.3%）", source)
        self.assertIn("暴率 130.5%（進戰 201.5%）", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
