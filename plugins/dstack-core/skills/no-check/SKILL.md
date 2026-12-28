---
name: no-check
description: Defer all tests and validation until the complete change is ready, then verify it before delivery.
disable-model-invocation: true
---

# Check after implementation

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Use this schedule only when the user selects it for a specific change. It changes timing, not scope or permissions. It does not turn off checks, weaken acceptance criteria, or authorize publication.

## Before editing

Identify the requested outcome, its edge cases, and the checks that will prove them. Read the relevant source, callers, tests, and project commands. Do not run a baseline. If a binding rule requires a check before the change is complete, name the conflict and stop the affected work. Never bypass a required gate.

## While editing

Read and edit only. Write the tests with the implementation, but run no tests, builds, type checks, linters, format checks, previews, or other validation. Do not start a watcher or schedule a check in the background. Give every worker the same restriction. A finished file, subtask, or worker is not the finish line.

Wait until all requested behavior, affected callers, tests, and required generated or documented changes are in place and all writers have stopped. If work stops earlier, say what remains and that verification has not run. Do not present partial work as checked.

## After the last edit

Run the required project checks and exercise each requested edge case. Include checks deferred by workers. Confirm that each check exercised the intended behavior and report the command and result. A missing check, an empty test selection, or a failed command does not prove the change.

If a check exposes a defect, return to editing. Finish the repair before running checks again. Repeat every check whose result the repair could change. Report any failure or missing evidence before handing back the work. The schedule ends with this request.
