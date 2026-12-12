"""Interactive Airline Maintenance System powered by IDP-Z3."""

import streamlit as st
from idp_engine import IDP, model_check, model_expand
from idp_engine.Parse import TheoryBlock, Structure

from test_rules import BASELINE, TESTS, update_fact
from test_explanation import find_violated_rules


def reason(changes):
    """Run IDP-Z3 reasoning with modified input facts."""
    code = BASELINE

    for name, value in changes.items():
        code = update_fact(code, name, value)

    kb = IDP.from_str(code)
    T, S = kb.get_blocks("T, S")

    assert isinstance(T, TheoryBlock)
    assert isinstance(S, Structure)

    result = str(model_check(T, S)).strip()
    model = None

    if result == "sat":
        model = next(model_expand(T, S, max=1), None)

    return result, model, code


def custom_scenario():
    """Build a custom scenario based on the baseline."""
    st.sidebar.subheader("Aircraft A01")

    inspection = st.sidebar.checkbox("Critical inspection completed", value=True)

    checks = st.sidebar.checkbox("Required task checks completed", value=True)

    certified = st.sidebar.checkbox("Replacement part certified", value=True)

    qualified = st.sidebar.checkbox("Technician qualified", value=True)

    safety = st.sidebar.checkbox("Unresolved safety issue", value=False)

    cleared = st.sidebar.checkbox("Flight clearance granted", value=True)

    flight = st.sidebar.checkbox("Flight scheduled", value=True)

    st.sidebar.subheader("Aircraft A02")

    maintenance = st.sidebar.checkbox("Maintenance scheduled", value=True)

    return {
        "InspectionDone": "{(A01, EngineCheck)}" if inspection else "{}",
        "CheckDone": "{(Task01, EngineCheck)}" if checks else "{}",
        "Certified": "{(Part01, A320)}" if certified else "{}",
        "Qualified": "{(Tech01, A320)}" if qualified else "{}",
        "UnresolvedSafetyIssue": "{A01}" if safety else "{}",
        "ClearedForFlight": "{A01}" if cleared else "{}",
        "FlightScheduled": "{(A01, T2)}" if flight else "{}",
        "MaintenanceScheduled": "{(A02, T1)}" if maintenance else "{}",
    }


def show_result(result, model, code):
    """Display consistency and inferred predicates."""
    st.subheader("Reasoning Results")

    if result == "unsat":
        st.error("UNSAT — The input facts violate the rules.")

        with st.spinner("Identifying violated rules..."):
            violated = find_violated_rules(code)

        st.subheader("Conflict Explanation")

        if violated:
            st.metric("Violated Rules", len(violated))

            for rule_id, description, formula in violated:
                with st.container(border=True):
                    st.markdown(f"### :red[{rule_id}]")
                    st.write(description)
                    st.code(formula, language="text")
        else:
            st.warning(
                "No individually violated rule was identified. "
                "The conflict may involve multiple interacting rules."
            )
        return

    if result != "sat":
        st.warning(f"Reasoning result: {result}")
        return

    st.success("SAT — All rules are satisfied.")

    if model is None:
        st.warning("No model returned.")
        return

    st.subheader("Inferred Predicates")

    st.code(str(model), language="text")


def main():
    st.set_page_config(
        page_title="Airline Maintenance System",
        page_icon="✈️",
        layout="wide",
    )

    st.title("✈️ Airline Maintenance System")
    st.caption("Knowledge Representation and Reasoning with IDP-Z3")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Aircraft", 2)
    c2.metric("Business Rules", 35)
    c3.metric("Predicates", 24)
    c4.metric("Test Scenarios", len(TESTS))

    st.sidebar.header("Scenario Configuration")

    mode = st.sidebar.radio(
        "Mode",
        ["Predefined Scenario", "Custom Scenario"],
    )

    expected = None

    if mode == "Predefined Scenario":
        index = st.sidebar.selectbox(
            "Select a test scenario",
            range(len(TESTS)),
            format_func=lambda i: TESTS[i][0],
        )

        name, changes, expected, _ = TESTS[index]

    else:
        name = "Custom Scenario"
        changes = custom_scenario()

    st.subheader("Aircraft Overview")

    left, right = st.columns(2)

    with left:
        st.markdown("### A01 — A320")
        st.write("Maintenance task: Task01")
        st.write("Required check: EngineCheck")
        st.write("Replacement part: Part01")
        st.write("Technician: Tech01")

    with right:
        st.markdown("### A02 — A320")
        st.write("Maintenance task: Task02")
        st.write("Required check: BrakeCheck")
        st.write("Replacement part: None")

    st.divider()

    st.subheader(name)

    with st.expander("Modified Input Facts"):
        if changes:
            st.json(changes)
        else:
            st.write("Original baseline structure.")

    if st.button("Run Reasoning", type="primary"):
        try:
            with st.spinner("Running IDP-Z3..."):
                result, model, code = reason(changes)

            show_result(result, model, code)

            if expected is not None:
                if result == expected:
                    st.success(f"Expected result confirmed: {expected}")
                else:
                    st.error(f"Expected: {expected}, Actual: {result}")

            with st.expander("IDP-Z3 Source Code"):
                st.code(code, language="text")

        except Exception as error:
            st.error(f"Reasoning failed: {error}")


if __name__ == "__main__":
    main()
