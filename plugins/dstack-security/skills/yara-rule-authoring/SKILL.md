---
name: yara-rule-authoring
description: 'Use when writing, reviewing, optimizing, validating, or migrating YARA or YARA-X malware-detection rules, including CRX or DEX rules. Not for network IDS or memory-forensics rules.'
disable-model-invocation: true
---

# YARA-X rule authoring

Author, optimize, or migrate fast, zero-false-positive YARA-X malware detection rules (`{CATEGORY}_{PLATFORM}_{FAMILY}_{VARIANT}_{DATE}`, e.g., `MAL_Win_Emotet_Loader_Jan25` across `MAL_|HKTL_|WEBSHELL_|EXPL_|SUSP_|GEN_` and `Win_|Lnx_|Mac_|Android_|CRX_`, with `description` starting `"Detects"`, `author`, `reference`, `date`). Write only local `.yar` rule files, reporting syntax, format, atom quality, positive-sample recall, goodware FP count, timing, and skipped checks as separate signals (consult `references/branches.md` for rule reviews, legacy YARA migration, `crx`/`dex` modules, and structural pivots).

## Atom filtering, short-circuit conditions, and `yr` validation

1. Target unpacked payloads or packers directly when entropy `>7.0`. Extract candidates across multiple variants (`yarGen.py --excludegood`, `floss`), rejecting `<4`-byte strings, repeated bytes (`0000`, `9090`), speculative `nocase`/`wide`, standalone common APIs (`VirtualAlloc`), and OS paths (`C:\Windows\`). Prefer hex (+ `??` wildcards) for fixed bytes, 4+-byte literal-anchored regex with bounded `.{0,30}` quantifiers (never `.*`), `<=6` family-specific indicators (mutexes > C2 paths > stack/error strings), and `$a*`/`$b*`/`$c*` confidence groups (YARA-X `private` v1.3+, `// suppress: slow_pattern` v1.4+, `10_000_000` v1.5+, `$_unused`).
2. Keep conditions `<=5` lines ordered cheap-first: `filesize <` (mandatory on `for all i in (1..#a)` loops) -> endian-verified magic bytes (`uint16(0) == 0x5A4D` PE, `uint32(0) == 0x04034B50` ZIP/OOXML, `uint32(0) == 0xFEEDFACF` / `uint32be(0) == 0xCAFEBABE` Mach-O; verify on 1 known sample) -> grouped strings -> modules (`pe`/`crx`/`lnk`/`dex` only when `uintNN` cannot answer).
3. Run `yr check rule.yar` (never relying on `--relaxed-re-syntax` for final pass) and `yr fmt --check rule.yar` (`yr fmt -w`), audit atoms/bounds manually, and benchmark `time yr scan -s rule.yar corpus/` against positive variants (`<50%` recall = too narrow) and goodware (`0` hits required; `1-2` tighten, `3-5` swap indicators, `6+` restart), disclosing any unavailable corpus/tool separately.
