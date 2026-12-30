---
name: explainer-artifact
description: 'Use when asked to create an explainer document for a concept, diff, idea, or work recap. Drafts and verifies it in a scratch directory. Not for one-screen explanations: use explain-concept.'
disable-model-invocation: true
---

# Explainer artifact

Compose and verify a self-contained explainer (`HTML` default, `Markdown` on `output:md`) for a concept, diff, idea, or work recap window inside an isolated scratch directory under `/tmp/dstack-$(id -u)/explainer-artifact/`. Perform zero repo or remote mutations, install no packages without approval, and leave publication strictly to the human.

## 1. Classify input at the boundary

Resolve shape (`concept`, `diff`, `idea`, `recap`) and audience (default: user). On bare invocation, ask one blocking question ("What should I explain?", offering recent repo work recap); if unanswered, end `done` with no artifact.

Guard routes strictly:
- Verdict ("Should we adopt X?"), solved-problem documentation, or live failure diagnosis ("why is this failing?"): answer or route in chat; do not build a teaching artifact.
- `idea`: explain implications and trade-offs as given without turning it into options discovery.
- `concept` vs `diff`: prefer `diff` when a git ref is supplied, `concept` otherwise.
- Mutual cycles: explain genuine cyclic dependencies from their shared core rather than faking linear prerequisite order.

## 2. Open isolated run directory

Run verbatim and fail fast on symlink or ownership mismatch:

```bash
SCRATCH_ROOT="/tmp/dstack-$(id -u)";
[ ! -L "$SCRATCH_ROOT" ] && (umask 077; mkdir -p "$SCRATCH_ROOT") 2>/dev/null && [ ! -L "$SCRATCH_ROOT" ] && [ -O "$SCRATCH_ROOT" ] && [ -w "$SCRATCH_ROOT" ] || SCRATCH_ROOT="${TMPDIR:-/tmp}/dstack-$(id -u)";
if [ -L "$SCRATCH_ROOT" ]; then echo "unsafe scratch root symlink: $SCRATCH_ROOT" >&2; exit 1; fi;
(umask 077; mkdir -p "$SCRATCH_ROOT") || exit 1;
if [ -L "$SCRATCH_ROOT" ] || [ ! -O "$SCRATCH_ROOT" ]; then echo "scratch root is not owned by the current user: $SCRATCH_ROOT" >&2; exit 1; fi;
chmod 700 "$SCRATCH_ROOT" || exit 1;
RUN_DIR="$SCRATCH_ROOT/explainer-artifact/$(date +%Y%m%d)-$(openssl rand -hex 3)";
(umask 077; mkdir -p "$RUN_DIR") || exit 1; chmod 700 "$RUN_DIR" || exit 1;
echo "$RUN_DIR";
```

## 3. Gather grounding and gate quiz reveal

- `concept`: cite `CORPUS.md` or user-named source per major claim, else mark `unanchored`.
- `diff`: gather silently. If ref resolves empty, name the empty ref and nearest candidate (working tree or `HEAD~1`), confirming with the user (or recording the substitution in `Subject` when non-interactive).
- `idea`: ground directly in the user's words.
- `recap`: do not pre-summarize in chat; if window is empty, report it, offer to widen, write nothing, and end `done`.

When material warrants recall testing, offer one blocking choice (`Just the explainer` vs `Quiz me`) without leaking diff intent. Under `Quiz me` + `diff`, show only raw diff/stat, ask "What do you think this change does, and why was it made?", and stop until the prediction arrives; compose the explainer afterward, contrasting prediction gaps.

## 4. Compose, verify, exercise, and hand off

Write `$RUN_DIR/explainer.html` (or `explainer.md`) and verify before presenting:
- Valid HTML/Markdown parse, zero unresolved placeholders, all internal anchors resolved (retry fix once, then fail fast).
- External links live-checked or marked `[unchecked]`.
- Snippets labeled (`runnable source`, `command`, `illustrative output`, `pseudocode`) with producer and revision; run folded setup before marking checked; keep unrunnable snippets `blocked`.

If `Quiz me` was chosen, run exercises one at a time in chat (never inside the artifact). Ask destination once: never infer consent to publish; for remote/public targets, emit a publication warning, require confirmation, and hand execution to the human while reporting the local `$RUN_DIR` path.
