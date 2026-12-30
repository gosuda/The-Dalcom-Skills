---
name: model-challenge
description: 'Use when a user requests an independent Codex or Gemini review of uncommitted code, a branch diff, or a specific commit. Do not use for unconfirmed or unattended review sends, or source mutation.'
disable-model-invocation: true
---

# Model challenge

Dispatch a resolved git diff to an external read-only reviewer (`Codex`, `Gemini`, or `both`) on explicit human invocation after paid/external-send preview approval, returning structured `file:line` findings, two-axis isolation, missed-reviewer accounting, and cross-model agreement/disagreement synthesis in chat. Local repo stays strictly read-only.

## Diff resolution, external-send preview gate, and isolated dispatch

1. Require diff reference (working tree, branch..merge-base, or commit SHA) and reviewer choice (`Codex`, `Gemini`, or `both`; optional focus lens and project guidance). Halt without sending if ref fails to resolve, diff is empty, or diff exceeds the target reviewer's context window.
2. Preview exact selected reviewer(s), diff scope, read-only sandbox/no-auto-approval execution mode, and paid external code-egress consequence; External assessments require approval, so stop and send nothing unless the user explicitly approves.
3. Run each selected external reviewer read-only without substituting another model on failure: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. List every declined, unavailable, errored, or scope-rejected external reviewer explicitly as a missed external reviewer (never passing or silent).
4. When both models return, synthesize agreements and disagreements with per-model attribution, then emit per-reviewer findings (`file`, `line`, `confidence`), synthesis, missed-reviewer list (or `none`), scope limits, and two-axis isolation records.
