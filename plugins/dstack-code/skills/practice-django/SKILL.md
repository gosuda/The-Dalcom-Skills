---
name: practice-django
description: 'Use when writing, reviewing, or refactoring Django code, models, views, migrations, templates, or settings. Not for plain Python libraries, FastAPI services, or frontend assets.'
---

# Django practice

Grounded against Django `6.1.4`, LTS `5.2.20`, `django-stubs` `6.1.3`, and `pytest-django` `4.14.0` (2026-12-12). Read `pyproject.toml`, `uv.lock`, `.python-version`, `manage.py`, and active `settings.py` first—never raise pins unasked. Python compatibility: Django `6.1` supports `3.12..3.15` (`3.15` from `6.1.3`), `6.0` supports `3.12..3.14`, and `5.2` LTS supports `3.10..3.14` (**not** `3.15`). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-python` for Python tooling (`ruff` rules `DJ`, `S`, `ASYNC`, `DTZ`, `RUF`; `[tool.pytest] DJANGO_SETTINGS_MODULE`).

## Picks for new code

- `ty` + `django-stubs >= 6.1.3` (annotate string FKs explicitly: `book: "models.ForeignKey[Book]" = ...`); `pytest` + `pytest-django` (`@pytest.mark.django_db`, `django_assert_num_queries`, `AsyncClient(..., query_params={})`, Hypothesis `from_model`/`from_form`); `django-ninja` over DRF; `pydantic-settings`; `psycopg[binary,pool]` (`CONN_MAX_AGE = 0`, `CONN_HEALTH_CHECKS = True`, `OPTIONS["pool"]` for ASGI; set `DISABLE_SERVER_SIDE_CURSORS = True` behind PgBouncer); `granian` (ASGI/WSGI) + `WhiteNoiseMiddleware`; `django.tasks` (`HueyBackend`, `ENQUEUE_ON_COMMIT = True`) + `transaction.on_commit(...)` for side effects.

## Django 5.1 -> 6.1 changes & async/security invariants

| Area | Stale / wrong | Current |
|---|---|---|
| Removed 5.1 / 6.0 | `DEFAULT_FILE_STORAGE`/`STATICFILES_STORAGE`; `index_together`; `SHA1`/`MD5` hashers; `CI*Field`; `assertQuerysetEqual`; `CheckConstraint(check=...)` / positional constraint or `save(True)` args; `format_html(f"...")`; redundant `BigAutoField`; `FORMS_URLFIELD_ASSUME_HTTPS`; list params in `as_sql()` | `STORAGES["default"\|"staticfiles"]`; `Meta.indexes`; `Argon2PasswordHasher` first in `PASSWORD_HASHERS`; `db_collation`; `assertQuerySetEqual`; `CheckConstraint(condition=Q(...), name=...)` & keyword `save(update_fields=[...])`; `format_html("<b>{}</b>", val)`; `BigAutoField` & `"https"` URLField are default; `as_sql()` returns `tuple[str, tuple]` |
| Django 6.0 / 6.1 | Tuple `ADMINS`; `contrib.postgres` `StringAgg(..., ordering=)` & `BitAnd/Or/Xor`; `login(req, None)`; `find(..., all=True)`; sync-only `RemoteUserMiddleware.process_request`; `transaction.savepoint()`; hashless `salted_hmac`; `EMAIL_BACKEND`/`EMAIL_*`/`Bcc` header; argless `select_related()` / `values_list(flat=True)`; `JSONField` `filter(data=None)`; ordered `.union()` / PK-ordered `.first()`; `{{ a..b }}` | String `ADMINS`; `django.db.models.{StringAgg(..., order_by=),BitAnd,BitOr,BitXor}`; explicit `user` in `(a)login`; `find_all=True`; override `aprocess_request` too; `savepoint_create()`; `salted_hmac(..., algorithm="sha256")`; `MAILERS` dict + `mail.mailers[alias]` + `bcc=[...]` (`EmailMessage.message()` is stdlib `email.message.EmailMessage`); named `select_related("x")` or `fetch_mode(models.FETCH_PEERS\|FETCH_RAISE)` & `values_list("pk", flat=True)`; `JSONNull()` vs `data__isnull=True`; trailing `.order_by()` / `.order_by("pk")` + `qs.totally_ordered`; `DB_CASCADE`/`DB_SET_NULL`/`DB_SET_DEFAULT` (skips Python signals); `CompositePrimaryKey`; `{% querystring %}` & `{% partialdef %}`; `F()`/`GeneratedField` auto-refresh via `RETURNING` (deferred on MySQL/MariaDB); non-editable `RasterField` (`6.1.4`/`5.2.20`) |
| Async & security | Lazy ORM loads or `transaction.atomic()` directly in `async def` (`DJANGO_ALLOW_ASYNC_UNSAFE`); sync `dispatch` under `method_decorator`; opt-in auth; `ModelForm` `fields = "__all__"`/`exclude`; `render(..., locals())` / untrusted `mark_safe` | `aget`/`afirst`/`acreate`/`asave`/`async for` + `select_related`/`prefetch_related`, wrapping sync atomic units once via `await sync_to_async(fn, thread_sensitive=True)(...)` and `async def dispatch`; `LoginRequiredMiddleware` + `@login_not_required`; `ContentSecurityPolicyMiddleware` + `SECURE_CSP` (`CSP.SELF`, `CSP.NONCE`, `{% csp_nonce_attr %}`, never cache nonced HTML); explicit `ModelForm.fields = [...]` |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run `practice-python` gates plus:

```sh
timeout 60 uv run python manage.py check
timeout 60 uv run python manage.py check --deploy --fail-level WARNING
timeout 60 uv run python manage.py makemigrations --check --dry-run
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
