---
name: cybernetic-loop
description: 'Use when the caller supplies a falsifiable out-of-happy-path invariant and a finite budget. Restores via bounded patches or reverts. Not for normal feature delivery or universal retries.'
---

# Cybernetic loop

Restore one falsifiable broken property outside the happy path within a finite integer patch budget, or restore every byte to the pre-run checkpoint. Do not use for feature work, already-passing behavior, or generic retries. Use only this literal vocabulary: `invariant`, `executable check set`, `patch budget`, `candidate patch`, `check result`, `checkpoint`, `run transcript`.

## 1. Validate and freeze the run contract

Reject as `invalid-input` with zero mutations unless the caller supplies one executable-falsifiable `invariant`, a positive integer `patch budget` (1 unit spent per attempted `candidate patch`, kept or reverted), and a repo working tree with existing executable checks.
1. Derive and record the minimal local working-tree scope (zero remote writes; any out-of-scope need halts as `non-converged` rather than widening).
2. Encode the `invariant` as an unweakened pass/fail check, combine with existing repo checks, and echo the frozen `executable check set` (exact commands, pass criteria, scope, `patch budget`). Never edit, drop, or weaken any frozen check.
3. Byte-checkpoint the entire bounded scope (including pre-existing dirty edits); if exact restoration is unavailable, halt before mutation as `non-converged`.
4. Run the full `executable check set` once: if all checks pass, return `already-holds` untouched.

## 2. Propose, test, and revert or converge

Make any touched state-changing operations idempotent and crash-reconciling (derive actions from observed vs target state delta, write via temp-file + atomic rename, and detect stale locks or partial records).

While checks fail and `patch budget` > 0, keep checkpoint and keep/revert ownership in the parent and dispatch each `candidate patch` proposer independently: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. If proposal ends `not run`, restore the `checkpoint` and return `non-converged`.

Apply the single smallest `candidate patch` inside scope, decrement `patch budget`, and run the full frozen `executable check set`:
- Keep only if `>=1` previously failing check now passes and `0` previously passing checks regress; otherwise revert immediately as `candidate-regression`.
- Return `restored` as soon as all frozen checks pass in one run.
- Otherwise, on exhausted budget, repeated failure, state oscillation, `unavailable-check`, or needed scope widening, restore the `checkpoint` completely (reporting `recovery-failure` with exact delta if restoration itself fails) and return `non-converged` with stop class, frozen contract, isolation fields, and complete `run transcript`.
