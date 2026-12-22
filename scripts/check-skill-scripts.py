#!/usr/bin/env python3

from __future__ import annotations

import argparse
import os
import re
import signal
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

Command = tuple[str, ...]
CPU_CHECK = (
    sys.executable,
    "plugins/dstack-performance/skills/cpu-kernel-authoring/scripts/benchmark_cpu.py",
    "--self-check",
)
SELF_CHECKS = [CPU_CHECK] + [
    (sys.executable, script, "--self-check")
    for script in (
        "plugins/dstack-core/skills/grill-core/scripts/list-pr-targets.py",
        "plugins/dstack-core/skills/grill-core/scripts/gitlab-mr.py",
        "plugins/dstack-core/skills/autowatch/scripts/provider_pacing.py",
        "plugins/dstack-core/skills/ci-fix/scripts/inspect_branch_ci.py",
        "plugins/dstack-git/skills/gate-and-merge/scripts/merge-queue.py",
    )
]

FP8_SNIPPETS = [
    "plugins/dstack-performance/skills/cpu-kernel-authoring/references/dtype_optimizations.yaml",
    "plugins/dstack-performance/skills/cpu-kernel-authoring/references/quantized_gemm_patterns.yaml",
]
FP8_CONSTANTS = ["set1_epi16(120)", "slli_epi16", ", 7)", ", 4)", "0x7F", "0x7FC0"]

FP8_KNOWN_PAIRS = {0x00: 0x0000, 0x01: 0x0000, 0x38: 0x3F80, 0x40: 0x4000, 0x7F: 0x7FC0, 0xFF: 0xFFC0}

BROKEN_PY = "def f(:\n    pass\n"
BROKEN_SH = "if [ -f x ]; then\n    echo broken\n"

_SHELL_SHEBANG = re.compile(r"^#!.*\b(?:ba|z|da|)sh\b")


def _where(path: Path) -> str:
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


def _tracked(rel_glob: str) -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", rel_glob], cwd=ROOT, capture_output=True, text=True, check=True, timeout=30
    )
    return [ROOT / line for line in out.stdout.splitlines() if line]


def python_errors(files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in files:
        try:
            compile(path.read_text(), str(path), "exec")
        except SyntaxError as e:
            errors.append(f"{_where(path)}:{e.lineno}: {e.msg}")
    return errors


def shell_errors(files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in files:
        result = subprocess.run(
            ["bash", "-n", str(path)], capture_output=True, text=True, check=False, timeout=30
        )
        if result.returncode != 0:
            first = result.stderr.strip().splitlines()[0] if result.stderr.strip() else "syntax error"
            errors.append(f"{_where(path)}: {first}")
    return errors


def offline_checks() -> list[Command]:
    checks: list[Command] = [
        ("node", "scripts/render-skill-manifests.mjs", "--self-test"),
        ("node", "scripts/check-mcp-handshake.mjs", "--self-test"),
        (sys.executable, "plugins/dstack-core/skills/compound/scripts/validate-record.py", "--self-test"),
    ]
    tests = ROOT / "scripts/tests"
    if any(tests.glob("test_*.py")):
        checks.append((sys.executable, "-m", "unittest", "discover", "-s", "scripts/tests", "-p", "test_*.py"))
    for path in sorted(tests.glob("*.mjs")):
        runner = ("node",) if path.name == "catalog.mjs" else ("node", "--test")
        checks.append((*runner, _where(path)))
    return checks


def stop_suite(child: subprocess.Popen[str]) -> None:
    if os.name != "posix":
        child.kill()
        child.wait()
        return
    try:
        os.killpg(child.pid, signal.SIGTERM)
    except ProcessLookupError:
        child.wait()
        return
    try:
        child.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        pass
    finally:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait()


def run_checks(
    commands: list[Command], label: str, timeout: int, *, optional: Command | None = None
) -> int:
    passed = failed = skipped = 0
    for command in commands:
        name = " ".join(command)
        print(f"Running {name}", flush=True)
        try:
            with subprocess.Popen(
                command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                start_new_session=os.name == "posix",
            ) as child:
                try:
                    output, _ = child.communicate(timeout=timeout)
                except (subprocess.TimeoutExpired, KeyboardInterrupt):
                    stop_suite(child)
                    raise
        except subprocess.TimeoutExpired:
            print(f"FAIL: {name} timed out after {timeout}s")
            failed += 1
            continue
        except OSError as error:
            print(f"FAIL: {name}: {error}")
            failed += 1
            continue
        if output:
            print(output.rstrip())
        if child.returncode == 0:
            passed += 1
        elif command == optional and child.returncode == 2 and output.startswith("SKIP: torch is not installed"):
            skipped += 1
        else:
            print(f"FAIL: {name} exited {child.returncode}")
            failed += 1
    print(f"{label}: executed={passed + failed} passed={passed} failed={failed} skipped={skipped}")
    return failed


def _fp8_to_bf16(b: int) -> int:
    sign = (b & 0x80) << 8
    if (b & 0x7F) == 0x7F:
        return sign | 0x7FC0
    e = (b >> 3) & 0xF
    m = b & 0x7
    if e == 0:
        return sign
    return sign | ((e + 120) << 7) | (m << 4)


def _fp8_model_errors() -> list[str]:
    if any(_fp8_to_bf16(b) != want for b, want in FP8_KNOWN_PAIRS.items()):
        return ["FP8 model contradicts the pinned hardware-verified pairs"]
    for b in range(256):
        if (b & 0x7F) == 0x7F:
            continue
        e = (b >> 3) & 0xF
        value = 0.0 if e == 0 else (1.0 + (b & 0x7) / 8.0) * 2.0 ** (e - 7)
        if b & 0x80:
            value = -value
        oracle = struct.unpack(">I", struct.pack(">f", value))[0] >> 16
        if _fp8_to_bf16(b) != oracle:
            return [f"FP8 model diverges from float oracle at 0x{b:02x}"]
    return []


_TOKEN_RE = re.compile(
    r"(?P<comment>//[^\n]*|/\*.*?\*/|/\*.*"
    r"|(?<![^\s])#[^\n]*)"
    r"|(?P<quoted>\"(?:\\[^\n]|[^\"\\\n])*\"|'(?:\\[^\n]|[^'\\\n])*')"
    r"|(?P<hex>(?<![\w'])0[xX](?P<digits>[0-9A-Fa-f](?:'?[0-9A-Fa-f])*)"
    r"(?:[uU](?:ll|LL|[lLzZ])?|(?:ll|LL|[lLzZ])[uU]?)?(?![\w']))",
    re.DOTALL,
)


def _scan_fp8_snippet(text: str) -> tuple[str, set[int]]:
    parts: list[str] = []
    hex_values: set[int] = set()
    pos = 0
    for match in _TOKEN_RE.finditer(text):
        parts.append(text[pos : match.start()])
        if match.group("hex") is not None:
            parts.append(match.group())
            hex_values.add(int(match.group("digits").replace("'", ""), 16))
        else:
            parts.append(" ")
        pos = match.end()
    parts.append(text[pos:])
    return "".join(parts), hex_values


def _fp8_constant_errors(paths: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in paths:
        text, hex_values = _scan_fp8_snippet(path.read_text())
        for constant in FP8_CONSTANTS:
            if constant[:2].lower() == "0x":
                found = int(constant, 16) in hex_values
            else:
                found = constant in text
            if not found:
                errors.append(f"{_where(path)}: FP8 conversion lost the constant '{constant}'")
    return errors


def fp8_reference_errors() -> list[str]:
    return _fp8_model_errors() + _fp8_constant_errors([ROOT / rel for rel in FP8_SNIPPETS])


def _python_files() -> list[Path]:
    return [p for p in _tracked("plugins/**/*.py") + _tracked("scripts/*.py") if p.exists()]


def _shell_files() -> list[Path]:
    candidates = set(_tracked("plugins/**/scripts/*") + _tracked("plugins/**/*.sh"))
    return sorted(
        p
        for p in candidates
        if p.exists() and p.is_file() and (p.suffix == ".sh" or _SHELL_SHEBANG.match(p.read_text()))
    )


def run_gate(timeout: int) -> int:
    py_files = _python_files()
    sh_files = _shell_files()

    failures = (
        python_errors(py_files)
        + shell_errors(sh_files)
        + fp8_reference_errors()
    )
    failed = run_checks(SELF_CHECKS, "self-checks", timeout, optional=CPU_CHECK)
    for f in failures:
        print(f"  {f}")
    print(f"checked {len(py_files)} python files, {len(sh_files)} shell scripts")
    if failures or failed:
        print("FAIL")
        return 1
    print("PASS")
    return 0


def run_self_test() -> int:
    def _path_forms(path: Path) -> tuple[str, ...]:
        forms = [str(path)]
        try:
            relative = str(path.relative_to(ROOT))
        except ValueError:
            return tuple(forms)
        if relative not in forms:
            forms.append(relative)
        return tuple(forms)

    def _is_single_loss(found: list[str], path: Path, constant: str) -> bool:
        suffix = f": FP8 conversion lost the constant '{constant}'"
        return len(found) == 1 and any(found[0] == f"{form}{suffix}" for form in _path_forms(path))

    with tempfile.TemporaryDirectory() as td:
        bad_py = Path(td) / "broken.py"
        bad_py.write_text(BROKEN_PY)
        bad_sh = Path(td) / "broken"
        bad_sh.write_text("#!/usr/bin/env bash\n" + BROKEN_SH)
        valid = Path(td) / "valid.yaml"
        snippet = (
            "conversion: |\n"
            "  bias = _mm512_set1_epi16(120)\n"
            "  exp = _mm512_slli_epi16(x, 7)\n"
            "  mant = _mm512_slli_epi16(x, 4)\n"
            "  mask = _mm512_and_si512(x, 0x7F)\n"
            "  nan = _mm512_set1_epi16(0x7FC0)\n"
        )
        valid.write_text(snippet)
        model_errors = _fp8_model_errors()
        if model_errors:
            print(f"FAIL: FP8 numeric model: {model_errors[0]}")
            return 1
        clean_errors = _fp8_constant_errors([valid])
        if clean_errors:
            print(f"FAIL: valid FP8 snippet carrying all six constants was flagged: {clean_errors}")
            return 1
        variant = Path(td) / "variant.yaml"
        for mask, nan in (
            ("0x7Fu", "0x7fc0u"),
            ("0X007fUL", "0X7Fc0LL"),
            ("0x7Fll", "0x7FC0z"),
            ("0x7Fzu", "0x7FC0lu"),
            ("0x7'F", "0x7F'C0"),
        ):
            variant.write_text(snippet.replace("0x7FC0", nan).replace("0x7F", mask, 1))
            found = _fp8_constant_errors([variant])
            if found:
                print(f"FAIL: valid FP8 spellings {mask!r}/{nan!r} were flagged: {found}")
                return 1
        variant.write_text(snippet.replace("conversion: |\n", "conversion: |\n  #define FP8_MASK 0x7F\n").replace("0x7F)", "FP8_MASK)"))
        found = _fp8_constant_errors([variant])
        if not _is_single_loss(found, variant, "0x7F"):
            print(f"FAIL: FP8 mask present only in an indented #define comment was not flagged: {found}")
            return 1
        variant.write_text("#define FP8_MASK 0x7F\n" + snippet.replace("0x7F)", "FP8_MASK)"))
        found = _fp8_constant_errors([variant])
        if not _is_single_loss(found, variant, "0x7F"):
            print(f"FAIL: FP8 mask present only in a top-level YAML #define was not flagged: {found}")
            return 1
        variant.write_text(snippet.replace("0x7F)", '"// /*", 0x7F)'))
        found = _fp8_constant_errors([variant])
        if found:
            print(f"FAIL: FP8 mask after comment markers inside a string literal was flagged: {found}")
            return 1
        variant.write_text(snippet.replace("0x7F)\n", '"open\n0x7F)\n') + '"close')
        found = _fp8_constant_errors([variant])
        if found:
            print(f"FAIL: FP8 mask after an unterminated quote on the previous line was flagged: {found}")
            return 1
        for bad_mask in ("0x7FC0", "0x7FF", "0x7", "0x7Fuu", "0x7Flll", "0x7FLl", "0x7Fzl", "0x7Fx", "x0x7F", "0x7Ffoo", "0x7F'C0", "0x7F'", "0x7''F", "0x'7F"):
            variant.write_text(snippet.replace("0x7F", bad_mask, 1))
            found = _fp8_constant_errors([variant])
            if not _is_single_loss(found, variant, "0x7F"):
                print(f"FAIL: invalid FP8 mask {bad_mask!r} was not flagged for {variant}: {found}")
                return 1
        for replacement in ("// 0x7F", "/* 0x7F */", '"0x7F"', "'0x7F'", "# 0x7F", r'"\" 0x7F"'):
            variant.write_text(snippet.replace("0x7F)", f")  {replacement}", 1))
            found = _fp8_constant_errors([variant])
            if not _is_single_loss(found, variant, "0x7F"):
                print(f"FAIL: FP8 mask present only in {replacement!r} was not flagged for {variant}: {found}")
                return 1
        variant.write_text(snippet.replace("0x7F)", ")", 1) + "/* 0x7F")
        found = _fp8_constant_errors([variant])
        if not _is_single_loss(found, variant, "0x7F"):
            print(f"FAIL: FP8 mask present only in an unterminated block comment was not flagged for {variant}: {found}")
            return 1
        for bad_nan in ("0x7F", "0x7FC", "0x7FC00", "0x7FC0uu", "0x7FC0x", "0x7F'C00"):
            variant.write_text(snippet.replace("0x7FC0", bad_nan))
            found = _fp8_constant_errors([variant])
            if not _is_single_loss(found, variant, "0x7FC0"):
                print(f"FAIL: invalid FP8 NaN constant {bad_nan!r} was not flagged for {variant}: {found}")
                return 1
        py_errors = python_errors([bad_py])
        if len(py_errors) != 1 or not any(
            py_errors[0].startswith(f"{form}:1: ") for form in _path_forms(bad_py)
        ):
            print(f"FAIL: planted python syntax error was not flagged: {py_errors}")
            return 1
        sh_errors = shell_errors([bad_sh])
        if len(sh_errors) != 1 or not any(
            sh_errors[0].startswith(f"{form}: ") for form in _path_forms(bad_sh)
        ):
            print(f"FAIL: planted shell syntax error was not flagged: {sh_errors}")
            return 1
        omitted_yaml = Path(td) / "omitted.yaml"
        for constant in ("set1_epi16(120)", "slli_epi16", ", 7)", ", 4)", "0x7F", "0x7FC0"):
            if constant.startswith("0x"):
                omitted = re.sub(rf"{re.escape(constant)}(?![\w'])", "", snippet)
            else:
                omitted = snippet.replace(constant, "")
            omitted_yaml.write_text(omitted)
            found = _fp8_constant_errors([omitted_yaml])
            if not _is_single_loss(found, omitted_yaml, constant):
                print(f"FAIL: omitting FP8 constant '{constant}' was not flagged "
                      f"for {omitted_yaml}: {found}")
                return 1
        print("PASS: every planted defect was flagged")
        return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--offline", action="store_true", help="Run local regression suites without the live MCP probe")
    mode.add_argument("--cpu", action="store_true", help="Require the PyTorch comparator to run and pass")
    parser.add_argument("--timeout", type=int, default=120, help="Maximum seconds per self-check or suite")
    args = parser.parse_args()
    if not 1 <= args.timeout <= 3600:
        parser.error("--timeout must be between 1 and 3600 seconds")
    if args.offline:
        return int(bool(run_checks(offline_checks(), "offline suites", args.timeout)))
    if args.cpu:
        return run_checks([CPU_CHECK], "CPU comparator", args.timeout)
    try:
        if args.self_test:
            return run_self_test()
        return run_gate(args.timeout)
    except (subprocess.SubprocessError, OSError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
