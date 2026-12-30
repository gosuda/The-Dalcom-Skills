# Differential testing

Compare a pinned subject build against a trusted reference oracle across a frozen input corpus locally without modifying either implementation (differences are findings, never patches).

Inputs: `subject` (commit + build), `reference` (version + trust rationale), `corpus` (real inputs, or explicitly assembled from project tests/examples), and documented `known divergences`.
Default budget (user overrides win; never raise unilaterally; stop and emit `budget-spent` with counts + 1 sample per remaining cluster when exhausted): `500` corpus inputs (2x determinism pre-runs count toward this), `5` triaged clusters, `3` minimization attempts/cluster.

## 1. Pin builds, comparison contract, and frozen inventory

- Freshness & isolation: rebuild or verify commit-stamped build IDs, record source/fixture/executable digests and invoked binary paths, forbid self-comparison, isolate caches/outputs on a clean tree, and run third-party binaries only in an approved credential-free, network-denied resource-bounded sandbox.
- Contract & comparator self-test: pre-declare (1) compared surface (stdout, stderr/error class, exit code, files), (2) strictly meaning-free normalizations (paths, timestamps, unordered sets—never rules that mask defects), and (3) failure rules (crash/hang/one-sided rejection = difference; matching rejections counted in their own column; zero silent skips). Prove the comparator fires on a single-field-mutated pair and passes an identical pair before running the corpus.
- Frozen inventory: enumerate and hash `(corpus, relpath, config, observable, mode, platform)` keys upfront (rejecting empty/duplicate sets and separating stale-fixture agreement from live-reference agreement).

## 2. Corpus execution and reproducible-build guest protocol

Pre-run up to 20 inputs twice per side to isolate/normalize internal nondeterminism. Execute all frozen keys under matched cwd, options, locale, limits, and timeouts, saving raw outputs before normalization and sorting by key (skips/setup failures = coverage gaps, never agreement; regression claims compare each changed engine against its own baseline first and reconcile every key).

Reproducible builds across guests: verify contract accepts two guests (two VMs on one host cannot prove distinct physical hardware/toolchains/CI; report gaps), boot two offline credential-free, mount-free guests from a sealed hashed input image with fresh caches and recorded hostnames + distinct boot IDs, verify all target/child statuses and native/size checks plus both completion markers and real comparator exit `0`.

## Cluster and classify the differences

Group differing inputs by `(differing field, error class)`, splitting clusters wherever one shared root cause does not explain every member, and shrink one representative input per top cluster within budget.

Start a new read-only reviewer to classify the minimized differences. Send the artifact, rubric and sources only: the minimized inputs, paired observations, comparison contract, specification and documented exceptions. Strip author rationale, preferred causes and debate. Omit prior verdicts unless auditing that verdict. Never self-review. External sends need separate authorization.

Check the launch settings and inherited instructions. If dispatch fails, times out, returns nothing or shows unverified separation, bias or unknown influence, retry once with a new reviewer and the same neutral input. If the retry fails or no reviewer is available, record `not run`, preserve the paired observations and block classification and any dependent verdict. Never retry a disagreement or count unclassified differences as agreement.

Classes (require spec/doc citation to separate `Subject defect` from `Reference defect`, else `undecided` for user): `Subject defect`, `Reference defect`, `Known divergence`, `Unspecified behavior`, `Harness artifact`.

## Output

Report allowed vs spent budget, both build pins/digests, contract + comparator self-test, reconciled counts (`compared == identical_accepted + agreeing_rejections + differences`, plus separate unexecuted coverage-gap keys blocking clean verdicts), triaged cluster rows (`size, minimized input, paired outputs, class, cited evidence`), untriaged cluster samples, overall verdict (`no-difference-found`, `differences-found`, or `budget-spent`), and exact scope `"identical on N of M corpus inputs"` (never blanket parity).
