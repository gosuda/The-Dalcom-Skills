---
name: dynamic-linking
description: 'Use when debugging shared library load failures, setting RPATH or RUNPATH, applying soname versioning, writing dlopen plugins, or intercepting with LD_PRELOAD. Not for static archives.'
---

# Dynamic linking

Build, inspect, and debug Linux ELF shared libraries (`ld.so`, `SONAME`, `RUNPATH`/`$ORIGIN`, `dlopen`/`dlsym`, `LD_PRELOAD`, hidden symbol visibility). Local `.so`/symlink/source writes only (`ldconfig` updates `/etc/ld.so.cache` only when root is available; consult `references/ld-rpath-soname.md` for search-order edge cases, relocatable `$ORIGIN` trees, and version scripts; static archives stay out of scope).

## SONAMEs, RUNPATH, `dlopen`, interposition, and visibility

1. Build PIC + SONAME + symlinks: `gcc -fPIC -c src/mylib.c -o mylib.o && gcc -shared -Wl,-soname,libmylib.so.1 mylib.o -o libmylib.so.1.2.3 && ln -sf libmylib.so.1.2.3 libmylib.so.1 && ln -sf libmylib.so.1 libmylib.so` (verify via `readelf -d`). For in-scope workspaces, cut over all callers atomically to breaking ABI changes; bump major `SONAME` (`libmylib.so.2`) while keeping `.so.1` installed strictly when out-of-scope precompiled binaries still depend on the old ABI.
2. Search order (`DT_RPATH` if no `DT_RUNPATH` -> `LD_LIBRARY_PATH` [ignored on setuid] -> `DT_RUNPATH` -> `/etc/ld.so.cache` -> `/lib`,`/usr/lib`): prefer relocatable `RUNPATH` via `-Wl,-rpath,'$ORIGIN/../lib' -Wl,--enable-new-dtags` (inspect with `readelf -d`, `ldd -v`, `LD_DEBUG=libs`; rewrite existing binaries with `patchelf --set-rpath` when `chrpath -r` lacks padding; note transitive `.so` deps need their own `RUNPATH`).
3. Runtime plugins & `LD_PRELOAD`: open plugins with `dlopen(path, RTLD_NOW | RTLD_LOCAL)`, call `dlerror()` before `dlsym` and check `dlerror()` afterward (`-ldl` needed only pre-glibc 2.34), and release with `dlclose`. Interpose non-setuid calls via `-shared -fPIC` + `dlsym(RTLD_NEXT, "sym")` under `LD_PRELOAD=./hook.so`.
4. Symbol hygiene: compile `-fvisibility=hidden` with explicit `__attribute__((visibility("default")))` or `--version-script=mylib.map` (`local: *;`), confirming via `nm -D --defined-only` that only public symbols export.

Return `readelf -d` (`SONAME`/`RUNPATH`), `nm -D`, `ldd -v`, or `LD_DEBUG=libs` evidence proving load/symbol resolution.
