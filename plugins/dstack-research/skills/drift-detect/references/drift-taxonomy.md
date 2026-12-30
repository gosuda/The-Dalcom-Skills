# Drift taxonomy

Classification, scoring, fuzzy matching, and report specification for `drift-detect`.

## 1. Drift and gap classes

- Drift types: `Plan` (overdue milestone, `<30%` checkboxes after 90d, checked phase missing code -> `high`), `Documentation` (absent README feature, dead symbol import, API mismatch, zero coupling -> `high`), `Issue` (shipped open issue, stale high-prio, dupes, draft PR `>30d` -> `medium/high`), `Scope` (backlog outgrowing code, undocumented surface -> `medium`), `Release` (overdue milestone, open critical/sec bug, missing critical CI/tests -> `critical/high`), `Architecture` (no-op wrapper, orphan export, layer bypass -> `medium/high`), `Ownership` (high bug churn + inactive owner + stale PRs -> `high`).
- Gap types: `Implementation` (promised feature has zero code -> `high`/`critical`), `Partial implementation` (`medium/high`), `Test` (no independent test/CI -> `high` critical / `medium`), `Documentation` (`medium/high` public API), `Tracking` (`low/medium`), `Release-readiness` (`critical/high`), `Cleanup` (orphan exports/dead flags/TODOs -> `low/medium`), `Ownership` (`medium/high`).

## 2. Priority formula, fuzzy matching, and synthesis rules

`score = (severityScore * categoryMultiplier) + bonuses + penalties`
- `severityScore`: `critical=15`, `high=10`, `medium=5`, `low=2`.
- `categoryMultiplier`: `security=2.0`, `release=1.8`, `bug=1.5`, `infrastructure=1.3`, `tests=1.25`, `feature=1.0`, `documentation=0.8`, `cleanup=0.65`.
- Modifiers: `blocker +5`, `riskArea +3`, `quickWin +2`, `stalePriority +2`, `lowCertainty -3`, `oldStale -1`.
- Buckets (tie-break: severity -> certainty -> blocker -> user impact -> quick win -> recency): `Immediate` (critical or `>=15`, max 5), `Short-term` (high or `>=10`, max 10), `Medium-term` (`>=5`, max 15), `Backlog` (`<5`, max 20).

Fuzzy cross-reference: lowercase, strip punctuation/`-_`/spaces, singularize trailing `s`, drop puffery (`robust`, `integrated`, `production-ready`, `comprehensive`, `scalable`), and alias `auth=login=session=identity`, `api=route=endpoint=handler=controller`, `db=database=model=schema=migration`. Status: `aligned`, `partial`, `documented-only`, `implemented-only`, `stale/obsolete`, `unknown`. Certainty: `HIGH` (exact doc line + exact path/symbol/issue/PR), `MEDIUM` (semantic + history), `LOW` (keyword/absence).

Synthesis rules: (1) verify checked phases against code; (2) age alone != stale (require inactivity + no code/owner signal); (3) public docs > internal docs; (4) release milestones > backlog; (5) security/correctness/release blockers > doc cleanup; (6) cluster pattern-level drift (5 stale prio issues = 1 high finding); (7) every plan item must cite a concrete file, issue, milestone, or feature area.

## 3. Report template

```markdown
# Reality check report
Generated: {timestamp} | Scope: {scope} | Sources: {availability} | Depth: {quick|thorough}

### Executive summary
{2-3 sentences: alignment state, primary drift vector, top unblocker.}
Key numbers: Drift Areas {n}, Critical Gaps {n}, High Gaps {n}, Work Items {n}, Features Aligned {n}, Unknown/Unavailable Sources {n}.

### Drift analysis
### {Drift title}
Type: {type} | Severity: {sev} | Certainty: {HIGH|MEDIUM|LOW}
Description: {divergence & impact} | Evidence: {issue/PR/milestone/file:line/symbol} | Recommendation: {close|reopen|update|test|implement|delete|defer}

### Gap analysis
### {Gap title}
Category: {cat} | Severity: {sev} | Certainty: {cert} | Impact: {risk} | Evidence: {source} | Recommendation: {action}

### Cross-reference table
| Documented / Tracked Item | Implementation Evidence | Status | Certainty | Evidence |
|---|---|---|---|---|

### Prioritized reconstruction plan
### Immediate (this week) / Short-term (this month) / Medium-term (this quarter) / Backlog
1. {Action title} — Severity: {sev} | Evidence: {source} | Done when: {observable criterion} (add Why now on Immediate)

### Quick wins
{HIGH-certainty, small-blast-radius actions only}

### Unknowns / unavailable sources
- {source}: unavailable ({reason}); certainty impact: {impact}
```
