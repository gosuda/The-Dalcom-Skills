---
name: triage-security-finding
description: 'Use when one concrete security finding with a source anchor needs a verdict before PoC work, or when a vulnerability report, CVE, bug-bounty submission, or scanner alert needs pre-verification triage. Not for projecting batches of findings onto a graph: use project-findings-onto-graph.'
---

# Triage security finding

Triage exactly one security finding per invocation before deep verification or PoC work: run source-anchored triage (writing one local evidence packet + optional reversible graph annotations) when the finding binds to a working-tree `file:line`, or load `references/brocard-triage.md` for read-only chat triage of CVEs, bug-bounty reports, and unanchored alerts. Withhold reporter narrative, attribution, and claimed impact/severity from the triage brief and verdict.

## Cold triage pass and nine-step source-anchored packet

For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Emit `Blocked` (never `Promote` or `Deprioritize`) if `not run`.

1. Resolve single source anchor (`file`, `line range`, `function`): halt `Blocked` (`unresolvable-anchor` or `ambiguous-anchor` listing candidates) without guessing or widening, and never promote beyond source status.
2. Bound enclosing function/block (expanding only along explicit taint/call-chain references) and record exact code, signature, module, and same-file callers/callees.
3. Trace external input reachability (`reachable` path vs `internal-only`), touched trust boundaries (validation, authn/authz, serde, file/net I/O, privilege), and blast radius (`function | module | service | system`).
4. List specific human-judgment review targets (with exact questions) and analysis limitations (unread code, dynamic unknowns; `Needs manual review` / `incomplete-analysis` if interrupted post-binding, or `Blocked` / `insufficient-evidence`).
5. Emit the packet in exact order: `Verdict` (`Promote`, `Needs manual review`, `Deprioritize`, or `Blocked`), `Binding`, `Reachability`, `Boundaries`, `Blast radius`, `Review targets`, `Limitations`, and two-axis isolation (or `not run`).
