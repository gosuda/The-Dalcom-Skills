---
name: from-perspective
description: 'Use when an answer is wanted from one named seat only: breaking, business, career, codebase, human, impact, innovation, moat, rent-seeking, skeptic, or stability. Not for multi-lens synthesis: use prism. Not for rebuilding from primitives: use from-first-principles.'
---

# From perspective

Analyze a concrete subject strictly through one named seat in chat, excluding every other lens, cross-seat synthesis, and overall recommendation. Read-only: mutate zero files, VCS, credentials, or remotes.

## Seat binding and strict single-lens execution

Require both `subject` (halt and ask if missing; paraphrase and confirm target first for `skeptic`) and an exact `seat` from this closed set (halt and report invalid seat names without substituting):

| Seat | Exclusive analytical lens |
|---|---|
| `breaking` | Stakeholders, dependencies, accounting, compatibility, and atomic in-scope cutover vs out-of-scope consumer boundaries under destructive pressure (cost, removal, dependency failure, withdrawal). |
| `business` | Revenue/cost/margin/funding, paying customers/demand/churn, and market window/sequencing/deadlines. |
| `career` | Human trajectories, skill growth, role transitions, professional risk, and human capital. |
| `codebase` | What live code in a reachable working tree tolerates or punishes, cited from read files (halt with zero analysis if tree is unreachable). |
| `human` | Lived experience, attention cost, fatigue, trust erosion, friction, and keep-vs-abandon thresholds. |
| `impact` | Who and what actually moves vs apparent movement (labeling unverified effects as inference). |
| `innovation` | Technical originality, required talent/craft, and enabling/blocking cultural conditions. |
| `moat` | Switching costs, network effects, scale, data, brand, IP, compounding lock-in, and erosion risks. |
| `rent-seeking` | Value extraction without creation, rent accrual sites, and protective barriers. |
| `skeptic` | Load-bearing assumptions (`stated`, `unstated`, `unsupported`), strongest failure mode per assumption, conclusion/insufficiency call, and single strongest counterargument. |
| `stability` | Working-machine preservation, regression exposure on proven paths, removed working behavior, added fragility, and lost recovery. |

State explicitly if the seat has nothing independent to say or where evidence is thin. Strip any sentence argued from another seat (pointing to another relevant seat at most once in a trailing one-liner as a separate run).
