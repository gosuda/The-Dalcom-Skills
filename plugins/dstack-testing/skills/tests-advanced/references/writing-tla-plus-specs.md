# Writing TLA+ specs

Model-check distributed protocols, concurrent algorithms, and state designs locally (`.tla`, `.cfg`, `.qnt`, `.als`, TLC `states/`, Apalache `_apalache-out/`; zero remote writes) so every named safety invariant and temporal property either passes under a recorded bound or maps a counterexample trace to a classified defect.

## 1. Grounded engines (never auto-download; respect operator license/install authority)

- TLC (`tla2tools.jar` v1.8.0, Java 11+, CLI or `tlaplus.vscode-ide`; TLA+ Toolbox GUI is unmaintained): explicit-state safety + liveness on small finite instances.
- Apalache (v0.63.0, JVM): symbolic SMT checking for large state spaces/unbounded constants (safety + bounded `--temporal`; ignores `.cfg` `PROPERTY`/`SYMMETRY`/`VIEW`/`CONSTRAINT`).
- Alloy (v6.2.0 `.jar`, JVM): relational/structural invariants + Alloy 6 temporal operators (`always`, `eventually`, `after`, `before`, `until`, `releases`); bounded checks (`for M .. N steps`, default 10) use embedded Pardinus SAT/SMT, while unbounded `for 1.. steps` uses `PATH` NuSMV 2.7.1 or nuXmv 2.2.0 (2026-06-04).
- Quint (0.35.0): surface syntax compiling to Apalache (default), TLC (`--backend=tlc`), or Veil (`--backend=veil`, requires install approval as first use downloads/builds Veil; WSL on Windows).
- TLAPS (`tlapm` 1.5.0 stable, 2022-10-04; 1.6.0-pre pre-release): theorem prover outside this workflow; hand off if deductive proof is required.

## 2. Mandatory module split and budget (plan before writing spec text)

Split each component into its own module (`<=6` state vars, `<=8` actions, `<=3` scaling constants) plus an abstract interface module. Verify each detailed module alone, verify refinement (`Abs == INSTANCE AbstractQueue WITH count <- Len(queue)` with `Abs!Spec` in `PROPERTIES`), then verify composition over abstract modules only (writing composed `Next`, `UNCHANGED`, and fairness explicitly). Check liveness on minimal instances and safety on larger ones.

Default per-module budget (user overrides win; never raise unilaterally): `1,000,000` estimated state product (calculate before first TLC run; cut constants/domains if exceeded), `10,000,000` TLC distinct states/run, `5m` wall timeout (`timeout -k 10 300`), `10` steps (`--length` / Alloy steps), `4 GB` heap (`-Xmx4g`), `20` checker runs/module. `SYMMETRY` applies to safety only (hides liveness bugs); `VIEW` requires merged states to agree on all predicates and successors; `CONSTRAINT` bounds must be recorded beside verdicts. Grow from simulation -> smallest exhaustive -> +1 constant until projected growth exceeds budget. Budget-stopped runs are `incomplete` (split, abstract, or shrink; never weaken properties).

## 3. Spec skeleton and Apalache/TLC portability rules

Declare `CONSTANTS`, `VARIABLES`, `Init`, per-action guard-and-primed-assignment operators, `Next`, `Spec == Init /\ [][Next]_vars`, safety invariants (`TypeOK`, semantic names like `NoDoubleSpend`), and liveness properties under `WF_vars(A)` / `SF_vars(A)` (stuttering falsifies liveness without fairness).
- Use `EXTENDS Apalache` and `x' := e` (erases to `=` in TLC; raw `=` inside implications under-constrains primes). Annotate variable/constant declarations (`\* @type: T;` with `Bool`, `Int`, `Str`, `Set(T)`, `Seq(T)`, `<<T1, T2>>`, `T1 -> T2`, `{ f: T }`; wrap PlusCal outputs via `INSTANCE`) until `apalache-mc typecheck Spec.tla` prints `Type checker [OK]`.
- Branch actions via `(c /\ a) \/ (~c /\ b)`, never in-action `IF`.
- Bound all quantifiers (`\A i \in S: P(i)`, `\E v \in S: x' := v`); avoid `CHOOSE` and `Guess` (TLC collapses `Guess` to one `CHOOSE` value).
- Replace recursion with `ApaFoldSet`/`ApaFoldSeqLeft`, use constant range bounds `{x \in Nmin..Nmax: a <= x /\ x <= b}`, and never write `Any`, `\cdot`, or parameterized `INSTANCE`.

## 4. Execution, exit codes, and trace classification

- TLC: `timeout -k 10 300 java -Xmx4g -jar tla2tools.jar -config Spec.cfg -workers auto Spec.tla` (pre-probe `-simulate num=1000` or `-dfid N`; pass `-deadlock` only when termination is valid; `-difftrace` and `-dumpTrace json trace.json` aid debugging). Exits: `0` pass, `11` deadlock, `12` invariant violation, `13` temporal violation, `150` parse error, `151` config error, `152` state overflow.
- Apalache: `apalache-mc check --inv=NoDoubleSpend --cinit=ConstInit --length=10 Spec.tla` (`--smt-solver=cvc5` if Z3 stalls; `--max-error=N`; inductive proof = `--init=IndInv --inv=IndInv --length=0` + `--init=IndInv --next=Next --inv=IndInv --length=1`).
- Quint: `quint typecheck spec.qnt` -> `quint run spec.qnt --invariant=NoDoubleSpend --max-steps=20 --max-samples=10000` -> `quint verify spec.qnt --invariant=NoDoubleSpend [--max-steps=10 | --backend=tlc | --backend=veil]` (`--out-itf` exports traces).

Walk counterexamples backward from the violated final state to the weak action guard, classifying each as `spec bug`, `property bug`, or `design defect` (handing only design defects to the design owner; stuttering liveness loops either lack fairness or expose missing fair progress). Return spec/config files, module split + abstractions, budget ledger (estimates, states/steps, wall times), per-property `(engine, version, config, bound, verdict)`, and classified traces/fixes.
