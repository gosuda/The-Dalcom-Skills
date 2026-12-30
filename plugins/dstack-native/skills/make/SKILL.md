---
name: make
description: 'Use when writing or debugging Makefiles, understanding pattern rules and automatic dependency generation, managing CFLAGS/LDFLAGS, or diagnosing incremental build, phony targets, or recursive make.'
---

# GNU Make

Author and debug incremental, parallel-safe (`make -j"$(nproc)" -O`) C/C++ `Makefile` and `*.mk` fragments (grounded against GNU Make 4.4.1; consult `references/cheatsheet.md` for built-in variables/functions). Local `Makefile`/`*.mk` and build-dir writes only (`make clean` + VCS rollback).

## Non-recursive, dependency-tracked Makefile rules

- Use literal recipe tabs, immediate `:=` assignment by default (`=` only for intentional deferred expansion; `--warn-undefined-variables` to catch typos), `.PHONY: all clean install`, order-only directory prerequisites (`build/%.o: src/%.c | build`), and automatic variables (`$@`, `$<`, `$^`, `$*`, `$(@D)`).
- Header dependency tracking: compile with `DEPFLAGS = -MMD -MP` (`-MF $(@:.o=.d)`) and `-include $(OBJS:.o=.d)` so header edits rebuild exact dependents and deleted headers never break Make.
- Variants, staging, and flat includes: toggle `BUILD ?= release` (`-O2 -DNDEBUG` vs `debug` `-g -Og -DDEBUG`) and `Q := $(if $(V),,@)`; stage installs via `$(DESTDIR)$(PREFIX)/bin` with `install -d` / `install -m 0755`; `include lib/module.mk` into one top-level DAG instead of recursive `$(MAKE) -C`, and fix `-j` races by declaring missing generated-header/order prerequisites rather than forcing `-j1`.

Verify incremental build (`make` twice -> second run reports nothing to do, header touch rebuilds dependents, `make clean` clears outputs, `make -j` passes) and return the `Makefile` or root-cause diagnosis.
