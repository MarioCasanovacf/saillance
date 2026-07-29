#!/usr/bin/env python3
"""Reference implementation of the structural-signature checker.

Standard library only. This module is the semantics of record for structural
distinctness and minimal-channel activation; runners may reimplement it, but a
disagreement with this implementation is a bug in the runner.
"""

import json
from pathlib import Path

CONTRACT = json.loads((Path(__file__).parent / "contract.json").read_text(encoding="utf-8"))
SPEC = CONTRACT["structural_signature"]
TIERS = SPEC["channel_tiers"]


def validate_signature(sig):
    """Return a list of errors for one signature block. Empty list means valid."""
    errors = []
    for field in SPEC["fields"]:
        if field not in sig:
            errors.append(f"missing field: {field}")
    if errors:
        return errors
    if sig["observation_unit"] not in SPEC["observation_units"]:
        errors.append(f"unknown observation_unit: {sig['observation_unit']}")
    if sig["transformation"] not in SPEC["transformations"]:
        errors.append(f"unknown transformation: {sig['transformation']}")
    if not isinstance(sig["channels"], dict) or not sig["channels"]:
        errors.append("channels must be a non-empty mapping of variable to channel")
    else:
        for variable, channel in sig["channels"].items():
            if channel not in SPEC["channels"]:
                errors.append(f"unknown channel for {variable}: {channel}")
    if not isinstance(sig["question"], str) or not sig["question"].strip():
        errors.append("question must be a non-empty sentence")
    return errors


def hard_tuple(sig):
    """The comparable tuple of hard fields."""
    return (
        sig["observation_unit"],
        sig["transformation"],
        tuple(sorted(sig["channels"].items())),
    )


def structurally_distinct(a, b):
    """Apply the distinctness rule from the contract."""
    if a["observation_unit"] != b["observation_unit"]:
        return True
    if a["transformation"] != b["transformation"]:
        return True
    channels_a, channels_b = a["channels"], b["channels"]
    for variable in set(channels_a) | set(channels_b):
        in_a, in_b = variable in channels_a, variable in channels_b
        if in_a != in_b:
            return True
        if in_a and in_b and TIERS[channels_a[variable]] != TIERS[channels_b[variable]]:
            return True
    return False


def satisfies(sig, requirement):
    """Does one signature satisfy one revealed_by requirement object?"""
    if "observation_unit" in requirement:
        if sig["observation_unit"] not in requirement["observation_unit"]:
            return False
    if "transformation" in requirement:
        if sig["transformation"] not in requirement["transformation"]:
            return False
    for variable, allowed in requirement.get("channels_for", {}).items():
        if sig["channels"].get(variable) not in allowed:
            return False
    return True


def validate_set(signatures, phenomena=()):
    """Check a full alternative set. Returns a list of failures; empty means the set passes.

    Failures cover: invalid signatures, cosmetic collapse between any pair, and any
    planted phenomenon whose minimal revelation no alternative activates.
    """
    failures = []
    for sig in signatures:
        for error in validate_signature(sig):
            failures.append(f"{sig.get('alternative_id', '?')}: {error}")
    if failures:
        return failures
    for i in range(len(signatures)):
        for j in range(i + 1, len(signatures)):
            if not structurally_distinct(signatures[i], signatures[j]):
                a = signatures[i].get("alternative_id", f"#{i}")
                b = signatures[j].get("alternative_id", f"#{j}")
                failures.append(f"cosmetic collapse: {a} and {b} share the same hard-field tuple")
    for phenomenon in phenomena:
        requirements = phenomenon["revealed_by"]["any_of"]
        if not any(satisfies(sig, req) for sig in signatures for req in requirements):
            failures.append(
                f"phenomenon not revealed: {phenomenon['phenomenon_id']} "
                f"(minimal revelation: {phenomenon['minimal_revelation']})"
            )
    return failures


if __name__ == "__main__":
    fixture = json.loads((Path(__file__).parent / "fixture.json").read_text(encoding="utf-8"))
    print(json.dumps({
        "phenomena": [p["phenomenon_id"] for p in fixture["planted_phenomena"]],
        "hard_fields": SPEC["hard_fields"],
    }, indent=2))
