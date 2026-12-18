---
name: autoparity
description: 'Use during autowatch drift checks and autopilot finalization to classify changed copies and route them to their owning source. Never rewrite an active promise to match faulty code.'
---

# Autoparity

Run in the parent during the `autowatch` drift check and `autopilot` finalization.

Before classifying each copy, establish its authoritative source from its generator, specification, or documented contract, and assign it to one of three classes on that basis. Knowing that a generator exists does not prove it owns every paragraph. Classify each statement on its own, so a descriptive statement and a normative promise in the same Markdown file can take different classes. If source or class is unresolved, name the missing evidence, leave the copy unchanged, and continue with unrelated items. Classification grants no edit authority; it only routes the copy to its owner:

- `generated_output`: send to its generator, such as `just render`.
- `descriptive_doc`: use `sync-docs` for safe changes.
- `active_promise` (contract, ADR, or spec): send to `docs-practices` without rewriting it.

Return:

```yaml
artifact_path: <path>
replica_class: generated_output | descriptive_doc | active_promise
owning_source: <source>
evidence: <text>
routed_owner: <owner>
```
