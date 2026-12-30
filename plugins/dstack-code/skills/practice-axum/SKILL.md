---
name: practice-axum
description: 'Use when writing, reviewing, or refactoring Axum services in Rust: routing, extractors, state, error responses, middleware, and serving. Not for general Rust idioms outside a web service or for other web frameworks.'
---

# Axum practice

Grounded against `axum` `0.8.9`, `tower` `0.5.3`, and `tower-http` `0.7.1` (2026-12-12; ignore `Unreleased` post-`0.8.9` items). Read `Cargo.toml`/`Cargo.lock` pins and enabled `axum` features (`macros` provides `#[derive(FromRef)]` and `#[debug_handler]`) first—never raise pins or mix `0.7` and `0.8` route syntax unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-rust` for Rust gates.

## Picks for new code

- `tokio` (`macros`, `rt-multi-thread`); `tower::ServiceBuilder` (runs top-to-bottom, unlike repeated `Router::layer` calls which run bottom-to-top) + `tower-http` (`TimeoutLayer`, explicit `CorsLayer` `allow_origin`, `TraceLayer`); `State<T>` + `FromRef` over `Extension<T>` (compile-time check vs runtime `500`); single `thiserror` `AppError` implementing `IntoResponse` (replaces `anyhow` at handler boundary); `sqlx` `0.9.1`; `utoipa` `6.0.0` + `utoipa-axum` `0.3.0`; `validator` `0.21.0` derive; `tracing` + `tracing-subscriber`.

## Axum 0.7 -> 0.8.9 changes & traps

| Stale / wrong | Current | Since |
|---|---|---|
| `/:id` & `/*rest` (panic at router build) | `/{id}` & `/{*rest}` (`Router::without_v07_checks` only during migration) | 0.8.0 |
| `axum::extract::Host`; `Serve::tcp_nodelay`; `WebSocket::close()` & `String`/`Vec<u8>` frames; `BoxBody` | `axum_extra::extract::Host`; `serve::ListenerExt::tap_io` (`axum::serve` accepts any `Listener`, including Unix sockets); explicit close `Message` + `Utf8Bytes`/`Bytes`; `axum::body::Body` | 0.7..0.8.0 |
| Mismatched `Path` tuple arity; `Option<Query<T>>` / `Option<Path<T>>`; trailing bytes after JSON; unvalidated `Redirect` header | Exact `Path` tuple length; `OptionalFromRequest(Parts)` impls & separate routes for optional path segments; clean JSON body & validated redirect `HeaderValue` (`500` on invalid since `0.8.5`) | 0.8.0..0.8.5 |
| Bare fallible `tower` layer; routes added after `Router::layer`; auth on `layer`; `from_fn` with `State` | Precede with `HandleErrorLayer` or use `tower_http::timeout::TimeoutLayer`; register routes before `layer` & put auth on `route_layer` (avoids `401` on `404`s); `middleware::from_fn_with_state` (`FromRequestParts`..., optional `FromRequest`, `Next`); debug trait errors with `#[debug_handler]` | 0.3..0.8 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run `practice-rust` gates (`forge fmt --check`, `forge clippy --workspace --all-targets --locked -- -D warnings`, `forge nextest run`, `forge test --doc`).

## References

Load `references/{practices,common-failures,security,concurrency,testing,versions-and-sources}.md` as needed.
