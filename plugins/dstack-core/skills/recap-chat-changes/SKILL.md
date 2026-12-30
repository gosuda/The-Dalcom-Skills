---
name: recap-chat-changes
description: 'Use when the user asks what changed since their last message and needs plain words plus action items they can decide from the reply alone. Not for restating one unclear explanation: use wait-what.'
---

# Recap what changed since the last message

Catch the user up in plain, jargon-free speech on what changed since their last message and present every user-owned decision so they can decide from your reply alone. Read-only turn: zero file writes, code edits, app launches, remote/paid image generation, or posts. Route single unclear-explanation restatements to `wait-what`.

## Procedure

1. Gather live state since the user's last turn (excluding subagent/system notifications as user turns), checking touched PRs, checks, and agents via read-only CLI/status tools (`unknown` if unavailable). Collect only real user-owned calls (product forks, approvals, irreversible acts, missing access—including still-open prior calls, never work you can finish yourself), recording link, user-visible impact, recommendation, supporting evidence, and risk per item.
2. Prepare inline visuals only where faster than prose (system flow, stack states, before/after, side-by-side options—never status lists or disconnected boxes, never repeating text facts): embed existing screenshots/videos (`No screenshot yet` if uncaptured) or `<=6`-box, `<=8`-word/box plain-text ASCII diagrams (or user-named local stdout SVG).
3. Reply structure: (a) 1 short sentence naming what waits on the user (or nothing), (b) pictures first + `<100` words on user-meaningful outcomes, (c) 1 spoken-style bullet per user ask (`done`/`running`/`failed`/`unchecked`, bugs fixed, `<=3` takeaway lines, plus 1 line on remaining self-doable work), and (d) complete self-contained action items (`~30` words each, grouped when sharing a call, riskiest first, with links, recommendation, impact, evidence, and risk or option gains/costs).
