# Airline Maintenance System

An ISAR (Agents and Reasoning) course project using IDP-Z3 and Streamlit. The model contains 35 rules for aircraft maintenance, inspections, part certification, maintenance records, and flight clearance.

## Quick start

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/). Run from the project directory:

```bash
uv sync
uv run streamlit run main.py
```

Open the URL printed in the terminal. Choose one of 22 predefined scenarios or configure a custom scenario, then click **Run Reasoning**. The app displays consistency results and inferred predicates; for inconsistent inputs, it shows individually violated rules and their formulas. Conflicts involving multiple interacting rules may not be identified by this explanation method.

`CanStart` and `CanClear` indicate eligibility; they do not automatically start tasks or grant flight clearance.

## Command-line usage

```bash
uv run idp-engine maintenance.idp  # Run the sample model
uv run test_rules.py              # Check 22 scenarios and expected inferences
uv run test_explanation.py        # Check conflict explanations for all scenarios
uv run check_rules.py             # Check individual rule parsing
```

The baseline returns `sat`, with `CanStart = {Task02}` and `CanClear = {A01}`. Individual rule parsing does not verify the full theory's consistency.

## Files

- `maintenance.idp`: vocabulary, 35 rules, baseline facts, and execution procedure.
- `main.py`: interactive Streamlit app.
- `test_rules.py`: baseline loading, scenarios, and reasoning tests.
- `test_explanation.py`: individual rule conflict detection and explanation tests.
- `check_rules.py`: individual rule parsing checks.
- `output_*.txt`: saved sample and test output.
