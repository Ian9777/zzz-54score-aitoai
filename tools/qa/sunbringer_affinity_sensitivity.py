#!/usr/bin/env python3
"""Scenario calculator for v71 Sunbringer Fire DMG vs DEF feedback.

Assumption-driven sensitivity check only. It is NOT a complete in-game damage
simulator and NOT a production scoring formula. Verify all input stats and
damage buckets in-game before changing character weights.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    label: str
    current_def_before_robin: float
    robin_flat_def: float
    character_base_def: float = 441.0
    wengine_base_def: float = 446.0
    drive_def_pct: float = 0.16
    existing_fire_dmg_bonus: float = 0.20


def compare(s: Scenario) -> dict[str, float]:
    if s.current_def_before_robin <= 0:
        raise ValueError("Current DEF must be positive")
    if min(s.character_base_def, s.wengine_base_def, s.robin_flat_def, s.drive_def_pct) < 0:
        raise ValueError("Base stats and buffs must be non-negative")
    if s.existing_fire_dmg_bonus <= -1:
        raise ValueError("Existing Fire DMG bonus must be greater than -100%")

    # Standard percentage DEF is based on character + W-Engine base DEF.
    # Robin's flat DEF is added to the current total after this increment.
    percent_def_base = s.character_base_def + s.wengine_base_def
    added_def = percent_def_base * s.drive_def_pct
    total_def_without_robin = s.current_def_before_robin
    total_def_with_robin = total_def_without_robin + s.robin_flat_def

    # Fire DMG +10% is compared only against the existing Fire DMG bonus
    # bucket (+20% from the signature W-Engine). Fire Sharp DMG is a distinct
    # multiplier in the Sharp DMG formula and is intentionally not added here.
    fire_gain = 0.10 / (1.0 + s.existing_fire_dmg_bonus)

    def_gain_without_robin = added_def / total_def_without_robin
    def_gain_with_robin = added_def / total_def_with_robin
    return {
        "percent_def_base": percent_def_base,
        "added_def": added_def,
        "def_gain_without_robin": def_gain_without_robin,
        "def_gain_with_robin": def_gain_with_robin,
        "fire_gain": fire_gain,
        "fire_vs_def_without_robin": fire_gain / def_gain_without_robin,
        "fire_vs_def_with_robin": fire_gain / def_gain_with_robin,
    }


def main() -> None:
    cases = (
        Scenario("Signature Fire DMG +20%, no Robin", 3023, 0),
        Scenario("Signature Fire DMG +20%, Robin +800 DEF", 3023, 800),
    )
    for case in cases:
        result = compare(case)
        print(
            f"{case.label}: percent DEF base={result['percent_def_base']:.0f}; "
            f"+16% DEF={result['added_def']:.2f}; "
            f"DEF gain={result['def_gain_without_robin']:.3%}/"
            f"{result['def_gain_with_robin']:.3%} (without/with Robin); "
            f"+10% Fire DMG={result['fire_gain']:.3%}; "
            f"Fire/DEF ratio={result['fire_vs_def_without_robin']:.2f}x/"
            f"{result['fire_vs_def_with_robin']:.2f}x"
        )

    # Regression checks for the explicitly documented assumptions.
    ref = compare(cases[0])
    assert ref["percent_def_base"] == 887
    assert round(ref["added_def"], 2) == 141.92
    assert round(ref["def_gain_without_robin"] * 100, 3) == 4.695
    assert round(ref["fire_gain"] * 100, 3) == 8.333
    robin = compare(cases[1])
    assert round(robin["def_gain_with_robin"] * 100, 3) == 3.712
    assert robin["def_gain_with_robin"] < ref["def_gain_without_robin"]


if __name__ == "__main__":
    main()
