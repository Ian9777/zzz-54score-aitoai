"""Run with: python -m unittest tools.qa.test_drive_disc_legality"""
import unittest

from tools.qa.drive_disc_legality import (
    generate_roll_distributions,
    roll_distribution_count,
    validate_build,
)

MAIN = {
    "I": "hpFlat", "II": "atkFlat", "III": "defFlat",
    "IV": "critRate", "V": "elementDmg", "VI": "atkPct",
}
SUBS = {
    "I": ["atkFlat", "defFlat", "atkPct", "critRate"],
    "II": ["hpFlat", "defFlat", "atkPct", "critRate"],
    "III": ["hpFlat", "atkFlat", "atkPct", "critRate"],
    "IV": ["hpFlat", "atkFlat", "defFlat", "critDmg"],
    "V": ["hpFlat", "atkFlat", "defFlat", "critRate"],
    "VI": ["hpFlat", "defFlat", "critRate", "critDmg"],
}


def sample_build(start_lines=4):
    per_stat = [2, 2, 2, 3] if start_lines == 4 else [2, 2, 2, 2]
    return {
        "discs": [
            {
                "slot": slot,
                "set": "setA" if index < 4 else "setB",
                "main_stat": MAIN[slot],
                "start_lines": start_lines,
                "fourth_line_unlock_level": 3 if start_lines == 3 else None,
                "substats": [
                    {"stat": stat, "rolls": rolls}
                    for stat, rolls in zip(SUBS[slot], per_stat)
                ],
            }
            for index, slot in enumerate(("I", "II", "III", "IV", "V", "VI"))
        ]
    }


class DriveDiscLegalityTests(unittest.TestCase):
    def test_all_four_line_is_54(self):
        result = validate_build(sample_build(4))
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["total_rolls"], 54)
        self.assertTrue(result["is_full_54"])
        self.assertTrue(result["set_effects"]["setA"]["four_piece_active"])
        self.assertTrue(result["set_effects"]["setB"]["two_piece_active"])

    def test_all_three_line_is_48(self):
        result = validate_build(sample_build(3))
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["total_rolls"], 48)
        self.assertFalse(result["is_full_54"])

    def test_mixed_build_is_51(self):
        build = sample_build(4)
        for disc in build["discs"][:3]:
            disc["start_lines"] = 3
            disc["fourth_line_unlock_level"] = 3
            disc["substats"] = [
                {"stat": stat, "rolls": 2}
                for stat in SUBS[disc["slot"]]
            ]
        result = validate_build(build)
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["total_rolls"], 51)

    def test_duplicate_substat_rejected(self):
        build = sample_build()
        build["discs"][0]["substats"][3]["stat"] = build["discs"][0]["substats"][0]["stat"]
        self.assertFalse(validate_build(build)["valid"])

    def test_main_substat_overlap_rejected(self):
        build = sample_build()
        build["discs"][0]["substats"][0]["stat"] = "hpFlat"
        self.assertFalse(validate_build(build)["valid"])

    def test_invalid_main_for_slot_rejected(self):
        build = sample_build()
        build["discs"][0]["main_stat"] = "critRate"
        self.assertFalse(validate_build(build)["valid"])

    def test_per_stat_cap_rejected(self):
        build = sample_build()
        build["discs"][0]["substats"][0]["rolls"] = 7
        self.assertFalse(validate_build(build)["valid"])

    def test_roll_total_mismatch_rejected(self):
        build = sample_build()
        build["discs"][0]["substats"][0]["rolls"] = 1
        self.assertFalse(validate_build(build)["valid"])

    def test_unknown_substat_rejected(self):
        build = sample_build()
        build["discs"][0]["substats"][0]["stat"] = "impact"
        self.assertFalse(validate_build(build)["valid"])

    def test_three_line_unlock_level_must_be_three(self):
        build = sample_build(3)
        build["discs"][0]["fourth_line_unlock_level"] = 6
        self.assertFalse(validate_build(build)["valid"])

    def test_malformed_unhashable_values_do_not_crash(self):
        build = sample_build()
        build["discs"][0]["main_stat"] = ["not", "a", "stat"]
        build["discs"][0]["substats"][0]["stat"] = ["bad"]
        result = validate_build(build)
        self.assertFalse(result["valid"])
        self.assertTrue(result["errors"])

    def test_generated_distribution_counts(self):
        four = generate_roll_distributions(4)
        three = generate_roll_distributions(3)
        self.assertEqual(len(four), roll_distribution_count(4))
        self.assertEqual(len(three), roll_distribution_count(3))
        self.assertEqual(len(four), 56)
        self.assertEqual(len(three), 35)
        self.assertTrue(all(sum(x) == 9 and max(x) <= 6 and min(x) >= 1 for x in four))
        self.assertTrue(all(sum(x) == 8 and max(x) <= 5 and min(x) >= 1 for x in three))


if __name__ == "__main__":
    unittest.main(verbosity=2)
