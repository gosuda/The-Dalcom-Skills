---
name: proof
description: 'Use when asked to publish, read, comment on, suggest to, or pull a Proof collaborative markdown document. Not for proofreading, math proofs, or test evidence.'
disable-model-invocation: true
---

# Sharing a markdown document through Proof

Operate on one collaborative markdown document via Proof HTTP API v3 (or `proof_*` MCP tools), keeping the local `.md` file canonical and `docs/solutions/` (`compound`) as durable storage.

Adapted from `EveryInc/compound-engineering-plugin` (`fbd794f329f5b65d0ea00a5e6487336c385ff2be`, API v3 https://www.proofeditor.ai/agent-docs). Default wire identity: `ai:compound-engineering` (`Compound Engineering`), overridable by sub-agent owner; zero trademark SVGs; zero live-write pre-verification.

Gate every outward write (`publish`, `edit`, `comment`, `suggest`, `presence`, `title`, side-effect `pull`, `delete`) on explicit per-operation user approval (plus separate approval for secrets/PII). Never replace a tracked repo doc with a Proof link or upload HTML unified plans (return local path). Keep `accessToken` and `ownerSecret` in session memory/vars only (never logged/committed; return `tokenUrl`, never bare `/d/<slug>` or `ownerSecret`; pass `?token=` as `shareToken` on non-owned docs).

## Recipes

### Presence (explicit request only; skip on silent `read`/`review`)

```bash
curl -sS -X POST "https://www.proofeditor.ai/api/agent/$SLUG/presence" \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -H "X-Agent-Id: $AGENT" \
  -d '{"name":"Compound Engineering","status":"reading","summary":"Reviewing doc"}'
```

### Publish (exact bytes via `jq --rawfile`; never hand-write body or auto-delete review docs)

```bash
RESPONSE=$(jq -n --arg title "$TITLE" --rawfile md "$SRC" '{title:$title, markdown:$md}' \
  | curl -sS -X POST https://www.proofeditor.ai/share/markdown -H "Content-Type: application/json" -d @-)
URL=$(printf '%s' "$RESPONSE" | jq -r '.tokenUrl')
SLUG=$(printf '%s' "$RESPONSE" | jq -r '.slug')
TOKEN=$(printf '%s' "$RESPONSE" | jq -r '.accessToken')
OWNER_SECRET=$(printf '%s' "$RESPONSE" | jq -r '.ownerSecret')
```

### Read (`comments[]`, `suggestions[]`; `orphaned: true` stays replyable; if `!mutationReady && revision==null`, omit `baseRevision` and re-read)

```bash
DOC=$(curl -sS "https://www.proofeditor.ai/api/agent/$SLUG/v3/document" \
  -H "Authorization: Bearer $TOKEN" -H "X-Agent-Id: $AGENT")
```

### Edit (`<=100` visible-text ops preserving tokens/numbers/code/anchors; prefer `replace`/`insert`/`delete`/`suggest` over `set_document` `<=2 MiB`; also `comment`/`reply`/`resolve`/`unresolve`/`accept`/`reject`/`modify_suggestion`)

```bash
curl -sS -X POST "https://www.proofeditor.ai/api/agent/$SLUG/v3/edit" \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -H "X-Agent-Id: $AGENT" -H "Idempotency-Key: $(uuidgen)" \
  -d '{"by":"ai:compound-engineering","operations":[{"op":"replace","find":"old visible text","with":"new text"}]}'
```

Errors: `TARGET_AMBIGUOUS` -> disambiguate via `occurrence`/`before`/`after` from `error.candidates` (never guess); `retryable: false` -> fix payload; `retryable: true` (`error.current`) -> re-resolve and retry once; `202`/`PENDING`/`partial: true` -> re-read `v3/document` and retry failed ops with same `Idempotency-Key`. After 1 re-read + 1 retry, stop and `POST https://www.proofeditor.ai/api/bridge/report_bug` (`{by, slug?, error}`).

### Pull (atomic rename; confirm path when pull is a side effect)

```bash
STATE_TMP=$(mktemp "${TMPDIR:-/tmp}/ce-proof-state.XXXXXX")
curl -sS "https://www.proofeditor.ai/api/agent/$SLUG/v3/document" \
  -H "Authorization: Bearer $TOKEN" -H "X-Agent-Id: $AGENT" > "$STATE_TMP"
TMP="${LOCAL}.proof-sync.$$"
jq -jr '.markdown' "$STATE_TMP" > "$TMP" && mv "$TMP" "$LOCAL" && rm -f "$STATE_TMP"
```

### Title and delete (`OWNER_SECRET` while unclaimed; never retry `401`/`403 CREDENTIAL_NOT_OWNER`; never wipe markdown empty for privacy since comments persist)

```bash
curl -sS -X PUT "https://www.proofeditor.ai/api/documents/$SLUG/title" \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d '{"title":"Updated title"}'
curl -sS -X DELETE "https://www.proofeditor.ai/api/documents/$SLUG" -H "Authorization: Bearer $OWNER_SECRET"
```

Return `tokenUrl` or local path, confirmed revision/`ok`, and change summary.
