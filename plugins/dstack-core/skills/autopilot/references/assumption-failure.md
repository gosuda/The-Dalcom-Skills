# Assumption failure record

Emit only when evidence disproves an approved premise in `spec_path` at `spec_revision` (never edit the spec; code violating a valid premise is an ordinary code defect):

```yaml
spec_path: <path>
spec_revision: <revision>
clause_id: <id>
stated_premise: <verbatim premise>
disproving_evidence: <contradiction>
affected_dependent_clauses: [<direct and transitive dependents>]
unaffected_runnable_clauses: [<independent runnable clauses>]
handoff_target: spec-driven
```

Pause only `affected_dependent_clauses`; continue `unaffected_runnable_clauses`.
