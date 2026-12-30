---
name: no-comments
description: 'Use when removing explanatory source comments and commented-out code by encoding intent in names, types, invariants, tests, or durable docs while preserving legal notices, tool directives, and public documentation contracts.'
---

# No comments

Eliminate comment crutches by moving load-bearing meaning into code, types, tests, or durable docs, then deleting removable comments. Local VCS-recoverable edits only (read-only proposal on audit/plan requests; leave generated files to their generators; ask before breaking out-of-scope public doc contracts).

1. Lexically inventory every comment in scope (distinguishing strings/regexes/templates/runtime `__doc__` introspection from disposable comments; flag unreadable or uncertain spans explicitly).
2. Preserve required legal/license notices, active compiler/linter/formatter/codegen directives, minimal `// SAFETY:` on `unsafe` blocks where `undocumented_unsafe_blocks` applies, required public rustdoc/module invariants lacking a type home, and load-bearing clause IDs or measured numbers.
3. Delete zero-information noise and dead commented-out code immediately with one-line reasons. Relocate real meaning first: encode intent in domain names, types, constants, and offensive invariants; move behavioral guarantees into tests and irreducible rationale into existing design docs; resolve in-scope TODOs or move obligations to existing task trackers. Verify relocated public API docs still resolve bidirectionally (exports <-> doc entries, links/anchors, and runnable examples).
4. Re-lex before and after: for comment-only claims, non-comment token streams must match identically; record deliberate renames/extractions separately and verify native builds/tests/docgens pass.
