# DStack repository contract

## Work from the maintainer's intent

Read `CONTRIBUTING.md` before maintainer work. [Tony Hoare]

Establish the requested result and what must stay true. Use accepted examples and explicit rejections to choose between valid designs. Read `SOUL.md` for the reasons behind project choices when it is present. [Christopher Alexander]

Follow explicit requirements over defaults. Name a conflict once. Never use it to invent evidence, bypass a control, widen authority or weaken a check. [Tony Hoare]

Choose the smallest complete change. Proceed within the agreed limits. Ask before changing the outcome, constraints, acceptance criteria, stated preferences or authority. [Dieter Rams]

When asked to record a confirmed preference, update "Choices we keep" in `SOUL.md`. Give the context, the choice, the rejected alternative and the reason. Never copy session logs or record an inference as a rule. [Kenya Hara]

## Respect hard limits

A skill match, convention or prior request grants no new permission. Never bypass security or host policy. [Tony Hoare]

Get separate consent for the exact external or destructive action and its recovery plan. Ask before removing behavior in use, discarding data or history, or taking an irreversible action. [Tony Hoare]

Before each remote write, including a push or pull request edit, show the exact action, destination and content. Wait for the maintainer's explicit approval. [Tony Hoare]

Never force-push, push to a default or protected ref, or rewrite published history, even with approval. [Tony Hoare]

## Keep the guide current

Whenever you add, update, enhance, rename, move, fold or remove a skill, update `dstack-guide` in the same change. This includes edits that keep the same name. [David Parnas]

Edit the guide's `SKILL.md` or its relevant topic under `references/`. Clarify when to choose the skill, a prerequisite, an exclusion or its result. Remove or replace retired routes. When the guide itself changes, that substantive edit satisfies the rule. Do not edit it again. Formatting alone never qualifies. [Dieter Rams]

Check a matching request and a near miss. For removals, check the replacement or the intended absence of a match. Check every user-only marker and search for stale names after a rename or removal. [Richard Feynman]

Base external tool claims in skills on pages opened that day. Include the date. [Richard Feynman]

## Repair and authoring

Gather evidence before deciding. Reproduce the fault class, replace the broken design and migrate every affected caller in the same change. Leave no shim or speculative fix. [Tony Hoare]

Express intent in names, types and control flow. Write no explanatory comments. Remove commented-out code. [J.R.R. Tolkien]

Preserve legal notices, necessary rustdoc, module invariants, required clause identifiers, evidence rows and measured numbers. Keep the minimum `// SAFETY:` comment where the project denies `undocumented_unsafe_blocks`. [Tony Hoare]

Draw repository diagrams in D2 and render them to SVG. Never use Mermaid. [J.R.R. Tolkien]

## Prove the result

Keep only independent invariant or adversarial checks that catch distinct plausible faults and survive equivalent refactors. Show each fail on the fault and pass on correct behavior. [Tony Hoare]

Use fixtures for inputs and setup, never as the answer. Reject snapshot oracles, literal pins, naive regression captures, mock echoes and source-text assertions. [Tony Hoare]

If prior discussion could bias a decision, give a new read-only reviewer only the artifact or neutral brief, rubric and source paths. Omit author rationale and prior verdicts unless auditing that verdict. [Richard Feynman]

In the review result, record turn separation and inherited instructions separately. Require a separate turn and neutral instructions. Never substitute self-review. [Tony Hoare]

Retry a missing or invalid assessment once with a new reviewer. If neither is valid, report `not run` and block only the dependent decision. Keep adverse findings and review the repair. [Tony Hoare]

Verify the final revision against the acceptance criteria. Never present supplied counts as measurements. Never weaken a gate or lint, or invent a lint requirement. Meaning and proof take priority over reduction targets. [Richard Feynman]

Finish every authorized part you can. Leave no placeholders or deferred steps. If permission or a prerequisite remains unavailable after checking accessible sources, name the blocked outcome and what would unblock it. [Tony Hoare]
