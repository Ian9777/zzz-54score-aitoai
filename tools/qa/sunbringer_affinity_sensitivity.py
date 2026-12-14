#!/usr/bin/env python3
"""Scenario calculator for the v71 Sunbringer Fire DMG vs DEF feedback.

This is an assumption-driven sensitivity check, NOT a complete in-game damage
simulator and NOT a production scoring formula. Inputs must be replaced with
verified in-game values before changing character weights.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    label: str
    current_def_before_robin: float
    robin_flat_def: float
    base_def: float = 441.0
    drive_def_pct: float = 0.16
    existing_fire_bonus: float = 0.20


def compare(s: Scenario) -> dict[str, float]:
    if s.current_def_before_robin <= 0 or s.base_def < 0:
        raise ValueError("DEF values must be positive/non-negative")
    if s.robin_flat_def < 0 or s.drive_def_pct < 0:
        raise ValueError("Buff values must be non-negative")
    if s.existing_fire_bonus <= -1:
        raise ValueError("Existing DMG bonus must be greater than -100%")

    added_def = s.base_def * s.drive_def_pct
    total_def_without_robin = s.current_def_before_robin
    total_def_with_robin = total_def_without_robin + s.robin_flat_def
    fire_gain = 0.10 / (1.0 + s.existing_fire_bonus)

    return {
        "added_def": added_def,
        "def_gain_without_robin": added_def / total_def_without_robin,
        "def_gain_with_robin": added_def / total_def_with_robin,
        "fire_gain": fire_gain,
        "fire_vs_def_without_robin": fire_gain / (added_def / total_def_without_robin),
        "fire_vs_def_with_robin": fire_gain / (added_def / total_def_with_robin),
    }


def main() -> None:
    cases = (
        Scenario("20% existing Fire/DMG bonus", 3023, 0, existing_fire_bonus=0.20),
        Scenario("20% existing bonus + Robin 800 DEF", 3023, 800, existing_fire_bonus=0.20),
        Scenario("30% same-bucket bonus", 3023, 0, existing_fire_bonus=0.30),
        Scenario("30% same-bucket bonus + Robin 800 DEF", 3023, 800, existing_fire_bonus=0.30),
    )
    for case in cases:
        result = compare(case)
        print(
            f"{case.label}: +16% DEF={result['added_def']:.2f} DEF; "
            f"DEF gain={result['def_gain_without_robin']:.3%}/"
            f"{result['def_gain_with_robin']:.3%} (without/with Robin); "
            f"+10% Fire DMG={result['fire_gain']:.3%}; "
            f"Fire/DEF ratio={result['fire_vs_def_without_robin']:.2f}x/"
            f"{result['fire_vs_def_with_robin']:.2f}x"
        )

    # Regression assertions for the documented reference assumptions.
    ref = compare(cases[0])
    assert round(ref["added_def"], 2) == 70.56
    assert round(ref["def_gain_without_robin"] * 100, 3) == 2.334
    assert round(ref["fire_gain"] * 100, 3) == 8.333
    assert compare(cases[1])["def_gain_with_robin"] < ref["def_gain_without_robin"]


if __name__ == "__main__":
    main()
