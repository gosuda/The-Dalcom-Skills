# Chaos testing

Falsify steady-state resilience claims by injecting one bounded fault at a time into an isolated disposable environment started by this run or explicitly designated disposable by the user (non-disposable/shared/production targets halt `blocked`; product code and deploy configs remain untouched).

## 1. Prerequisites, budget, and pre-registered hypothesis

Inputs: (1) isolated disposable running system + deps, (2) user-facing steady-state throughput/completion metric (never raw CPU/memory), and (3) pre-existing fault mechanism (signals, container runtime, `tc`/proxy; never install tools unasked -> `blocked`).

Default budget (user overrides win; never raise unilaterally; remove all faults and report `budget-spent` when exhausted): `3` experiments (confirmation reruns count as 1 experiment), `60s` max fault duration (arm automatic deadline removal BEFORE injecting), `120s` max recovery wait, `1` confirmation rerun per recovered `broke-tolerance` finding.

Record `>=10` baseline steady-state samples, pre-register `(tolerance, max_recovery_time <= 120s)` per fault, and prove every fault-removal command on a harmless target before writing its injection command.

## 2. Fault families and isolated `ENOSPC` staged-write protocol

Prioritize likely high-impact faults across `Process` (kill/SIGSTOP mid-request), `Dependency` (DB/cache/queue stop/refuse), `Network` (latency/loss/partition), `Resource` (disk/fd/memory/pool exhaustion inside container/VM quota only), and `Time` (clock skew/cert expiry).

Isolated `ENOSPC` durability protocol (offline unprivileged container/guest, read-only root/inputs, separate private runtime/old-store mounts, bounded private `tmpfs` on destination or scratch parent):
1. Verify mount types/page sizes, run non-empty fixture baseline, and record pre-fault SHA-256 + length-delimited per-family row counts/metadata/stale keys.
2. Write/fsync non-sparse filler leaving room for 1 staged copy (or early table only on multi-family rebuilds).
3. Trigger real `ENOSPC` (confirming exhaustion if masked): require reported error, zero false-success/partial publication, clean scratch removal, and byte/row-digest preservation of existing store (plus concurrent complete-replacement survival and a negative preservation control).
4. Delete filler only, retry, and verify clean replacement digests, stale-key removal, and metadata before disposing private mounts.

## 3. Serial execution and output

Per experiment: (1) confirm healthy baseline -> (2) inject under auto-removal deadline -> (3) monitor (abort + remove immediately if blast radius escapes scope) -> (4) remove fault & confirm -> (5) time recovery -> (6) record `held`, `degraded-within-tolerance`, `broke-tolerance` (spends 1 confirmation rerun if recovered; second breach confirms; passing rerun leaves breach `unconfirmed`, never `held`), or `did-not-recover` (ends run immediately; restart disposable target if a fault refuses removal).

Return allowed vs spent budget, baseline range, per-experiment `(fault, hypothesis, during/after signal, verdict, removal proof)`, 1-sentence weakness findings, unrun experiments, and overall verdict (`held`, `weaknesses-found`, `did-not-recover`, `budget-spent`, or `blocked`).
