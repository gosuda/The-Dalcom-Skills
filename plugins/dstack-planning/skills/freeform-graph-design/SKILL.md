---
name: freeform-graph-design
description: 'Use when a user wants a conceptual graph of ideas, questions, and unknowns for exploratory work, with cycles allowed. Not for a checked task DAG: use compile-3d-workflow. Not for the project graph.yaml: use graph-backbone. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Freeform graph design

Map an open-ended topic, half-formed idea, or domain into one human-editable plain-text/Markdown conceptual graph that preserves cycles, tensions, and explicit ignorance instead of forcing an execution DAG. Single local file write only (defaulting to cwd; delete/overwrite to roll back).

## Graph construction

1. Read supplied topic and notes, classify exploration kind (open question, design-space survey, concept map, unknown-territory scout), and ask for one concrete anchor if too vague to yield nodes without fabricating concepts.
2. Extract concepts, questions, unknowns, and hypotheses as nodes without imposing execution order.
3. Connect nodes with exploration edges (`influences`, `tensions`, `supports`, `contradicts`, `depends-on-maybe`, `raises-question-of`, `unknown-link`), welcoming cycles, bidirectional links, and self-references; if the graph collapses into a linear chain or strict DAG, re-introduce tensions/contradictions/unknowns to break planning drift.
4. Tag every node and edge `certain`, `suspected`, or `unknown`. Group tight clusters into provisional themes and flag cross-cluster edges as high-value bridge targets (collapsing dense low-confidence periphery into a summary node + appendix).
5. Write five ordered sections (`1. Node list with confidence markers`, `2. Labeled edge list, cycles permitted`, `3. Provisional cluster summary`, `4. High-value bridge targets`, `5. Open questions`), audit against the prompt to fill supported gaps or add open questions, and disclose if stopped before final review.
