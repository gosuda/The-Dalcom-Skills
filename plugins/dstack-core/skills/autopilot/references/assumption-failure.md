# Assumption failure record

Load only when observed evidence disproves an approved premise in `spec_path` at `spec_revision`. Code violating a valid premise is a code defect—fix the code and emit no record. Inconclusive evidence disproves nothing. Never rewrite the approved spec here.

When a premise is genuinely disproved, quote it verbatim, cite the contradicting evidence, pause only direct and transitive `affected_dependent_clauses`, and continue `unaffected_runnable_clauses`:

```yaml
spec_path: <path>
spec_revision: <revision>
clause_id: <id>
stated_premise: <text>
disproving_evidence: <text>
affected_dependent_clauses: [<ids>]
unaffected_runnable_clauses: [<ids>]
handoff_target: spec-driven
```
