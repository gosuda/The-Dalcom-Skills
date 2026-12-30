---
name: reframe
description: 'Use when a user wants the established expert terms for what they are building, analogies from neighboring fields that solved the same shape of problem, and their description rewritten with verified citations. Not for explaining one supplied concept or rewriting prose without adding domain vocabulary.'
---

# Reframe

Map what the user is building onto established expert vocabulary, neighboring domains, and omitted failure modes, then rewrite their description in those terms. Read-only in chat: mutate nothing; outward calls are limited to read-only web search/fetch (`curl` or web tools) to verify primary citations.

## 1. Ground and disambiguate

Read primary user files, code, and description directly (if missing, ask once and stop). If the description matches `2-3` distinct problems, name each by its canonical term with the observable sign separating them, pick the best-supported candidate with a one-line reason, and reframe that candidate alone.

## 2. Draft vocabulary, transfers, omissions, and rewrite

1. Rank `8-12` established terms by architectural impact. For each: plain one-sentence definition, exact part of user code/description it names, one real system/paper using it in that exact sense, and one concrete design question or search query it unlocks.
2. Contrast `2-3` neighboring fields solving the same structural problem: what transfers, where the analogy breaks, and which terms carry back.
3. Surface omitted constraints, edge cases, and failure modes that change what must be built.
4. Rewrite the user's description using the established vocabulary without altering scope or goal.

## 3. Verify citations fail-fast

Fetch every candidate URL and confirm it uses the term in the claimed sense. Replace unconfirmed links with verified primary sources, or drop the URL and mark the reference `unverified`. If offline, state offline status explicitly, emit zero URLs, and mark named references `unverified`.
