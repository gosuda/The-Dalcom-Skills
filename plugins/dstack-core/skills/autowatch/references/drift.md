# Drift classification

Classify changed copies against their authoritative generator, spec, or contract per statement (leave unresolved items untouched; classification grants no edit authority):

- `generated_output`: route to its generator to regenerate.
- `descriptive_doc`: route to the documentation owner.
- `active_promise` (contract, ADR, spec): route to the contract owner; never rewrite an active promise to match broken code.

```yaml
artifact_path: <path>
replica_class: generated_output | descriptive_doc | active_promise
owning_source: <source>
evidence: <text>
routed_owner: <owner>
```
