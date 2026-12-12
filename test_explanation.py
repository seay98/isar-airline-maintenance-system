"""Identify inconsistent business rules using IDP-Z3."""

import re

from idp_engine import IDP, model_check
from idp_engine.Parse import TheoryBlock, Structure

from test_rules import BASELINE, TESTS, update_fact

EXPECTED_VIOLATIONS = {
    "T00": set(),
    "T01": {"R02"},
    "T02": {"R03"},
    "T03": {"R04"},
    "T04": {"R05"},
    "T05": {"R07"},
    "T06": {"R08"},
    "T07": {"R09", "R29"},
    "T08": {"R10"},
    "T09": {"R27"},
    "T10": set(),
    "T11": set(),
    # Extended test scenarios
    "T12": {"R06"},
    "T13": {"R06"},
    "T14": {"R15", "R24"},
    "T15": {"R16", "R24"},
    "T16": {"R17"},
    "T17": {"R20"},
    "T18": {"R22"},
    "T19": {"R28"},
    "T20": {"R35"},
    "T21": set(),
    "T22": {"R05"},
    "T23": {"R27"},
}


def find_violated_rules(code):
    """Check each business rule against the input structure."""

    vocabulary, remaining = code.split("theory T: V", 1)
    theory, remaining = remaining.split("structure S: V", 1)
    structure = remaining.split("procedure main", 1)[0]

    # Extract the content inside the theory block
    theory = theory[theory.index("{") + 1 : theory.rindex("}")]

    # Extract business rules, including their comments
    rules = re.findall(
        r"//\s*(R\d{2})\s*-\s*([^\n]*)\n" r"(.*?)(?=//\s*R\d{2}\s*-|\Z)",
        theory,
        re.S,
    )

    violated = []

    for rule_id, description, formula in rules:

        # Build a knowledge base containing only one rule
        single_rule_code = (
            vocabulary
            + "\ntheory T: V {\n"
            + formula
            + "\n}\n"
            + "structure S: V"
            + structure
        )

        kb = IDP.from_str(single_rule_code)
        T, S = kb.get_blocks("T, S")

        assert isinstance(T, TheoryBlock)
        assert isinstance(S, Structure)

        result = str(model_check(T, S)).strip()

        if result == "unsat":
            violated.append((rule_id, description, formula.strip()))

    return violated


def explain_scenario(index):
    """Explain a predefined test scenario."""

    name, changes, expected, _ = TESTS[index]

    code = BASELINE

    for predicate, value in changes.items():
        code = update_fact(code, predicate, value)

    print(f"Scenario: {name}")
    print(f"Expected: {expected}")

    violated = find_violated_rules(code)

    print("\n=== Violated Rules ===")

    if not violated:
        print("No individually violated rule found.")
        return

    for rule_id, description, formula in violated:
        print(f"\n{rule_id} - {description}")
        print(formula)

    print(f"\nTotal violated rules: {len(violated)}")


def test_all_explanations():
    """Verify conflict explanations for all test scenarios."""

    print("=== Conflict Explanation Tests ===\n")

    passed = 0

    for name, changes, _, _ in TESTS:
        code = BASELINE

        # Build the test scenario
        for predicate, value in changes.items():
            code = update_fact(code, predicate, value)

        # Extract the test ID
        test_id = name.split()[0]

        # Expected violated rules
        expected = EXPECTED_VIOLATIONS[test_id]

        # Actual violated rules detected by IDP-Z3
        violated = find_violated_rules(code)

        actual = {rule_id for rule_id, _, _ in violated}

        # Compare actual and expected results
        success = actual == expected

        if success:
            passed += 1

        status = "PASS" if success else "FAIL"

        print(
            f"[{status}] {name:<36}"
            f" Expected: {sorted(expected)}"
            f" Actual: {sorted(actual)}"
        )

    print(f"\nResult: {passed}/{len(TESTS)} " "explanation tests passed")

    return 0 if passed == len(TESTS) else 1


if __name__ == "__main__":
    raise SystemExit(test_all_explanations())
