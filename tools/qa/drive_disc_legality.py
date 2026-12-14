"""Independent count-level legality validator for six ZZZ S-rank Drive Discs.

This validates structure and roll-count arithmetic only. It does not validate
roll-value tiers, game patch changes, set-specific effects, or the chronology
of each upgrade. No player Box data is read or written.
"""
from __future__ import annotations

from collections import Counter
from itertools import product
from typing import Any

SLOTS = ("I", "II", "III", "IV", "V", "VI")
SUBSTAT_POOL = frozenset({
    "hpFlat", "atkFlat", "defFlat", "hpPct", "atkPct",
    "defPct", "critRate", "critDmg", "penFlat", "anomalyProf",
})
MAIN_OPTIONS = {
    "I": frozenset({"hpFlat"}),
    "II": frozenset({"atkFlat"}),
    "III": frozenset({"defFlat"}),
    "IV": frozenset({"hpPct", "atkPct", "defPct", "critRate", "critDmg", "anomalyProf"}),
    "V": frozenset({"hpPct", "atkPct", "defPct", "penRatio", "elementDmg"}),
    "VI": frozenset({"hpPct", "atkPct", "defPct", "anomalyMastery", "energyRegen", "impact"}),
}


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def roll_distribution_count(start_lines: int) -> int:
    if start_lines not in (3, 4):
        raise ValueError("start_lines must be 3 or 4")
    upgrades = 5 if start_lines == 4 else 4
    # Number of weak compositions of upgrades into four substats.
    from math import comb
    return comb(upgrades + 3, 3)


def generate_roll_distributions(start_lines: int) -> list[tuple[int, int, int, int]]:
    """All final per-line roll counts; does not model which level hit each line."""
    if start_lines not in (3, 4):
        raise ValueError("start_lines must be 3 or 4")
    upgrades = 5 if start_lines == 4 else 4
    results: list[tuple[int, int, int, int]] = []

    def walk(prefix: list[int], remaining: int) -> None:
        if len(prefix) == 3:
            extra = remaining
            results.append(tuple([1 + x for x in prefix + [extra]]))
            return
        for value in range(remaining + 1):
            walk(prefix + [value], remaining - value)

    walk([], upgrades)
    return results


def validate_build(build: Any) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    per_slot: dict[str, dict] = {}
    if not isinstance(build, dict):
        return {"valid": False, "errors": ["build must be an object"], "warnings": [],
                "total_rolls": 0, "is_full_54": False, "per_slot": {}, "set_effects": {}}

    discs = build.get("discs")
    if not isinstance(discs, list):
        return {"valid": False, "errors": ["discs must be an array"], "warnings": [],
                "total_rolls": 0, "is_full_54": False, "per_slot": {}, "set_effects": {}}
    if len(discs) != 6:
        errors.append(f"expected exactly 6 discs, got {len(discs)}")

    seen_slots: set[str] = set()
    set_counts: Counter[str] = Counter()
    total_rolls = 0

    for index, disc in enumerate(discs):
        prefix = f"disc[{index}]"
        if not isinstance(disc, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        slot = disc.get("slot")
        if not isinstance(slot, str) or slot not in SLOTS:
            errors.append(f"{prefix}: invalid slot {slot!r}")
            continue
        if slot in seen_slots:
            errors.append(f"slot {slot}: duplicate disc")
        seen_slots.add(slot)

        main_stat = disc.get("main_stat")
        if not isinstance(main_stat, str) or main_stat not in MAIN_OPTIONS[slot]:
            errors.append(f"slot {slot}: main_stat {main_stat!r} is not allowed")

        start_lines = disc.get("start_lines")
        if not _is_int(start_lines) or start_lines not in (3, 4):
            errors.append(f"slot {slot}: start_lines must be integer 3 or 4")
            expected_total = None
            max_per_stat = None
        else:
            upgrades = 5 if start_lines == 4 else 4
            expected_total = 4 + upgrades
            max_per_stat = 1 + upgrades
            if start_lines == 3:
                unlock = disc.get("fourth_line_unlock_level")
                if unlock is None:
                    warnings.append(f"slot {slot}: final counts cannot prove fourth line unlocked at +3; +3 is assumed")
                elif unlock != 3:
                    errors.append(f"slot {slot}: fourth line must unlock at +3")
            elif "fourth_line_unlock_level" in disc:
                errors.append(f"slot {slot}: 4-line start must not declare a fourth-line unlock")

        substats = disc.get("substats")
        if not isinstance(substats, list) or len(substats) != 4:
            errors.append(f"slot {slot}: exactly 4 substats are required")
            substats = substats if isinstance(substats, list) else []

        names = []
        for item in substats:
            if not isinstance(item, dict):
                errors.append(f"slot {slot}: every substat entry must be an object")
                continue
            stat_name = item.get("stat")
            if not isinstance(stat_name, str):
                errors.append(f"slot {slot}: substat name must be a string")
                continue
            names.append(stat_name)
        if len(names) != 4:
            errors.append(f"slot {slot}: could not read four substat names")
        if len(set(names)) != len(names):
            errors.append(f"slot {slot}: substats must be four distinct stats")

        slot_rolls = 0
        for item in substats:
            if not isinstance(item, dict):
                continue
            stat = item.get("stat")
            rolls = item.get("rolls")
            if not isinstance(stat, str) or stat not in SUBSTAT_POOL:
                errors.append(f"slot {slot}: unknown substat {stat!r}")
            if stat == main_stat:
                errors.append(f"slot {slot}: main stat {main_stat!r} cannot also be a substat")
            if not _is_int(rolls) or rolls < 1:
                errors.append(f"slot {slot}: rolls for {stat!r} must be a positive integer")
                continue
            if max_per_stat is not None and rolls > max_per_stat:
                errors.append(f"slot {slot}: {stat!r} has {rolls} rolls; max is {max_per_stat}")
            slot_rolls += rolls

        total_rolls += slot_rolls
        if expected_total is not None and slot_rolls != expected_total:
            errors.append(f"slot {slot}: expected {expected_total} total roll units, got {slot_rolls}")

        set_name = disc.get("set")
        if isinstance(set_name, str) and set_name.strip():
            set_counts[set_name.strip()] += 1

        per_slot[slot] = {
            "start_lines": start_lines if _is_int(start_lines) else None,
            "rolls": slot_rolls,
            "expected_rolls": expected_total,
            "max_rolls_per_stat": max_per_stat,
            "main_stat": main_stat,
            "substats": names,
        }

    missing = [slot for slot in SLOTS if slot not in seen_slots]
    if missing:
        errors.append("missing slots: " + ", ".join(missing))
    if not 48 <= total_rolls <= 54:
        errors.append(f"total effective roll units must be 48–54, got {total_rolls}")

    set_effects = {
        name: {
            "pieces": count,
            "two_piece_active": count >= 2,
            "four_piece_active": count >= 4,
        }
        for name, count in sorted(set_counts.items())
    }
    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "total_rolls": total_rolls,
        "is_full_54": total_rolls == 54 and not errors,
        "per_slot": per_slot,
        "set_effects": set_effects,
    }
