"""Automated tests for the Airline Maintenance System."""

import re
from pathlib import Path
from idp_engine import IDP, model_check, model_expand
from typing import cast
from idp_engine.Parse import TheoryBlock, Structure

BASELINE = Path("maintenance.idp").read_text()


def update_fact(code, name, value):
    """Replace a complete interpretation in the structure."""
    pattern = rf"\b{name}\s*:=\s*\{{[^}}]*\}}\s*\."

    code, count = re.subn(
        pattern,
        lambda _: f"{name} := {value}.",
        code,
        count=1,
    )

    if count != 1:
        raise ValueError(f"Fact not found: {name}")

    return code


def check_model(model, expected_facts):
    """Check the expected derived predicate interpretations."""
    for name, value in expected_facts.items():
        pattern = rf"\b{name}\s*:=\s*\{{([^}}]*)\}}"
        match = re.search(pattern, model)

        if not match:
            return False

        actual = {item.strip() for item in match.group(1).split(",") if item.strip()}

        if actual != set(value):
            return False

    return True


def run_test(name, changes, expected, expected_facts=None):
    """Run one independent test scenario."""
    code = BASELINE

    for predicate, value in changes.items():
        code = update_fact(code, predicate, value)

    kb = IDP.from_str(code)
    T, S = kb.get_blocks("T, S")

    T = cast(TheoryBlock, T)
    S = cast(Structure, S)

    result = str(model_check(T, S)).strip()
    passed = result == expected

    if passed and result == "sat" and expected_facts is not None:
        models = model_expand(T, S, max=1)
        model = next(models, None)
        passed = model is not None and check_model(str(model), expected_facts)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name:<36}" f" Expected: {expected:<5} Actual: {result}")

    return passed


TESTS = [
    (
        "T00 - Baseline",
        {},
        "sat",
        {
            "AllInspectionsDone": {"A01"},
            "AllChecksDone": {"Task01"},
            "CanStart": {"Task02"},
            "CanClear": {"A01"},
        },
    ),
    (
        "T01 - Conflicting statuses",
        {
            "HasStatus": (
                "{(A01, ReadyForFlight), "
                "(A01, UnderMaintenance), "
                "(A01, Grounded), "
                "(A02, Grounded)}"
            ),
        },
        "unsat",
        None,
    ),
    (
        "T02 - Grounding not confirmed",
        {
            "GroundedAtStart": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T03 - Incomplete inspection",
        {
            "InspectionDone": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T04 - Uncertified part",
        {
            "Certified": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T05 - Schedule conflict",
        {
            "FlightScheduled": "{(A01, T2), (A02, T1)}",
        },
        "unsat",
        None,
    ),
    (
        "T06 - Incomplete task checks",
        {
            "CheckDone": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T07 - Unresolved safety issue",
        {
            "UnresolvedSafetyIssue": "{A01}",
        },
        "unsat",
        None,
    ),
    (
        "T08 - Duplicate aircraft ID",
        {
            "ID": "{A01 -> ID01, A02 -> ID01}",
        },
        "unsat",
        None,
    ),
    (
        "T09 - Unqualified technician",
        {
            "Qualified": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T10 - Clearance blocked",
        {
            "UnresolvedSafetyIssue": "{A01}",
            "ClearedForFlight": "{}",
            "FlightScheduled": "{}",
        },
        "sat",
        {
            "CanClear": set(),
            "CanStart": {"Task02"},
        },
    ),
    (
        "T11 - Maintenance not scheduled",
        {
            "MaintenanceScheduled": "{}",
        },
        "sat",
        {
            "CanStart": set(),
            "CanClear": {"A01"},
        },
    ),
    (
        "T12 - Missing technician",
        {
            "PerformedBy": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T13 - Missing timestamp",
        {
            "Timestamp": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T14 - Completed but not started",
        {
            "Starts": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T15 - Missing maintenance record",
        {
            "RecordOf": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T16 - Unexpected check",
        {
            "CheckDone": ("{(Task01, EngineCheck), " "(Task01, BrakeCheck)}"),
        },
        "unsat",
        None,
    ),
    (
        "T17 - Unexpected inspection",
        {
            "InspectionDone": ("{(A01, EngineCheck), " "(A01, BrakeCheck)}"),
        },
        "unsat",
        None,
    ),
    (
        "T18 - Replacement not recorded",
        {
            "Replaced": "{}",
        },
        "unsat",
        None,
    ),
    (
        "T19 - Maintenance without unfinished tasks",
        {
            "MaintenanceScheduled": ("{(A01, T1), (A02, T1)}"),
        },
        "unsat",
        None,
    ),
    (
        "T20 - Clearance with unfinished tasks",
        {
            "HasStatus": (
                "{(A01, ReadyForFlight), " "(A02, ReadyForFlight), " "(A02, Grounded)}"
            ),
            "InspectionDone": ("{(A01, EngineCheck), " "(A02, BrakeCheck)}"),
            "ClearedForFlight": "{A01, A02}",
        },
        "unsat",
        None,
    ),
    (
        "T21 - Eligible but not cleared",
        {
            "ClearedForFlight": "{}",
            "FlightScheduled": "{}",
        },
        "sat",
        {
            "AllInspectionsDone": {"A01"},
            "AllChecksDone": {"Task01"},
            "CanStart": {"Task02"},
            "CanClear": {"A01"},
        },
    ),
    (
        "T22 - Part certified for wrong model",
        {
            "Certified": "{(Part01, B737)}",
        },
        "unsat",
        None,
    ),
    (
        "T23 - Technician qualified for wrong model",
        {
            "Qualified": "{(Tech01, B737)}",
        },
        "unsat",
        None,
    ),
]


def main():
    print("=== Airline Maintenance System Tests ===\n")

    passed = sum(run_test(*test) for test in TESTS)

    print(f"\nResult: {passed}/{len(TESTS)} tests passed")

    return 0 if passed == len(TESTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
