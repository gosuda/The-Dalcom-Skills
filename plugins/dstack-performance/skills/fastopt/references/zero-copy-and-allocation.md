# Zero-copy and allocation

Shared allocation and layout rules for `optimize-extremely`, `optimize`, and `fastopt`. Measure allocation count/bytes, peak heap, or cache-miss costs before and after on identical inputs; revert any edit that breaks aliasing, lifetimes, wire endianness, or boundary error semantics.

## Core techniques

- `Borrowing & slicing`: accept `&str` / `&[T]` / `std::span` / `std::string_view` / `[]const u8` when non-owning; slice or mutate `&mut` buffers in place; use `Cow<'_, T>` when mutation is rare; finish slice reads before owner reallocation; never extend lifetimes via `unsafe` transmute/raw pointers.
- `Checked POD byte views`: derive `bytemuck` (`Pod`, `Zeroable`, `NoUninit`, `AnyBitPattern`; `try_from_bytes`/`try_cast_slice` check size+alignment without padding) or `zerocopy` (`FromBytes`, `TryFromBytes`, `IntoBytes`, `Unaligned`) rather than hand-written `unsafe` casts, and handle wire endianness + padding explicitly.
- `Arenas & bump allocation`: batch short-lived phase/request allocations into a bounded arena (`bumpalo::Bump` with `set_allocation_limit` / explicit `reset`), using `bumpalo::boxed::Box` / `collections::Vec` whenever `Drop` destructors must run.
- `Inline storage`: size `SmallVec<[T; N]>`, non-spilling `ArrayVec<T, N>` (`try_push`), or `CompactString` from measured element/length distributions so oversized inline arrays do not bloat struct moves; keep inline types out of external boundary signatures unless authorized.
- `AoS vs SoA & hot/cold split`: use AoS when passes touch most fields per record, SoA when passes scan 1-2 fields across many records (enabling SIMD), and split cold fields into side tables/pointers (checking `sizeof`/`offsetof` before packing).
- `Buffer reuse`: pre-allocate once (`with_capacity`/`reserve`/`ensureTotalCapacity`) and `clear()`/`truncate(0)` between iterations without `unsafe set_len` or unbounded capacity retention in long-lived services.

Sources checked 2026-12-18: `bytemuck` (<https://docs.rs/bytemuck/latest/bytemuck/>), `zerocopy` (<https://docs.rs/zerocopy/latest/zerocopy/trait.FromBytes.html>, <https://docs.rs/zerocopy/latest/zerocopy/trait.IntoBytes.html>), `smallvec` (<https://docs.rs/smallvec/latest/smallvec/struct.SmallVec.html>), `arrayvec` (<https://docs.rs/arrayvec/latest/arrayvec/struct.ArrayVec.html>), `compact_str` (<https://docs.rs/compact_str/latest/compact_str/struct.CompactString.html>), `bumpalo` (<https://docs.rs/bumpalo/latest/bumpalo/struct.Bump.html>), `Cow` (<https://doc.rust-lang.org/std/borrow/enum.Cow.html>).
