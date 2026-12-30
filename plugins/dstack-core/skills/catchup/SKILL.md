---
name: catchup
description: 'Use when the human returns after a gap, cannot follow the project, asks what happened, wants to recover prior session work and current status before resuming, or wants a visual HTML recap page. Not for onboarding: use onboard. Not for handoff: use handoff.'
---

# Catchup

Rebuild a stale project mental model or recover prior session state against the live tree. Not for onboarding (`onboard`) or outgoing handoffs (`handoff`).

## Modes

1. `Briefing` (default, read-only): anchor on the user's last touch in the active workspace (or state the fallback commit assumption) and inspect only post-touch live state (git log/diffs, file mtimes, plan/task docs, mtime-ordered matching chats, and parallel tracker/doc sweeps when a target is named; report unreadable sources honestly). Deliver one screen in decision order: `Needs you` (self-contained human calls), `Changed while you were away` (outcomes traced to paths/commits), and `New words` (coined/repurposed terms with locations, also glossed inline on first use), ending with drill-down offers.
2. `Session recovery` (read-only): locate and parse the named session transcript/state file (`session-not-found`, `transcript-parse-failure`, or `no-recoverable-state` stops cleanly), extract work records narrowed by optional scope hint, and verify every file, branch, PR, and ticket against live git/CLI state (reading full transcripts when tool/error history matters and sanitizing private data). Return <=5-bullet capsule, `session_id`, tagged `records` (`completed`, `in-progress`, `blocked`, `diverged` + live thread state), <=5 recurring `problems`, one actionable unblocked `next_move`, and `divergences`.
3. `Visual`: verify readable non-empty project root, detect `git`/`hg` branch, gather all 8 sections (project/branch, configs, entry points, 1-level modules, dependencies, tests, docs, build/CI; `not detected` when empty), write one self-contained inline-CSS HTML file to `<project-root>/diagrams/project-recap.html`, and open it (reporting write or viewer errors honestly).
