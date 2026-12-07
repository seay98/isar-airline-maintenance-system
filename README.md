# Airline Maintenance System

An ISAR (Agents and Reasoning) course project using IDP-Z3 to model airline maintenance. The model contains 35 rules covering tasks, aircraft status, inspections, part certification, maintenance records, and flight clearance.

## Quick start

Requires Python 3.13+ and uv. Run from the project directory:

```bash
uv sync
uv run idp-engine maintenance.idp
```

The program checks the sample structure and expands the model. The current example returns `sat`, with `CanStart = {Task02}` and `CanClear = {A01}`.

## Rule relationships

The diagram groups related rules and shows their main connections through shared predicates. Arrows indicate conceptual dependencies, not execution order; all constraints apply together.

```mermaid
flowchart TD
    identity["Task ownership and aircraft IDs<br/>R01, R10"]
    status["Aircraft status<br/>R02, R11-R14"]
    tasks["Task lifecycle and exclusivity<br/>R03, R15, R19"]
    checks["Required task checks<br/>R08, R17, R18, R23"]
    parts["Replacement and certification<br/>R05, R22"]
    records["Records and technician qualifications<br/>R06, R16, R24-R27"]
    schedule["Scheduling and safety<br/>R07, R28-R30"]
    inspections["Critical inspections<br/>R04, R20, R21"]
    clearance["Flight clearance constraints<br/>R09, R35"]
    allChecks["R32: AllChecksDone"]
    allInspections["R31: AllInspectionsDone"]
    canStart["R33: CanStart"]
    canClear["R34: CanClear"]

    identity --> tasks
    tasks --> status
    tasks --> checks
    tasks --> records
    tasks --> parts
    tasks --> schedule
    checks --> allChecks
    inspections --> allInspections
    status --> canStart
    tasks --> canStart
    checks --> canStart
    parts --> canStart
    schedule --> canStart
    status --> canClear
    tasks --> canClear
    allInspections --> canClear
    schedule -->|UnresolvedSafetyIssue| canClear
    clearance -->|Completed| tasks
    clearance -->|ClearedForFlight| status
    clearance -->|ClearedForFlight| inspections
```

`CanStart` and `CanClear` describe eligibility; they do not automatically start tasks or grant clearance. `AllChecksDone` summarizes task checks and is not directly referenced by either eligibility rule.

## Files

- `maintenance.idp`: vocabulary, rules, sample structure, and execution procedure.
- `check_rules.py`: checks whether individual rules parse; does not validate the full theory's consistency.
- `output_baseline.txt`: sample execution output.
- `main.py`: placeholder Python entry point; use the command above to run the model.

To check individual rules:

```bash
uv run check_rules.py
```
