---
name: explore
description: 'Use when asked to explore the codebase to map structure, symbols, and dependencies. Not for a single file under 50 LOC: read it directly.'
---

# Explore the codebase

Read-only codebase orientation and bounded Q&A. Zero file, git, config, or remote mutations (if a mutating command is requested or attempted, stop and report). Skip this skill and read directly for single files under 50 LOC. If task text is missing, ask in one line and stop.

## Modes and scouting

State in-scope files, directories, and concerns first.
- Compact Q&A mode: for one bounded question, skip the 8-section report (stating why) and answer directly with `code` / `docs` / `inference` labels, `file:line` or official-doc URL citations, explicit contradictions, and caveats.
- Full orientation mode: dispatch one read-only Explore subagent per independent concern on multi-file scopes (never re-entering router/orchestrator skills; use narrow structural/`git grep` searches, line-range reads, and internal-only codebase packing above 50 files). Emit 8 sections in order (omitting inapplicable ones with a stated reason): task understanding, architecture context, pattern context, tooling context, dependency map, critical files summary, constraints and considerations, recommended next steps.
- Linux kernel checkouts: read instructions, `Makefile` version tuple, `git rev-parse` / `--is-shallow-repository`, `O=` / `KBUILD_OUTPUT` `.config`, `MAINTAINERS` + `scripts/get_maintainer.pl` (never inferring inactivity from shallow logs or unshallowing without approval), `init/main.c`, `*_initcall()` / `SYSCALL_DEFINEn()`, `include/uapi/` ABI boundaries, and `Documentation/process/coding-assistants.rst` (never adding `Signed-off-by`). List commands read-only for orientation; run authorized builds/KUnit/`checkpatch.pl` only into private scratch `O=`/`kunit_out` directories without overwriting source configs.
