#!/usr/bin/env python3

import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SELF_CHECKS = [
    ("plugins/dstack-performance/skills/cpu-kernel-authoring/scripts/benchmark_cpu.py", 2),
    ("plugins/dstack-core/skills/grill-core/scripts/list-pr-targets.py", None),
    ("plugins/dstack-core/skills/grill-core/scripts/gitlab-mr.py", None),
    ("plugins/dstack-core/skills/autowatch/scripts/provider_pacing.py", None),
    ("plugins/dstack-core/skills/ci-fix/scripts/inspect_branch_ci.py", None),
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
        ["git", "ls-files", rel_glob], cwd=ROOT, capture_output=True, text=True, check=True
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
            ["bash", "-n", str(path)], capture_output=True, text=True, check=False
        )
        if result.returncode != 0:
            first = result.stderr.strip().splitlines()[0] if result.stderr.strip() else "syntax error"
            errors.append(f"{_where(path)}: {first}")
    return errors


def self_check_errors() -> list[str]:
    errors: list[str] = []
    for rel, skip_rc in SELF_CHECKS:
        result = subprocess.run(
            [sys.executable, str(ROOT / rel), "--self-check"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT,
        )
        if result.returncode == skip_rc:
            print(f"  self-check skipped (heavyweight import missing): {rel}")
        elif result.returncode != 0:
            tail = (result.stdout + result.stderr).strip().splitlines()
            detail = tail[-1] if tail else f"exit {result.returncode}"
            errors.append(f"{rel}: {detail}")
    return errors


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


def _contains_fp8_constant(text: str, constant: str) -> bool:
    if constant.startswith("0x"):
        return re.search(rf"(?<!\w){re.escape(constant)}(?!\w)", text) is not None
    return constant in text


def _fp8_constant_errors(paths: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in paths:
        text = path.read_text()
        for constant in FP8_CONSTANTS:
            if not _contains_fp8_constant(text, constant):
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


def run_gate() -> int:
    py_files = _python_files()
    sh_files = _shell_files()

    failures = (
        python_errors(py_files)
        + shell_errors(sh_files)
        + self_check_errors()
        + fp8_reference_errors()
    )
    for f in failures:
        print(f"  {f}")
    print(f"checked {len(py_files)} python files, {len(sh_files)} shell scripts, {len(SELF_CHECKS)} self-checks")
    if failures:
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
            "  mant = _mm512_srli_epi16(x, 4)\n"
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
            omitted_yaml.write_text(snippet.replace(constant, "", 1))
            found = _fp8_constant_errors([omitted_yaml])
            suffix = f": FP8 conversion lost the constant '{constant}'"
            if len(found) != 1 or not any(
                found[0] == f"{form}{suffix}" for form in _path_forms(omitted_yaml)
            ):
                print(f"FAIL: omitting FP8 constant '{constant}' was not flagged "
                      f"for {omitted_yaml}: {found}")
                return 1
        print("PASS: every planted defect was flagged")
        return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return run_self_test()
    return run_gate()


if __name__ == "__main__":
    sys.exit(main())
