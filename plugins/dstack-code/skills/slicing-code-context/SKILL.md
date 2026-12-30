---
name: slicing-code-context
description: 'Use when an exact symbol, path, entrypoint, or line range can bound a focused code question or patch proposal under a fixed source budget. Not for source changes or broad repository exploration.'
---

# Answering a focused code question from a bounded slice

Build one deterministic parser-backed source slice packet (`odin-slice-packet-v1`) under a fixed token budget (default `8192`), delegate the question or patch proposal to one isolated read-only worker with zero extra repo access, and validate every claim and citation against the packet. Strictly read-only (proposed edits are never applied; broad anchorless exploration is refused).

## 1. Anchor resolution, graph traversal, and fixed-point packet budget

Require canonical `root`, exact `anchor` (`FILE:START-END`, path fitting budget, qualified `symbol`, or `entrypoint`), non-empty `task`, valid `(mode, depth)` (`neighborhood: 1`, `upstream: 2..4`, `downstream: 2..4`, `path: 10..20` + required `peer`, `entrypoint: 10..20`), and positive `budget`. Resolve symbols/entrypoints only via a parser-backed index (`symbol_not_found`, `ambiguous_symbol` listing sorted candidates, or `analysis_unavailable`—never fake graph modes with grep or hand-picked files).

Walk parser-backed edges from hop-0 anchor (`neighborhood` 1-hop callers/callees/enclosing; `upstream`/`downstream` BFS; `path`/`entrypoint` shortest directed/reverse path), sorting deterministically and recording unresolved dynamic edges strictly in `uncertain_edges`. Serialize compact UTF-8 LF JSON (`schema`, `task`, `root`, `anchor`, `peer`, `mode`, `depth`, `budget`, `slices`, `uncertain_edges`, `omissions`) and add slices in order, iterating `used_estimated_tokens = ceil(serialized_UTF8_bytes / 4)` to a fixed point per candidate (`anchor_exceeds_budget` if hop 0 alone overflows; log budget-dropped slices in `omissions`, trimming trailing omissions to `additional candidates` if needed, and never truncating slice source). Verify live line bounds, exact line contents, and fixed-point token count before dispatch (`packet_invalid` / `stale_source` stops).

## 2. Isolated worker dispatch and citation validation

Pass only `task`, exact serialized packet bytes, and the worker JSON response schema (`status: complete|needs_context|cannot_answer`, `answer`, `evidence`, `proposed_edits`, `missing_context`, `uncertainties`). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

Reject malformed output (`worker_output_invalid`), verify every `evidence` and `proposed_edits` range lies strictly inside a packet slice, require `uncertain_edges`-dependent claims to appear as hypotheses in `uncertainties`, and independently re-read cited slices for every consequential conclusion. On `needs_context`, allow at most one replacement packet under the same aggregate budget incorporating valid exact `missing_context` symbols/ranges before stopping. Return packet, worker JSON, isolation status, and validation report.
