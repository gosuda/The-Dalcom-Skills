---
name: propose-issue
description: 'Use when the user asks to propose an issue, file or open a bug report, or turn a reported defect into a tracked issue. Not for fixing the defect, triaging existing issues, or reviewing PRs.'
disable-model-invocation: true
---

# Propose issue

Investigate a reported symptom in readable source, verify causal mechanism and tracker uniqueness, and file at most one GitHub issue after explicit human approval of the exact redacted payload. Fixing defects, triaging backlogs, and reviewing PRs stay out of scope.

## Procedure

1. Resolve target repository from explicit input or current checkout; preview target, public visibility consequence, and single-issue scope before any authenticated `gh` call, halting on ambiguity or unreadable source.
2. Locate behavior in files opened during this run, attaching opened-in-run `path:line` citations to every factual claim (keeping unlocated user observations explicitly attributed and unconfirmed).
3. Separate causal mechanism from symptom, bound affected callers/versions/configs from evidence, and reproduce (or record the one-line reason reproduction was impossible without guessing).
4. Search all states via `gh issue list --repo <target> --state all --search "<mechanism and symptom terms>"`: halt and return existing URL/number on any same-mechanism match, or halt with zero remote writes if search fails.
5. Draft a defect-led title (never a proposed fix) and body with exact ordered headings: `Summary`, `Reproduction`, `Evidence`, `Expected vs actual`, `Scope`.
6. Scan and redact secrets, credentials, and private identifiers. Preview target, title, redacted body, redaction list, and pass/fail across all six gates (`Citations`, `Defect`, `Mechanism`, `Duplicates`, `Title`, `Sources`); stop with zero remote writes if any gate fails or approval is withheld.
7. Write approved body to a temp file and run `gh issue create --repo <target> --title "<title>" --body-file <file>` once. On ambiguous output, search exact title/body before anything else (reporting single match, or halting blocked on 0/>1 matches without retrying). Return either `filed` (target + confirmed URL) or `aborted` (retained draft/duplicate + failed gate).
