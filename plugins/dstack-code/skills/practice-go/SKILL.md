---
name: practice-go
description: 'Use when writing, reviewing, or refactoring Go code, or settling a design question about errors, concurrency, modules, or tests. Not for other languages or repository and CI setup.'
---

# Go practice

Grounded against Go `1.27.5` (2026-12-12). Respect `go.mod`/`go.work` (`go` + `toolchain` lines), `.golangci.yml`, `gglint.toml`, `Makefile`/`justfile`, and CI pins first—never raise `go` lines/deps unasked or emit stdlib symbols newer than the file's `go` line (`go test` runs `stdversion` vet automatically in 1.27). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `gglint` (`go vet -vettool`, `gglint.toml`) over `golangci-lint` v2 / `staticcheck`; `rapid` (shrinking typed generators) over `testing/quick`; `encoding/json/v2` (rejects bad UTF-8 + duplicate keys; uses `embed` tag instead of `inline`) at new strict JSON boundaries.

## Go 1.25 -> 1.27 changes

| Avoid (stale) | Write instead | Since |
|---|---|---|
| `wg.Add(1)` + `go func() { defer wg.Done(); ... }()` | `wg.Go(func() { ... })` | 1.25 |
| `time.Sleep` in concurrency tests / `httptest.NewServer` in bubbles | `testing/synctest` fake-clock bubble + in-memory `httptest.NewTestServer` (1.27) | 1.25 / 1.27 |
| Free-form `t.Log` / manual goroutine-dump leak hunting | `t.Attr("key", val)` (1.25); `goroutineleak` `pprof` profile (1.27) | 1.25 / 1.27 |
| `fmt.Sprintf("%s:%d", h, p)` (`hostport` vet) | `net.JoinHostPort(h, p)` | 1.25 |
| `ptrTo(v)` helper / `var e *T; errors.As(err, &e)` / `%w` wrapping `*E` when `E` implements `error` | `new(expr)` (1.26); `errors.AsType[*T](err)` (1.26); wrap value `E` (1.27 vet) | 1.26 / 1.27 |
| Package-level generic helpers / `LastIndex` slice / shallow `*url.URL` copy / `google/uuid` / `io.Copy(io.Discard, resp.Body)` | Generic methods on types (non-interface); `strings.CutLast`; `u.Clone()` / `url.Values.Clone()`; stdlib `uuid`; `defer resp.Body.Close()` alone | 1.27 |
| `go tool doc`, `asynctimerchan=1`, hand-picked `go mod init` version, manual idiom upgrades, `golangci-lint` v1 `disable-all` | `go doc pkg@ver -ex` (1.26), unbuffered timers only (1.27), `go mod edit -go=...` + `go mod tidy` block merge, `go fix ./...` (`atomictypes`, `embedlit`, `slicesbackward`, `unsafefuncs`), `golangci-lint` `version: "2"` (`linters.default: none`, `formatters:`) | 1.26..1.27 / v2 |

## Verify and failure diagnosis

Consent or credential-free sandbox required on untrusted checkouts. Prefer `just check` / `make test`, else:

```sh
timeout 300 go build ./... && timeout 120 go vet ./... && timeout 60 sh -c 'test -z "$(gofmt -l .)"'
timeout 300 gglint run -format agent ./... && timeout 600 go test -race -shuffle=on -count=1 ./... && timeout 300 govulncheck ./...
```

(`gofmt` 1.27 updated column alignment; `-race` is unsupported on `{freebsd,windows}/arm64`.)

- `gglint` exit codes: require `0` (never infer clean from empty stdout); `1` = findings, `2` = config/usage error, `3` = package-load/analyzer failure. Preserve `gglint.toml` rules (`typecheck` is unsuppressible; pass `-fix` only when edits are authorized).
- Build/env traps: verify `go version -m <bin>` and `GOBIN` (install missing pinned tools into scratch `GOBIN` prepended to `PATH`); on `VCS status: exit status 128`, check ancestor `.git` dirs + `df -h`/`df -i` and point `TMPDIR`/`GOTMPDIR` to writable scratch outside `HOME`/repos without `-buildvcs=false`; isolate subshell `HOME` overrides so `GOCACHE`/`GOMODCACHE` stay intact; drop broken local `replace` paths via `go mod edit -dropreplace` + `go get mod@ver`; in Go toolchain trees (`src/`), verify `zdefaultcc.go` bare `DefaultCC` and `zbootstrap.go` `DefaultCGO_ENABLED == ""` under `GOENV=off GOTOOLCHAIN=local` and run `TestScript` with `-count=1`.

## References

Start with `references/index.md` (200+ topic router) or load specific chapters under `references/{practices,common-failures,modern-go,concurrency,errors-and-resilience,networking,http-and-apis,api-design,mcp-and-agents,database,encoding-and-serialization,event-driven,testing,testing-advanced,debugging-and-diagnostics,performance,internals,data-structures-and-caching,project-patterns,design-patterns,advanced-patterns,cli-and-config,style-synthesis,modules-and-dependencies,supply-chain-security,ecosystem-and-tooling,migration-guides,gglint,security,cloud-native,observability,file-io,platform-and-build,cgo-and-interop,wasm-and-embedded,ebpf,distributed-systems,ai-ml-beyond-llm,advanced-resources,versions-and-sources}.md`.
