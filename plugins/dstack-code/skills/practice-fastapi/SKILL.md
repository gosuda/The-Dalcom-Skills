---
name: practice-fastapi
description: 'Use when writing, reviewing, or refactoring FastAPI code. Not for plain Starlette services or Django projects.'
---

# FastAPI practice

Grounded against FastAPI `0.168.4` (`requires-python >= 3.11`; new projects follow `practice-python` `>= 3.14`), Starlette `1.11.2`, Pydantic `2.14.4`, and SQLModel `0.0.51` (2026-12-22). Read `pyproject.toml`, `uv.lock`, `.python-version`, and `[tool.ruff]` first—never raise pins unasked or hand-edit `uv.lock`. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

- Starlette CVE check: Starlette `< 1.11.0` allows multipart event-loop DoS (`CVE-2026-155725`), and FastAPI allows `starlette>=1.6.0`. Report any locked Starlette `< 1.11.2` and run `uv lock --upgrade-package starlette` once approved.

## Picks for new code

- `httpx2` (shipped in `fastapi[standard]` alongside default OpenTelemetry); `pwdlib` (`PasswordHash.recommended()` argon2) + `PyJWT` (`algorithms=[ALG]`, `exp`, `sub`) over `passlib`; `SQLModel` split into `Create` / table / `Public` models; `pydantic-settings` `BaseSettings` behind `@lru_cache` dependency; `HTTPException` + `fastapi.status`.

## FastAPI 0.162 -> 0.168 changes & invariants

| Stale / wrong | Current | Since |
|---|---|---|
| `q: str = Depends(fn)` / repeating `Depends(fn)` in `dependencies=[...]` | `Annotated[str, Depends(fn)]` type aliases reused in `dependencies=[...]` (`0.167.0`); `Depends(fn, max_concurrency=...)` (`0.163.0`) | 0.163..0.167 |
| `@app.on_event("startup")`; double-wrapping `@(async)contextmanager` in yield dep; import-time loop objects | `lifespan` async context manager or `Depends(..., scope="lifespan")` (`0.166.0`; yield cleanup runs on cancel since `0.162.7`); pass `@(async)contextmanager` directly to `Depends()` (`0.168.0`); build loop-bound state inside `lifespan` | 0.162..0.168 |
| Blocking IO inside `async def`; uncapped bodies/multipart; assuming omitted `bool` form field is `False` | Use `def` (threadpool) for sync IO and `async def` only for non-blocking `await`; set per-route/app `max_body_size` (`413`, `0.164.0`) and `form_limits` (`max_fields`/`max_files`/`max_part_size`, `0.165.0`); declare explicit `bool` form defaults (`0.162.0`) | 0.162..0.165 |
| Returning DB table models; `.dict()`; headerless `401` or timing-leaky unknown-user early return; heavy `BackgroundTasks` (or singular `BackgroundTask`); sync `TestClient` in `async def` tests | Return `*Public` schema & `.model_dump(exclude_unset=True)`; include `WWW-Authenticate: Bearer` & verify `DUMMY_HASH` when user is absent; offload heavy jobs to a queue (`BackgroundTasks` is in-worker); use `with TestClient(app)` in sync tests or `AsyncClient(transport=ASGITransport(app=app))` + `LifespanManager` under `@pytest.mark.anyio` | 0.162+ |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run all `practice-python` gates (`uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run ty check --error-on-warning`, `uv run pytest`).

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
