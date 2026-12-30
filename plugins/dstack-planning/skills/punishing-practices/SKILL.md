---
name: punishing-practices
description: 'Use when a workflow, plan, diff, or completed work cycle must be checked for practices that punish the project later. Not for source, remote, credential, publish, deploy, or irreversible changes.'
---

# Punishing practices

Audit one concrete workflow, plan, diff, or work cycle read-only in chat across five punishing-practice classes, quoting exact evidence lines and naming cheaper root-cause alternatives (or reporting clean with stated coverage). Mutate zero files, VCS, credentials, or remotes.

## Five-class scan

Require a concrete readable target (file path, pasted text, diff range, workflow, or cycle description; optional success metric/budget and scope hint; halt if empty/unreadable without widens or guesses). Scan all five classes:
1. `Symptom patching`: suppressing warnings, errors, red tests, or invariant breaches (including silent default coercions and catch-all fallbacks for impossible interior states) instead of fixing root causes.
2. `Infinite retries`: loops, hooks, or agent steps lacking bounded attempts, backoff ceilings, or stop predicates.
3. `Weak verification`: tautological assertions, mocked-out SUT checks, missing assertions, or gates green while the target defect survives.
4. `Score chasing`: optimizing a proxy rubric/metric while real product behavior degrades or stays unmeasured.
5. `Budget burn`: unbounded spend, token, time, or iteration accumulation unlinked to outcome gates.

Quote exact evidence + one cheaper alternative per confirmed hit (stating explicitly if none exists), list intent-dependent lines separately as `unconfirmed` without promoting them, disclose any unscanned classes on interruption, and report clean only when all five classes pass.
