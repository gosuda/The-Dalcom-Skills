---
name: mermaid-to-proverif
description: 'Use when a crypto Mermaid sequenceDiagram needs a ProVerif model for secrecy, authentication, replay, or forward-secrecy checks. Not for remote, credential, publish, deploy, or irreversible changes.'
disable-model-invocation: true
---

# Mermaid to ProVerif

Compile a cryptographic Mermaid `sequenceDiagram` (`>=2` named participants, `>=1` directed message) into a Dolev-Yao ProVerif `.pv` model without inventing unshown crypto semantics, run `proverif <output>.pv`, and emit `<output>.pv` + `<output>_report.txt`. Local uncommitted files only (delete `.pv` on structural/type/reachability/parse errors; retain `.pv` + report when ProVerif disproves a security query).

## AST mapping, reachability-first queries, and ProVerif validation

1. Parse participants and ordered `A->>B: label` messages, mapping recognized keywords strictly to Dolev-Yao types (`key`, `bitstring`), constructors (`encrypt -> enc`, `pk`, `sk`, `sign`, `hash`, `sharedkey`, `dh`), and destructors (`dec(enc(m, k), k) = m`, `getmsg(sign(m, sk(k)), pk(k)) = m`; halt and report any unsupported primitive). Use public `channel c` unless diagram annotations explicitly mark a channel authenticated/confidential (arrow style never implies privacy).
2. Prefix `<output>.pv` with `(* ASSUMPTIONS: ... *)` (zero upstream license headers). Emit `event(e_sent(A, m))` before `out(...)` and `event(e_received(B, m))` after `in(...)` in exact diagram order.
3. Require bound-variable reachability queries (`query b: bitstring, m: bitstring; event(e_received(b, m)).`, expecting `RESULT not event(...) is false`; never `_` wildcards) BEFORE requested security queries (default all 4):
   - `secrecy`: `free private_m: bitstring [private].`, `out(c, enc(private_m, session_key))`, `query attacker(private_m).`
   - `authentication`: `query a: bitstring, b: bitstring, m: bitstring; event(e_received(b, m)) ==> event(e_sent(a, m)).`
   - `replay`: `inj-event(e_received(b, m)) ==> inj-event(e_sent(a, m)).`
   - `forward_secrecy`: `(phase 1; out(c, sk_A); out(c, sk_B))` + `free fs_witness: bitstring [private].` + `query attacker(fs_witness).`
4. Run `proverif <output>.pv`: halt and roll back `.pv` on typecheck errors, participant count mismatches, unreachable precondition events (marking dependent security queries indeterminate, never proved), or crashes/timeouts (`verification_inconclusive`); otherwise write `<output>_report.txt` with typecheck, participant correspondence, reachability, query `RESULT`s, and assumptions.
