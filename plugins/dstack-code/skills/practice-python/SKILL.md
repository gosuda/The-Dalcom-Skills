---
name: practice-python
description: 'Use when writing, reviewing, or refactoring Python code. Not for another language or runtime.'
---

# Python practice

Grounded against Python `3.15.3`, `uv` `0.14.0`, `ruff` `0.17.8`, and `ty` `1.5.0` (2026-12-22). Read `pyproject.toml` (`requires-python` sets the syntax floor, not the host interpreter; `[dependency-groups]` holds dev deps; `[tool.ruff.lint]` `select`), `uv.lock` (commit, never hand-edit), `.python-version`, and `ty.toml` first—never raise pins unasked. New projects set `requires-python = ">=3.14"`. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `uv` over `pip`/`poetry`/`venv`/`pyenv`; `ruff check` + `ruff format` over `black`/`flake8`/`isort`/`pyupgrade`; `ty check` (`1.5.0`) over `mypy`/`pyright`; `polars` over `pandas` (unless project already uses `pandas`).

## Python 3.13 -> 3.15 changes

| Stale | Current | Since |
|---|---|---|
| `from __future__ import annotations`; f-string SQL/shell/HTML; 3rd-party zstd; `__trunc__` for `int()` | Deferred bare annotations (`annotationlib`); `t"..."` template strings + escaping renderer; `compression.zstd`; `__int__` / `__index__` | 3.14 |
| `MappingProxyType({...})`; `isinstance(x, dict)`; `object()`/`None` sentinel; function-local lazy imports | `frozendict(...)`; `collections.abc.Mapping`; `sentinel("MISSING")`; module-top-level `lazy import pkg` (forbidden in `def`/`class`/`try`/`*`/`__future__`; use `__lazy_modules__ = [...]` across mixed versions) | 3.15 |
| `ByteString`; open `TypedDict`; kwargs on `NamedTuple` call; manual field copy; unencoded `open()` on <3.15; dead batteries | `bytes \| bytearray \| memoryview`; `TypedDict(..., closed=True)` / `extra_items=T`; class/functional `NamedTuple` decl; `copy.replace` (`__replace__`); UTF-8 default in 3.15 (keep `encoding="utf-8"` if supporting <3.15); drop removed 3.13 modules (`aifc`, `audioop`, `cgi`, `cgitb`, `chunk`, `crypt`, `imghdr`, `mailcap`, `msilib`, `nis`, `nntplib`, `ossaudiodev`, `pipes`, `sndhdr`, `spwd`, `sunau`, `telnetlib`, `uu`, `xdrlib`, `lib2to3`, `tkinter.tix`, `typing.{io,re}`, chained `@classmethod`) and deprecated `profile` (removed 3.17) | 3.13..3.15 |

## Verify and boundary diagnosis

Consent or credential-free sandbox required on untrusted checkouts (always prefix with `uv run` so `.venv` tools execute):

```sh
timeout 180 uv sync --locked && timeout 120 uv run ruff check . && timeout 120 uv run ruff format --check .
timeout 300 uv run ty check --error-on-warning && timeout 600 uv run pytest
```

- Wheel/file collisions: on missing symbols, inspect imported file bytes against the pinned wheel and scan `.dist-info/RECORD` across all distributions for overlapping paths; drop unused extra claimants, re-lock, and run `uv sync --reinstall-package <survivor>` (never rely on install order; diff upstream files patched locally on upgrades).
- Connected HTTP deadlines: per-read timeouts fail against byte-trickle stalls. Enforce one `time.monotonic()` deadline via custom `HTTP(S)Connection` registering wrapped `self.sock` post-`super().connect()` under a lock + daemon `threading.Timer` calling `socket.socket.shutdown(sock, socket.SHUT_RDWR)` (never `sock.shutdown()`/`unwrap()`/`close()` from the timer thread, which corrupts concurrent TLS state), rechecking expiry after body reads and noting that DNS/TCP/TLS setup requires separate bounds.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
