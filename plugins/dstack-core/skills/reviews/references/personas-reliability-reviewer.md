# Reliability lens

Run when the diff touches external I/O, RPCs, retries, queues, or failure recovery. Cite `path:line` (`personas-_contract.md`).

Hunt:
1. External calls (HTTP, DB, RPC, queue, filesystem) missing timeouts or typed boundary error propagation (P0/P1).
2. Unbounded or unjittered retries risking retry storms or cascading overload (P1).
3. Swallowed errors (`catch {}`, `.catch(() => {})`, log-and-drop) or silent fallback defaults hiding broken invariants or corruption (P1).
