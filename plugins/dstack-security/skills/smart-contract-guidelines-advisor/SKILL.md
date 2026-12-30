---
name: smart-contract-guidelines-advisor
description: 'Use when a smart-contract project needs architecture, testing, or a maturity scorecard. Use `guidelines` or `maturity` mode. Not for audits.'
---

# Smart contract guidelines advisor

Assess a smart-contract codebase strictly read-only (Solidity/EVM, Rust/Solana, Cairo/StarkNet, TON, Algorand, Cosmos, Substrate) in `guidelines` mode (12-area architecture/implementation review + `CRITICAL..LOW` fixes) or `maturity` mode (9-category `WEAK=1..STRONG=4` scorecard + arithmetic mean + roadmap). Frame output strictly as development guidance, never as a formal vulnerability audit or exploit proof; ask the human for off-chain monitoring/IR/governance facts and mark unanswered items `evidence-unavailable` (excluded from the numeric mean, never guessed or scored `WEAK`).

## Project map, 12 guidelines areas, and 9 maturity categories

1. Map contract/module files, platform/compiler versions, docs, tests, manifests, and proxy/upgrade patterns first (noting uninstalled tools like Slither/Echidna and performing manual analysis without skipping areas; marking unexamined slices of huge repos `not assessed`).
2. `guidelines` mode covers all 12 areas (explicitly justifying non-applicable skips): (1) project map, (2) plain-English docs/NatSpec/diagram gaps, (3) on-chain vs verified off-chain computation + gas tradeoffs, (4) migration vs upgradeability/init scripts, (5) delegatecall proxy storage layout, inheritance order, init front-running, shadowing, direct-impl locks, immutables, existence checks (`slither-check-upgradeability` or manual), (6) single-responsibility function composition, (7) inheritance depth/diamond simplification, (8) indexed critical events, (9) common pitfalls (reentrancy, overflow, authz, MEV/oracles, timestamps, uninit vars, delegatecall), (10) dependency hygiene vs custom reimplementations, (11) unit/fuzz/formal/mutation/CI testing gaps, and (12) `file:line`-cited `CRITICAL..LOW` recommendations.
3. `maturity` mode rates 9 categories (`any Weak -> WEAK`, `unmet Moderate -> MODERATE`, `all Moderate + partial Satisfactory -> SATISFACTORY`, `all Satisfactory + exceptional -> STRONG`, else `evidence-unavailable`): `1. Arithmetic`, `2. Auditing` (events + off-chain monitoring/IR), `3. Authentication and access controls` (EOA vs multisig/DAO, least privilege, 2-step ops), `4. Complexity management`, `5. Decentralization` (timelocks, user exit/opt-out, fund control), `6. Documentation`, `7. Transaction ordering risks` (MEV/slippage/oracles), `8. Low-level manipulation` (justified assembly/unsafe + reference differential fuzzing), and `9. Testing and verification`.

Verify every rating/fix cites `file:line` or an unanswered human question and return the mode-ordered report.
