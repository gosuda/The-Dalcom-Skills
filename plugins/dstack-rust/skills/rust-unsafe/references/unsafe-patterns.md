# Rust unsafe patterns reference

Encapsulate compiler-uncheckable invariants behind safe interfaces. Document caller preconditions with `/// # Safety` on `unsafe fn` and block soundness proofs with `// SAFETY:` on every `unsafe` block (`#![deny(clippy::undocumented_unsafe_blocks)]`; keep only that concise note).

## 1. Unsafe contract, `NonNull`, arithmetic, and raw reads/writes

```rust
/// # Safety
/// `ptr` must be non-null, aligned for `T`, and valid for `len` initialized immutable `T`s for `'a`.
unsafe fn raw_slice<'a, T>(ptr: *const T, len: usize) -> &'a [T] {
    // SAFETY: upheld by caller contract above.
    unsafe { std::slice::from_raw_parts(ptr, len) }
}
```

- `NonNull<T>`: checks null once (`NonNull::new(Box::into_raw(b))`), keeping `as_ref()` and `Box::from_raw(nn.as_ptr())` unsafe for lifetime/uniqueness.
- Pointer math: `ptr.wrapping_add(n)` is always safe to compute; `ptr.add(n)` and `end.offset_from(ptr)` require staying within (or one-past) the same allocation even without dereferencing.
- Reference-free ops (avoid intermediate aliasing tags): `std::ptr::read(p)`, `write(mp, v)` (no drop of old value), `copy_nonoverlapping(src, dst, n)` vs overlapping `copy`, and `drop_in_place(p)`.

## 2. Zero-size-guarded allocation and `Pin` self-references

`GlobalAlloc::{alloc, alloc_zeroed, dealloc}` are UB on zero-sized `Layout`. Guard `len == 0` before calling the allocator (no sentinel allocation, matching `Layout` on `Drop`):

```rust
use std::{alloc::Layout, marker::PhantomPinned, pin::Pin, ptr::{addr_of, NonNull}};

pub struct AlignedBuffer { ptr: Option<NonNull<u8>>, layout: Layout }
impl AlignedBuffer {
    pub fn new(len: usize, align: usize) -> Option<Self> {
        let layout = Layout::from_size_align(len, align).ok()?;
        if len == 0 { return Some(Self { ptr: None, layout }); }
        // SAFETY: layout is valid and non-zero-sized.
        Some(Self { ptr: NonNull::new(unsafe { std::alloc::alloc_zeroed(layout) })?, layout })
    }
    pub fn as_slice(&self) -> &[u8] {
        // SAFETY: ptr came from alloc_zeroed with self.layout.
        self.ptr.map_or(&[], |p| unsafe { std::slice::from_raw_parts(p.as_ptr(), self.layout.size()) })
    }
}
impl Drop for AlignedBuffer {
    fn drop(&mut self) {
        // SAFETY: ptr was allocated once with self.layout.
        if let Some(p) = self.ptr { unsafe { std::alloc::dealloc(p.as_ptr(), self.layout) }; }
    }
}

struct SelfRef { data: String, data_ref: *const String, _pin: PhantomPinned }
impl SelfRef {
    fn new(s: String) -> Pin<Box<Self>> {
        let mut boxed = Box::pin(SelfRef { data: s, data_ref: std::ptr::null(), _pin: PhantomPinned });
        // SAFETY: PhantomPinned prevents move; addr_of! avoids conflicting shared borrow tag.
        unsafe { let this = boxed.as_mut().get_unchecked_mut(); this.data_ref = addr_of!(this.data); }
        boxed
    }
}
```

## 3. Transmute alternatives, Stacked Borrows, Clippy, and Miri

Prefer safe/explicit conversions over `transmute`: `f32::from_bits(u)`, `u32::from_ne_bytes(arr)`, `ptr as *const T`, `Box::into_raw(b)`, `i as u32`, `match`/`TryFrom` for `bool`/enums (never transmute `&'a T` -> longer `&'b T` or `Vec<T>` -> `Vec<U>`).

Stacked Borrows: every borrow pushes a tag; `&mut T` pops/invalidates tags above it; raw pointer access requires its tag to remain live (`let raw = &mut x as *mut u32; let _s = &x; unsafe { *raw }` is UB because `&x` pops the mutable raw tag).

```bash
forge clippy -- -W clippy::undocumented-unsafe-blocks -W clippy::multiple-unsafe-ops-per-block -W clippy::transmute-undefined-repr -W clippy::ptr-as-ptr
MIRIFLAGS="-Zmiri-strict-provenance" forge +nightly miri test
```

Test aliasing, zero-length `NonNull::dangling()` slice edges (observing allocator calls via an instrumented allocator/panic guard rather than field-only checks, and never executing UB inputs under Miri), and backing-store writes:

```rust
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn raw_slice_aliasing_and_zero_len() {
        let mut data = vec![1u32, 2, 3, 4];
        // SAFETY: valid 4-element Vec; index 1 in bounds.
        unsafe { std::ptr::write(data.as_mut_ptr().add(1), 7) };
        // SAFETY: data alive for slice lifetime.
        let s = unsafe { raw_slice(data.as_ptr(), data.len()) };
        assert!(std::ptr::eq(s.as_ptr(), data.as_ptr()) && s[1] == 7);
        // SAFETY: aligned dangling ptr with 0 length performs zero reads.
        assert!(unsafe { raw_slice(NonNull::<u32>::dangling().as_ptr(), 0) }.is_empty());
    }
}
```
