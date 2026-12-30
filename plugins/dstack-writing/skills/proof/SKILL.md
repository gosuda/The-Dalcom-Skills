---
name: proof
description: 'Use when asked to publish, read, comment on, suggest to, or pull a Proof collaborative markdown document. Not for proofreading, math proofs, or test evidence.'
disable-model-invocation: true
---

# Sharing a markdown document through Proof

Operate on one hosted collaborative markdown document via Proof HTTP API v3 (or typed `proof_*` MCP tools when available), keeping the local markdown file canonical and `docs/solutions/` (`compound`) as durable storage.

## Provenance and boundaries

Adapted from `EveryInc/compound-engineering-plugin` pinned `fbd794f329f5b65d0ea00a5e6487336c385ff2be` (`skills/ce-proof/SKILL.md`, `references/api.md`, `references/workflows.md`), conforming to API v3 at https://www.proofeditor.ai/agent-docs. Default wire identity: `ai:compound-engineering` (`Compound Engineering`), overridable by sub-agent owner identity; zero trademark SVG reuse; zero live-write pre-verification.

Require explicit per-operation user approval before any outward mutation (`publish`, `edit`, `comment`, `suggest`, `presence`, `title`, side-effect `pull` overwrite, `delete`) plus separate approval for secrets, credentials, or sensitive personal data. Never replace a repo-tracked doc with a Proof link; never upload HTML unified plans (return local path instead). Store `accessToken` and `ownerSecret` in session memory/shell vars only (never committed, logged, or echoed; give users `tokenUrl`, never bare `/d/<slug>` or `ownerSecret`; pass `?token=` as `shareToken` on non-owned docs).

## Recipes

### Presence (only when explicitly requested; skip on silent `read`/`review`)

```bash
TOKEN="xxx"; SLUG="abc123"; AGENT="ai:compound-engineering"
curl -sS -X POST "https://www.proofeditor.ai/api/agent/$SLUG/presence" \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -H "X-Agent-Id: $AGENT" \
  -d '{"name":"Compound Engineering","status":"reading","summary":"Reviewing doc"}'
```

### Publish (exact local file bytes via `jq --rawfile`; never hand-write body or auto-delete review docs)

```bash
SRC="path/to/plan.md"; TITLE="Plan: Foo"
RESPONSE=$(jq -n --arg title "$TITLE" --rawfile md "$SRC" '{title:$title, markdown:$md}' \
  | curl -sS -X POST https://www.proofeditor.ai/share/markdown -H "Content-Type: application/json" -d @-)
URL=$(printf '%s' "$RESPONSE" | jq -r '.tokenUrl')
SLUG=$(printf '%s' "$RESPONSE" | jq -r '.slug')
TOKEN=$(printf '%s' "$RESPONSE" | jq -r '.accessToken')
OWNER_SECRET=$(printf '%s' "$RESPONSE" | jq -r '.ownerSecret')
```

### Read and review (`comments[]`, `suggestions[]`; `orphaned: true` stays replyable; if `!mutationReady && revision==null`, omit `baseRevision` and re-read)

```bash
DOC=$(curl -sS "https://www.proofeditor.ai/api/agent/$SLUG/v3/document" \
  -H "Authorization: Bearer $TOKEN" -H "X-Agent-Id: $AGENT")
```

### Edit (`<=100` ops on visible text, preserving exact tokens/numbers/code/anchors; narrow `replace`/`insert`/`delete`/`suggest` over `set_document` `<=2 MiB`; ops: `replace`, `insert`, `delete`, `set_document`, `comment`, `reply`, `resolve`, `unresolve`, `suggest`, `accept`, `reject`, `modify_suggestion`)

```bash
curl -sS -X POST "https://www.proofeditor.ai/api/agent/$SLUG/v3/edit" \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -H "X-Agent-Id: $AGENT" -H "Idempotency-Key: $(uuidgen)" \
  -d '{"by":"ai:compound-engineering","operations":[{"op":"replace","find":"old visible text","with":"new text"}]}'
```

Fail-fast error handling: on `TARGET_AMBIGUOUS`, disambiguate via `occurrence`/`before`/`after` from `error.candidates` (never guess first match); on `retryable: false`, fix payload; on `retryable: true` (`error.current`), re-resolve and retry once; on `202`/`PENDING`/`partial: true`, re-read `v3/document` and retry only failed ops with the same `Idempotency-Key`. After one fresh read + one retry, stop and report via `POST https://www.proofeditor.ai/api/bridge/report_bug` (`{by, slug?, error}`).

### Pull (atomic rename; confirm path first when pull is a side effect)

```bash
SLUG=<slug>; TOKEN=<accessToken>; AGENT="ai:compound-engineering"; LOCAL=<absolute-path>
STATE_TMP=$(mktemp "${TMPDIR:-/tmp}/ce-proof-state.XXXXXX")
curl -sS "https://www.proofeditor.ai/api/agent/$SLUG/v3/document" \
  -H "Authorization: Bearer $TOKEN" -H "X-Agent-Id: $AGENT" > "$STATE_TMP"
TMP="${LOCAL}.proof-sync.$$"
jq -jr '.markdown' "$STATE_TMP" > "$TMP" && mv "$TMP" "$LOCAL"
rm -f "$STATE_TMP"
```

### Title and deletion (owner delete requires `OWNER_SECRET` while unclaimed; never retry `401`/`403 CREDENTIAL_NOT_OWNER`; refuse empty-markdown wipes as privacy cleanup since comments persist)

```bash
curl -sS -X PUT "https://www.proofeditor.ai/api/documents/$SLUG/title" \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d '{"title":"Updated title"}'
curl -sS -X DELETE "https://www.proofeditor.ai/api/documents/$SLUG" -H "Authorization: Bearer $OWNER_SECRET"
```

Return `tokenUrl` or local path, confirmed revision/`ok` state, and concise change summary.
