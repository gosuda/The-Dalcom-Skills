---
name: developer-content
description: 'Use when preparing an evidence-backed developer content package with runnable examples and accuracy checks. Not for publishing, fabricating results, or unverified performance claims.'
disable-model-invocation: true
---

# Developer content

Assemble a verified developer content package (`tutorial`, `guide` default, `comparison`, `troubleshooting`, or `announcement`) in chat without publishing or fabricating results, case studies, or unmeasured speedups.

## Procedure

1. Require `audience`, single post-read `goal`, and technical `material` (narrow goal or name missing sources if material is too thin).
2. State complete prerequisites (imports, versions, setup) and outline progressive sections (concept -> minimal working example -> realistic variation -> failure handling -> trade-offs -> next steps), giving each promised usage mode its own primary example.
3. Include runnable examples with inputs, expected outputs, and `>=1` failure/troubleshooting path each. Label every code block (`runnable source`, `command`, `illustrative output`, `pseudocode`) with producer, revision, and `verified` (executed including folded setup with observed output) vs `unverified` (naming what verifies it).
4. Cite sources for every factual claim, verify every link and migration target resolves, and close with an author accuracy checklist (`versions`, `imports`, `outputs`, `errors`, `links`).
