# strace and ltrace recipes

Verified against `strace 6.19` and `ltrace 0.7.91`. Tracing is strictly observational: report failing syscalls/errnos and treat any system/config repair as a separately authorized step.

## 1. Filter classes, failure flags, and detail/profile options

`-e` qualifiers: `trace=` (syscalls or `%class`), `signal=`, `read=FD`/`write=FD` (`all`), `abbrev=`, `raw=`, `escape=`.
- Classes: `%file` (`openat`, `stat`, `access`, `rename`, `unlink`), `%process` (`clone`, `execve`, `exit_group`, `wait4`), `%signal`, `%desc` (`close`, `dup`, `pipe2`, `fcntl`), `%network` (`socket`, `bind`, `connect`, `accept`, `sendto`), `%memory` (`mmap`, `mprotect`, `munmap`, `brk`), `%creds` (`setuid`, `setgid`, `capget`, `prctl`).
- Return filtering: `-Z` (`--failed-only`) prints only `-1 ERRNO` failures (hiding later successful retries, so drop `-Z` when search order matters); `-z` prints only successes.
- Flags: `-f` (follow forks/threads with `[pid N]`), `-ff -o FILE` (per-pid `FILE.pid`), `-p PID` (attach), `-s LEN` (string length), `-v` (full structs), `-x`/`-xx` (hex strings), `-y` (print fd paths like `3</etc/passwd>`), `-k` (caller stack trace), `-i` (instruction pointer), `-r` (relative delta), `-t`/`-tt` (wall clock / microseconds), `-T` (syscall duration), `-a COL`, `-o FILE`, `-q` (quiet attach), `-u USER`.
- Summary profile: `strace -c -f [-w]` (`-w` measures wall time instead of kernel time; inspect `errors` for retry storms before `usecs/call` for blocking stalls).

## 2. Errno lookup and common false readings

| Errno | Meaning | First trace check |
|---|---|---|
| `ENOENT` / `ENOTDIR` / `EISDIR` | Missing path/lib; non-dir component; dir opened for file write | Exact path/flags and final search-order probe (`ENOENT` probes before a hit are normal) |
| `EACCES` / `EPERM` / `EROFS` | Mode/ACL refusal; capability/policy/seccomp; read-only mount | `-y` fd path, `openat` flags, preceding `%creds` calls |
| `ELOOP` / `EXDEV` | Symlink loop; cross-filesystem `rename`/`linkat` | `readlink` chain; source vs target mount |
| `ENOEXEC` | Wrong arch or bad `#!` interpreter | `execve` binary and interpreter path |
| `ENOMEM` / `ENOSPC` | Mapping/heap refused; disk/quota full | `mmap`/`brk` + `prlimit64`; `-y` write target |
| `EAGAIN`/`EWOULDBLOCK` / `EINPROGRESS` / `EINTR` | Non-blocking retry / connect in flight / signal-interrupted restart | Usually normal; check subsequent `epoll_wait`/`poll`/`getsockopt(SO_ERROR)` or restarted call |
| `ECONNREFUSED` / `ETIMEDOUT` / `EADDRINUSE` / `EPIPE` | No listener; connect/IO timeout; port bound; closed peer | `sockaddr`, `-T` elapsed time, prior `bind`, `SIGPIPE` |
| `ESRCH` | Missing target PID | `kill`/`wait4` pid argument |

 Pitfalls: missing syscall in trace -> check filter, `-f`, vDSO (`clock_gettime` bypasses kernel), or buffered stdio not yet flushed; short `read` on pipe/socket -> normal framing; `SIGSYS`/`SIGKILL` at end -> external seccomp/OOM witness, not necessarily the last syscall crashing; `read` on deleted file -> opened pre-`unlink` (`-y` shows `(deleted)`); relative `openat` -> resolve against `dirfd` (`-y`).

## 3. Permissions, containers, and ltrace PLT limits

- `ptrace` permissions: attaching `-p PID` requires matching uid + dumpable target or `CAP_SYS_PTRACE`, plus `/proc/sys/kernel/yama/ptrace_scope` (`1` = ancestor only, `2` = admin, `3` = disabled). Container tracing requires `--cap-add=SYS_PTRACE` (or K8s `securityContext.capabilities.add: ["SYS_PTRACE"]`) and a permissive seccomp profile; verify with `strace -o /dev/null true`. Tracer attach denial (`PTRACE_ATTACH: Operation not permitted`) prints on stderr before any trace line, distinct from tracee `EACCES`.
- `ltrace` grammar (`{[+-][sym][@lib]}` globs): `ltrace -e 'malloc+calloc+free-@libc.so*' ./myapp` or `ltrace -l 'libssl.so*' ./myapp`. Sees only dynamic PLT stub crossings (misses static binaries, inlined/intra-DSO calls, function pointers, direct syscalls, and vDSO; cross-check with `dynamic-linking`, `elf-inspection`, and `strace`).

## 4. Atomic-publication proof rules (supplied trace evidence)

Claim only syscalls/returns actually present in the trace (filtered/untraced steps are unproven, not absent):
1. Full crash-durable atomic sequence (each returning `0` on the same filesystem, or `EXDEV` fails): create temp file in target directory (`openat` temp path or `O_TMPFILE`) -> write full payload -> `fsync`/`fdatasync(fd)` -> `close(fd)` -> `rename`/`renameat`/`renameat2` onto target -> `fsync(dirfd)`.
2. `rename` without prior file `fsync` + post-rename directory `fsync` proves in-cache atomic visibility only, not crash durability. Opening target with `O_TRUNC` in place is non-atomic. State exact observed primitives (`RENAME_EXCHANGE`, `linkat`+`unlink`) without over-generalizing.

## 5. Fast diagnostic commands

```bash
# Startup / missing file or shared library
strace -f -e trace=execve ./myapp
strace -f -Z -e trace=%file ./myapp
strace -e trace=openat ./myapp 2>&1 | grep -o '"[^"]*"'

# Network & DNS
strace -f -s 256 -e trace=%network ./myapp
strace -f -e trace=openat,connect,sendto,recvfrom ./myapp 2>&1 | grep -E 'resolv|:53'

# Permissions, memory limits, and caller stack / GDB catch
strace -f -Z -e trace=%file,%creds ./myapp
strace -e trace=mmap,getrlimit,setrlimit,prlimit64 ./myapp
strace -k -Z -e trace=openat ./myapp   # or in gdb: catch syscall openat -> run -> bt

# Library calls
ltrace -e 'fopen+fclose+fread+fwrite' -s 256 ./myapp
ltrace -e 'dlopen+dlsym+dlclose' ./myapp
```
