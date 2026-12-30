---
name: handoff
description: 'Use when work reaches a session boundary or the user asks to hand off, delegate, or get a clipboard-ready prompt. Mode brief packages continuity; mode prompt builds the delegation prompt.'
---

# Session continuity and handoff

Maintain live `.handoff/continuity/` state during work and package explicit handoffs on request (`brief` <=6,144-byte snapshot or `prompt` path-free delegation) without launching the receiver. Load `references/resume.md` to decide resume vs fresh start.

## 1. Live continuity (`notes.md`, `graph.md`, `death-point.md`)

Prove `.handoff/` is git-ignored before writing (adding repo-local exclusion if needed) and never stage it. On fresh start, flush minimal `death-point.md` (`active`, goal, repo ID, session handle, timestamp, next action) first, then write `notes.md` and `graph.md` (task/decision/blocker DAG). On valid resume (`references/resume.md`), append a timestamped resumption entry without rewriting prior rationale; preserve and report `corrupt`/`stale`/`incomplete`/`completed`/`wrong project` sets before starting fresh. Flush all three files on every decision, state/blocker shift, phase boundary, or exit (`interrupted` vs `completed`).

## 2. Packaging on explicit request

Bind exact source handle (or live state), enforce exclude lists on canonical project identity and candidate paths, and require stable locators (permalink/URI/`file:line`, marking missing ones unresolved; ask for task if absent).
- `brief`: print source receipt (generation date, drift/staleness warning, `>7`-day/policy-withheld notice, harness, project ID, handle, source timestamp/age), then write one `<=6,144`-byte noise-filtered UTF-8 brief (source receipt, goal/scope, active files, DAG, decisions, evidence, next action, and `>=25%` reserved for `Where it stopped` using `[cut for handoff budget]` if truncated) to destination path, `.handoff/handoffs/`, or stdout, closing with `Continue from this compact context; do not re-derive completed work.`
- `prompt`: draft a review-first delegation prompt using portable anchors only (repo slug, modules, issue/PR URLs, branches, public symbols, commands, config keys, exact errors—rewriting or dropping all filesystem paths unless requested, and marking unchecked claims unverified). Require the receiver to verify live repo/PR/CI state and challenge premises before editing, ban unasked push/merge/close/label/comment writes, copy via temp file/pipe (`pbcopy`/`wl-copy`/`xclip`/`clip.exe`, printing only if unavailable), and confirm tersely with the task title.
