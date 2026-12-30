---
name: c-security-review
description: 'Use when the user requests a userspace C or C++ security review with a threat model and severity filter and wants validated findings. Not for kernel or bare-metal code.'
disable-model-invocation: true
---

# C security review

Execute a full-coverage userspace C/C++ security audit without modifying the target tree, writing only `.c-review-results/<iso-timestamp>/{units,ledger,findings}.json`, `REPORT.md`, and `REPORT.sarif` (SARIF 2.1.0; delete run dir to roll back; clear stale files upfront; halt immediately on kernel, bare-metal/no-libc, managed-language, or empty-C/C++ targets).

## 1. Parameters, 150-line unit partition, and 10-question ledger

Resolve all three required parameters before scanning (inferring from prompt text, asking once for missing ones, never silently defaulting): `Threat model` (`REMOTE | LOCAL_UNPRIVILEGED | BOTH`), `Worker model` (name or `inherit`), and `Severity filter` (`all | medium | high`), plus optional `scope` (`.`) and `context roots` (`.`, noting reduced reachability confidence if narrowed).
1. Collect every `.c/.cc/.cpp/.cxx/.h/.hh/.hpp/.hxx` file in scope, partition every line into disjoint units (1 function/unit, splitting `>150`-line functions on statement boundaries, plus 1 file-level unit), count per-question candidate sites, and assign contiguous `~1500`-line slices across `4..14` passes in `units.json`.
2. In each pass, inspect callers/types/cold error paths across context roots and record one `ledger.json` row (`clean | finding | needs-human | not-applicable` [valid only on 0 sites], all read line numbers, evidence; `finding` never closes a unit early; cross-pass bugs become 1-line pointers promoted if unfiled within 12 lines) across all 10 questions: `Bounds`, `Integer` (width/sign/unsigned-underflow wrap), `Alloc lifetime`, `Sizeof arithmetic`, `Nul termination`, `Return values`, `Caller contract`, `Banned API` (requires reachable data flow), `Initialisation`, and `Macro contract`.
3. Sweep every zero-finding threat-model bug class repo-wide (`(sweep)` rows or `not-searched`), diff `ledger.json` vs `units.json` (`checks satisfied / checks required`, disclosing any uncovered pair as unverified), merge identical `(file, line, class)` or `<=5`-line same-sink duplicates, and write `findings.json` (verbatim code, broken invariant, attacker control, source-to-sink flow, reachability, checked mitigations, threat-model severity `CRITICAL..LOW`).

## 2. Cold finding validation and dual-report emission

Validate every finding before writing reports so verdicts (`confirmed`, `refuted` with disproof `file:line` removed from reported set, or `needs-context` without softening refutations) and `validation_ran` land in `findings.json`: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. If `not run`, set `validation_ran: false` and disclose unvalidated status in `REPORT.md`.

Generate matching `REPORT.md` and `REPORT.sarif` from `reported` entries in `findings.json` (even on 0 findings, logging `unreadable_files`), and return `REPORT.md` with validation isolation, refutation count, and exact coverage metrics.
