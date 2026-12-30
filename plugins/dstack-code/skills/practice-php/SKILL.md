---
name: practice-php
description: 'Use when writing, reviewing, or refactoring PHP code. Not for other server languages or frontend work.'
---

# PHP practice

Grounded against PHP `8.6` (2026-12-12/17): require `>= 8.6.1` (or `>= 8.5.14`, `8.4.29`, `8.3.38`, `8.2.37`) because `8.6.0` and older patches carry critical shell-escaping and MySQL string-escaping bypasses—report vulnerable pins and raise only when asked. Read `composer.json`, `composer.lock`, `phpunit.xml`, `phpstan.neon`, and `.php-cs-fixer.dist.php` first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- PHPStan `2.4.0` (`level: max` + `phpstan-strict-rules`) over Psalm; PHPUnit `13.5.2` over Pest; PHP-CS-Fixer `3.95.33` (`@PER-CS`) over `PHP_CodeSniffer`; Eris `1.4.0` property testing; Rector `2.9.4` (`--dry-run` first) for version codemods.

## PHP 8.4 -> 8.6 changes

| Area | Stale | Current | Since |
|---|---|---|---|
| Syntax & types | Nested `strtolower(trim($x))`; manual `withX()` clone; `fn($v) => f($v, $ctx)`; `parse_url()`; `array_key_last()` for value; microsecond ints; `max(0, min($v, 100))`; int `SORT_ASC`; docblock-only deprecation / ignored returns | `$x \|> trim(...) \|> strtolower(...)` (8.5); `clone($obj, ['x' => $v])` (8.5); `f(?, $ctx)` partial application (8.6); `Uri\Rfc3986\Uri` / `Uri\WhatWg\Url` (8.5); `array_first()`/`array_last()` (8.5); `Time\Duration`, `clamp($v, 0, 100)`, `SortDirection` enum (8.6); `#[\Deprecated]` (8.4) & `#[\NoDiscard]` (8.5) | 8.4..8.6 |
| Errors & runtime | `false` sentinels / stream return codes; `return` in `finally` or value return in `__construct`/`__destruct`; expecting `??`/`empty()` to call `__get()` after `__isset()`; `trim()` preserving `\f`; objects in `array_walk`/`http_build_query`/`mb_convert_variables`; `create_sid()`-only session handler; `mb_ereg`; `__sleep`/`__wakeup` | `ValueError` & `StreamException`/`StreamError` (`StreamErrorMode::Exception`); void-only ctor/dtor & no `return` in `finally`; explicit `isset()` tests; explicit `trim` charlist if keeping `\f`; `get_object_vars()` first; `create_sid()` + `validateId()` (`session.use_strict_mode=1` default); PCRE `/u`; `__serialize`/`__unserialize` (non-array destructuring & `(int)NAN` warn since 8.5) | 8.5 / 8.6 |
| Deprecations | Backticks; `(boolean)`/`(integer)`/`(double)`/`(binary)`; `is_double`/`is_long`/`is_integer`/`doubleval`; `spl_object_hash`; `spl_classes`; `strcoll`/`SORT_LOCALE_STRING`; `metaphone`; `mysqli_stmt_init`+late prepare; 3-arg `define`; string `is_a` with `allow_string=false` | `shell_exec()`; `(bool)`/`(int)`/`(float)`/`(string)`; `is_float`/`is_int`/`floatval`; `spl_object_id()`; `ReflectionExtension::getClassNames()`; `intl` `Collator`; userland phonetic lib; `mysqli_prepare()`; 2-arg `define()`; `class_exists($c, false)` + `is_a($c, ..., true)` | 8.5 / 8.6 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`php-cs-fixer fix` mutates files; use `check`):

```sh
timeout 60 composer validate --no-check-publish && timeout 120 composer audit
timeout 300 vendor/bin/php-cs-fixer check && timeout 300 vendor/bin/phpstan analyse --no-progress
timeout 600 vendor/bin/phpunit --no-coverage
```

## References

Load `references/{practices,common-failures,security,concurrency,testing,versions-and-sources}.md` as needed.
