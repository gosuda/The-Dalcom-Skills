# DStack Security

DStack workflows for security review, vulnerability triage, and defensive implementation.

17 skills, category Security. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-security@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-security@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-security@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-security --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-security --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-security@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-security/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-security:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-security:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| blockchain-vulnerability-scanner | Use when an Algorand, Cairo, Cosmos SDK, Solana, Substrate, or TON codebase needs vulnerability scanning with reachability-backed findings. |
| c-security-review | Use when the user requests a userspace C or C++ security review with a threat model and severity filter and wants validated findings. |
| codeql-security-analysis | Use when building or reusing a CodeQL database, running CodeQL security analysis, or modeling project-specific sources and sinks. |
| function-audit-context-analyzer | Use when asked for audit-context analysis of one function, or to build audit context across codebase before vulnerability hunting. |
| fuzzing | Use when planning an end-to-end fuzzing program, running or triaging libFuzzer or AFL++ campaigns, generating coverage dictionaries, or bypassing checksums and validation gates blocking fuzzing coverage. |
| mermaid-to-proverif | Use when a crypto Mermaid sequenceDiagram needs a ProVerif model for secrecy, authentication, replay, or forward-secrecy checks. |
| project-findings-onto-graph | Use when graph-backed security analysis is needed: project SARIF or reviewer findings onto a program graph; build or query a multi-language graph; summarize Trailmark structure; map smart-contract entry points; compare two refs or snapshots; or hunt confirmed vulnerability variants with pattern or graph seeding. |
| security-finding-verification | Use when a named security allegation needs a true-positive or false-positive verdict. |
| security-model | Use when creating, reviewing, resolving, or staleness-checking repository SECURITY_MODEL.md files for security review scope, trust boundaries, invariants, and exclusions. |
| smart-contract-guidelines-advisor | Use when a smart-contract project needs architecture, testing, or a maturity scorecard. |
| smart-contract-secure-workflow | Use when smart-contract source needs a combined property, test, manual-review, fuzzing, and deployment-readiness pass before check-in or deployment. |
| supply-chain-risk-auditor | Use when assessing npm, PyPI, or Go dependency supply-chain risk, with lockfile-absent paths marked unassessable. |
| token-integration-analyzer | Use when a token implementation or integration needs standards, privilege, nonstandard-behavior, and defensive-integration analysis. |
| triage-security-finding | Use when one concrete security finding with a source anchor needs a verdict before PoC work, or when a vulnerability report, CVE, bug-bounty submission, or scanner alert needs pre-verification triage. |
| vector-forge | Use when crypto implementations and a vector harness need mutation-driven cross-implementation test vector expansion. |
| yara-rule-authoring | Use when writing, reviewing, optimizing, validating, or migrating YARA or YARA-X malware-detection rules, including CRX or DEX rules. |
| zeroize-audit | Use when auditing C, C++, or Rust secret-handling code to verify zeroization survives compiler optimization. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
