---
name: capstone
description: 'Use when the learner is ready to apply cleared concepts in a real project. Not for exercises or quizzes.'
disable-model-invocation: true
---

# Capstone

Size one real project around concepts the learner has already cleared, write the brief to workspace-root `capstone-<slug>.md` (`<slug>` from project name), and judge returned work item by item against that brief. Teach no new material, mutate no progress records, and perform no remote actions. Deleting `capstone-<slug>.md` rolls back the run.

## 1. Validate inputs at the boundary

- Collect cleared concepts from `./learning-records/`, completed lesson records, or the learner directly. A concept is cleared only when demonstrated independently with zero hints. If no records exist, ask once what the learner can build unaided; if empty or unusable, stop and write nothing.
- Take the target domain or goal from the argument or ask once.
- Fail fast on scope bounds before writing:
  - Allow only cleared concepts plus at most one unfamiliar concept (`>=2` unfamiliar concepts is a tutorial: stop and propose a smaller project or exercise).
  - Require a runnable, readable, or usable deliverable (anything smaller is an exercise: stop without writing a brief).

## 2. Write the brief and stop

Order milestones so every milestone leaves working state. Write `capstone-<slug>.md` per `references/BRIEF-FORMAT.md` with exercised concepts, ordered milestones, and an externally verifiable done test ("Understand X" is invalid). If any bound fails after writing, delete the brief immediately. Hand back the brief path and done test, then end the turn.

## 3. Judge returned work

When the learner returns with finished work, verify the done test, milestones, and concepts item by item with one verdict each. Never substitute an overall impression or soften failures: if the artifact cannot be run, read, or used, fail the affected items directly. If review halts partway, report only the verified per-item verdicts. List unverified or failed concepts as `not cleared` practice items without writing progress files.
