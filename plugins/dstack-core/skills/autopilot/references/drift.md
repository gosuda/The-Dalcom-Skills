# Drift classification

Load during finalization or drift checks to classify changed copies statement-by-statement against their authoritative generator, spec, or contract (unresolved ownership leaves the copy untouched). Classification routes only and grants zero edit authority; never rewrite an `active_promise` to excuse faulty code:

- `generated_output`: route to its generator to regenerate.
- `descriptive_doc`: route to the documentation owner for safe updates.
- `active_promise` (contract, ADR, spec): route to the contract owner untouched.

```yaml
artifact_path: <path>
replica_class: generated_output | descriptive_doc | active_promise
owning_source: <source>
evidence: <text>
routed_owner: <owner>
```
