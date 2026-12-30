---
name: compile-3d-workflow
description: 'Use when the user asks for direction and a compilable 3D workflow from an interview. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Compile 3D workflow

Compile explicit user direction-interview answers into one validated YAML workflow artifact (`topology` DAG, `ontology` concept groups, and `feedback_loops` control cycles) at a required local output path. Local single-file write only (delete file to roll back; zero remote, VCS, or credential mutations).

## Boundary validation and YAML schema

Require verbatim user answers for all four interview fields (`problem`, `success_criteria`, `constraints`, `out_of_scope`) plus the output path; halt and name missing inputs without inferring direction. Author:

```yaml
problem: <string>
success_criteria: <string>
constraints: [<string>, ...]
out_of_scope: [<string>, ...]
topology:
  nodes:
    - id: <string>
      task: <string>
      depends_on: [<node_id>, ...]
ontology:
  groups:
    - name: <string>
      members: [<node_id>, ...]
feedback_loops:
  - name: <string>
    sensor: <string>
    comparator: <string>
    actuator: <string>
```

Assert all five structural invariants before persisting (deleting any partial file and halting with the exact defect on failure): (1) unique `id` and non-empty `task` per node; (2) every `depends_on` references an existing node `id`; (3) topological sort succeeds with zero cycles or self-edges; (4) every ontology group is non-empty with valid `topology` node IDs; (5) every feedback loop defines non-empty `sensor`, `comparator`, and `actuator`. Write the YAML file and return its path and rollback note.
