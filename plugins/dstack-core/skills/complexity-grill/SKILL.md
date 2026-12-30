---
name: complexity-grill
description: 'Use when a user wants to identify the true sources of complexity qualitatively before counting metrics. Not for source or remote mutation.'
---

# Complexity grill

Name what makes a region of code hard to live with before anyone reaches for a number. The output is a ranked qualitative report of where the complexity lives and what effort each source forces. Metrics may confirm the ranking afterward; they never set it.

## Stay read-only

Read the named code region or design surface and nothing else. No file, VCS, credential, paid, published, deployed, or remote mutation.

## Name what hurts before counting anything

Enumerate candidate complexity sources qualitatively. For each, state where it lives and what effort it forces: coupling that blocks independent change, hidden state that must be tracked by hand, leaky abstractions, special-case proliferation, accidental concurrency, premature generality, or indirection that exceeds the complexity it hides.

The user may weight the pass toward any one of these concerns. No metric input is accepted before the qualitative ranking is settled.

## Rank by pain, roots above symptoms

Rank candidates by the real cognitive or maintenance effort they force, not by any numeric metric. Break ties by root cause: a source that produces other sources ranks above a symptom it creates.

Only after the ranking is settled, optionally attach a metric to confirm a ranked source. If no metric is available, the ranking stands on its qualitative evidence alone.

## Stop conditions
- Metrics-first: if a numeric metric is introduced before the ranking is settled, discard it, return to the ranking, and re-rank qualitatively.
- Symptom-as-root: if a ranked source is itself produced by a deeper source, demote it, promote the deeper source, and re-rank.
- Unbounded scope: if the region cannot be read in one pass, narrow to a named sub-region and state the narrowing. Never widen scope to force a result.
- Boundary breach: if any edit or mutation is attempted, stop and report the read-only breach. No partial mutation is retained.

## Output
A ranked complexity-source report: ordered root causes, each naming its location, the effort it forces, and whether a deeper source produces it. Any metric appears only as a confirmation footnote after the ranking.
