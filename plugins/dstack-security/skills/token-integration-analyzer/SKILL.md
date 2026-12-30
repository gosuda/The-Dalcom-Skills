---
name: token-integration-analyzer
description: 'Use when a token implementation or integration needs standards, privilege, nonstandard-behavior, and defensive-integration analysis. Not for source or remote-system changes.'
disable-model-invocation: true
---

# Token integration analyzer

Audit ERC20 and/or ERC721 token implementations and protocol integrations strictly read-only against every applicable checklist item in `references/assessment-categories.md`, plus optional live RPC on-chain checks when both contract address and RPC URL are supplied. Mutate zero files, credentials, or chain state, and label statically indeterminate behaviors `unverified` rather than guessing (`no-token-code` halts cleanly if no token source exists).

## Tooling, weird-token checklist, optional RPC read, and report

1. Bind context (`implementation | integration | both`), chain (Ethereum, EVM, non-EVM), and standard (`ERC20 | ERC721 | both`).
2. Run Slither when installed (`slither-check-erc`, `slither --print human-summary`, `slither --print contract-summary` captured verbatim); if `slither-unavailable`, verify every ERC conformity item manually and document each manual check.
3. Evaluate `references/assessment-categories.md` (`pass | warning | fail` with `file:line`): general hygiene, composition/single-entry-point, owner privileges (upgrades, mint caps, pause, blacklist), ERC20 conformity + 24 weird-ERC20 patterns, integration defenses (`SafeERC20`, pre/post balance diffs, allowlists, wrappers, reentrancy), and ERC721 risks.
4. If both contract address and RPC URL were provided, query `name`, `symbol`, `decimals`, `totalSupply`, owner/admin, pause state, and holder concentration (omitting and noting `on-chain-unavailable` otherwise).
5. Emit `Executive summary`, `Per-category findings`, `Weird-token pattern table`, `On-chain analysis` (if run), `Integration safety`, and `CRITICAL..LOW` recommendations pairing each unsafe assumption with one concrete defensive fix.
