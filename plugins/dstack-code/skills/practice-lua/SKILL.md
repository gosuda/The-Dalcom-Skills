---
name: practice-lua
description: 'Use when writing, reviewing, or refactoring Lua code, tests, or rockspecs. Not for build tooling or editor setup.'
---

# Lua practice

Grounded against Lua `5.5.1`, StyLua `2.7.0`, `selene` `0.33.0`, `lua-language-server` `3.19.2`, `busted` `2.3.0`, and Teal `0.24.8` (2026-12-12/22). Read `*.rockspec`, `.luarc.json` (`runtime.version`), `stylua.toml`, `selene.toml`, `.busted`, and `luarocks.lock` first—never raise pins or emit Lua 5.5 syntax on `< 5.5` runtimes. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `stylua --check .` (verify it preserves Lua 5.5 `global` lines); `selene` `0.33.0` (`selene.toml` `std` + `[lints]`) over `luacheck`; Teal `tl check` (`.tl` strict + `.lua` lax) alongside `lua-language-server`; `busted` (`*_spec.lua`, parameterized property tests) over unmaintained `lua-quickcheck`.

## Lua 5.5 changes & invariants

| Area | Stale | Current | Since |
|---|---|---|---|
| Globals & loops | Bare `count = 0`; undeclared names alongside a `global` declaration; mutating numeric `for i = 1, n` var | `global count = 0` (`global` is reserved in 5.5 and voids implicit `global *` in that block—declare every name `local`/`global`); copy `local j = i` | 5.5 |
| Errors, GC, tables & `__gc` | `error(nil)` sentinel; `collectgarbage("incremental", pause, stepmul)`; `t[#t + 1]` loop when size is known; setting `mt.__gc` after `setmetatable(t, mt)` | String errors (`error(nil)` becomes a string in 5.5); `collectgarbage("param", "pause", 200)`; `table.create(n)`; assign `mt.__gc = f` before `setmetatable` (finalizers cannot yield and warn on error) | All / 5.5 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts:

```sh
timeout 120 stylua --check . && timeout 180 selene .
timeout 180 lua-language-server --check=. --checklevel=Warning
timeout 120 sh -c 'find . -name "*.tl" -print0 | xargs -0 -r -n1 tl check' && timeout 300 busted
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
