---
name: wayfinder
description: 'Use when a greenfield project or large feature build will not fit in a single agent session and the route must be charted as decision tickets first. Not for a complete implementation plan (use plans), implementation, remote credential changes, or work that fits in one session.'
---

# Wayfinder

Chart multi-session greenfield projects or large builds into a dependency-wired map of decision tickets before anyone implements (`Notes` may explicitly opt in execution; otherwise stop and hand off once all decisions resolve). Never handles single-session tasks (take the no-fog early exit) or modifies credentials.

## Storage authority and modes

Default storage is local `.outline/wayfinder/` (`map.md` + `tickets/<id>.md` parsed/written with a real safe YAML parser, never regex). Remote tracker mode requires loading `references/routine-writes.md`: routine resolution replies on existing tickets proceed with read-back, while every remote issue creation, claim/assignment, or closure requires separate explicit human approval naming the exact target/assignee (declined remote writes keep local equivalents; external assessments require approval). Always refer to tickets by wrapped title links, never bare IDs/numbers.

- Charting (no existing map/`map-exists` check clean): (1) interview one single-select directional question at a time to pin concrete `Destination` (`no-destination` stops; single-session scope exits early), (2) breadth-first map sharp open questions as candidate tickets (`research | prototype | grilling | task`) and unsharp unknowns as `Not yet specified` fog (never pre-slicing fog), (3) settle local vs remote storage and obtain per-issue remote creation approval, (4) write `map.md` / `wayfinder:map` issue (`Destination`, `Notes`, `Decisions so far`, `Not yet specified`, `Out of scope`) and child tickets (`type`, `claimed_by: null`, `status: open`, `Question`, `Blocked by`) wiring blocking edges in pass 2, and (5) fan out read-only workers on `research` tickets so the parent verifies, links, and reads back evidence before ending initial charting.
- Working through an existing map: query open tickets dynamically, claim the named or first unblocked/unclaimed frontier ticket (with approved verified remote assignment in remote mode), resolve (`research` primary sources, `prototype` cheap linked sketch, `grilling` batched interviews + term notes, `task` decision-unblocking prerequisite only), post verified resolution + read back, close ticket (`status: closed` / approved remote close) appending 1-line gist to `Decisions so far`, graduate newly sharp fog into tickets (moving dead items to `Out of scope`), and continue until frontier empties, session fills, or a blocker holds.
