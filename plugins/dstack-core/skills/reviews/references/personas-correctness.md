# Correctness lens

Run on every depth review. Verify changed code computes the right result across all valid inputs. Cite `path:line`; follow `personas-_contract.md`.

Hunt:
1. Off-by-one bounds, inverted predicates, operator/precedence/sign bugs.
2. Ignored `Result`/`Option`/errors, silent default coercions, swallowed exceptions, or catch-all recovery past a validated boundary masking broken invariants or corrupted state instead of failing fast.
3. Uninitialized reads, wrong state transitions, or stale synchronized state copies.
4. Boundary values: empty collections, zero, extrema, overflow/underflow, truncation.

Grade wrong output on ordinary inputs P0/P1; exotic-path wrong output P2. Defer deep race hunting to `adversarial`.
