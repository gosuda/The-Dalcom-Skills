---
name: goal-prompt-drafting
description: 'Use when asked to draft copy-ready /goal objectives for long-running agents. Not for source or remote-system changes.'
---

# Goal prompt drafting

Compile a loose request into one single-line copy-ready `/goal <objective>` terminating contract (`<=4,000` chars) in chat, joining conditions strictly with `AND` (never `OR`). Read-only: mutate zero files, VCS, credentials, or remotes, and push every ungrounded detail to a `Missing:` list instead of inventing thresholds or commands.

## 1. Contract anatomy and closing easy-outs

Ground every element in the prompt, session, or repo:
- Observable end state (true/false state, never an activity verb), files/logs/plans to read first, exact verification command + required exit/output printed in transcript, invariants (always including `do not weaken, skip, or edit the checks themselves`), and a stop/blocked bound (`if blocked, stop and report the blocker` or `or stop after N turns`, noting turn counters reset across session resume).
- Close lazy-model easy-outs by pairing checks instead of bloating non-goals: pair zero-residue deletion/absence checks (`rg ...` empty, with no forwarding alias or compatibility shim) with consumer-seam feature-working checks because silent fallbacks or mock echoes can make tests exit 0, run full suites rather than narrowed subsets, forbid gate-gaming/test-skipping, and require transcript output.
- Security research goals: collapse to triggering and validating one high-severity vulnerability under a referenced threat-model file with demonstrated preconditions, neutral `"trigger and validate"` phrasing, human review stop after one finding, and second-pass validation by a fresh agent.

## 2. Normalize and emit

Collapse whitespace to one line, strip inner `/goal`, quotes, and fences, warn if no stop bound exists, and reference `GOAL.md` + `Missing:` items rather than truncating if `>4,000` characters. Emit solely one fenced `text` block (plus `Missing:` bullet lines only when gaps exist):

```text
/goal <single normalized objective>
```
