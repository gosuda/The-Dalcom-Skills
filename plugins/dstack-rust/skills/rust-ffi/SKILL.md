---
name: rust-ffi
description: 'Use when calling C libraries from Rust, generating bindings with bindgen, exporting Rust functions to C with cbindgen, writing safe wrappers over unsafe FFI, or linking system libraries.'
---

# Rust FFI

Confine `unsafe` strictly to C/Rust FFI boundaries (Edition 2024: `unsafe extern "C"` and `#[unsafe(no_mangle)]`), exposing only safe validated Rust APIs or panic-contained `extern "C"` exports. Local `Cargo.toml`, `build.rs`, `wrapper.h`, source, and `OUT_DIR` / `include/*.h` writes only (VCS rollback; consult `references/bindgen-cbindgen.md` for advanced `bindgen`/`cbindgen`/`cc`/`pkg-config` options).

## Boundary bindings, `-sys` layout, safe wrappers, and `cbindgen`

1. Small surfaces: declare `unsafe extern "C"` directly with `std::ffi::{c_char, c_int, c_void, CString}`. Large headers: split `mylib-sys` (`links = "mylib"`, `build.rs` probing `pkg_config` or compiling vendored C via `cc::Build` with `cargo:rerun-if-changed=`, `bindgen = "0.73"` allowlisting `mylib_.*`/`MyLib.*`/`MYLIB_.*`, blocking `__va_list_tag`, writing `$OUT_DIR/bindings.rs`) from safe wrapper crate `mylib`.
2. Safe Rust wrappers: validate every input (`CString::new` NUL check, non-null handle check returning `Result`/`Option`, C error-code mapping), release resources in `Drop`, leave `Send`/`Sync` unimplemented until C thread-safety is proven, and never store invalid/null pointers inside safe types.
3. Rust -> C exports: mark `#[unsafe(no_mangle)] pub extern "C" fn`, transfer heap ownership via `Box::into_raw` / null-checked `Box::from_raw`, catch panics via `catch_unwind` -> error codes before the C boundary (unwinding across `extern "C"` aborts; use `extern "C-unwind"` only when C callers expect unwinding), and generate `include/<crate>.h` via `cbindgen::Builder`.
4. Emit `cargo:rustc-link-lib` / `cargo:rustc-link-search`, run `forge build`, and execute a real cross-boundary test call before returning written files, safe API signatures, and link directives.
