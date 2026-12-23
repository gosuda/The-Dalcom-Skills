#!/usr/bin/env python3
"""Trial Tree State Manager for iterative CPU kernel optimization.

Manages a tree of optimization trials for each kernel, tracking parent-child
relationships, strategies, correctness, and speedup results. Supports
branching back to the best ancestor when a trial regresses.

Usage:
    python scripts/trial_manager.py init <kernel_name> <baseline_file>
    python scripts/trial_manager.py save <kernel_name> <trial_dir> --parent <parent_id> --strategy "description"
    python scripts/trial_manager.py result <kernel_name> <trial_id> --correctness <pass|fail> --speedup <float> --baseline_us <float> --kernel_us <float>
    python scripts/trial_manager.py status <kernel_name>
    python scripts/trial_manager.py best <kernel_name>
    python scripts/trial_manager.py baseline-us <kernel_name>
    python scripts/trial_manager.py finalize <kernel_name> <output_dir>
    python scripts/trial_manager.py measure <kernel_name> <output_dir> --kernel-package my_kernel --op my_kernel.forward
"""

import argparse
import hashlib
import json
import math
import os
import shlex
import subprocess
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

TRIALS_DIR = os.path.join(os.getcwd(), "trials")
OUTPUT_DIR = os.path.join(os.getcwd(), "output")


def _checked_name(kernel_name):
    """A kernel name is one directory component inside trials/."""
    trials_real = Path(TRIALS_DIR).resolve()
    candidate = (Path(TRIALS_DIR) / kernel_name).resolve()
    if (
        kernel_name in ("", ".", "..")
        or os.sep in kernel_name
        or (os.altsep and os.altsep in kernel_name)
        or not candidate.is_relative_to(trials_real)
    ):
        print(
            f"Error: Kernel name '{kernel_name}' must be a single directory name under trials/.",
            file=sys.stderr,
        )
        sys.exit(1)


def _state_path(kernel_name):
    _checked_name(kernel_name)
    return os.path.join(TRIALS_DIR, kernel_name, "state.json")


def _trial_dir(kernel_name):
    _checked_name(kernel_name)
    return os.path.join(TRIALS_DIR, kernel_name)


def _overlaps_trial_store(source):
    """True when copying source would copy the trial store into itself."""
    src = Path(source).resolve()
    store = Path(TRIALS_DIR).resolve()
    return src == store or src in store.parents or store in src.parents


def _escaping_symlinks(source):
    """Symlinks under source whose text stops being valid once the tree is copied elsewhere.

    Only a relative link that stays inside source by path arithmetic alone survives
    relocation; an absolute link keeps pointing at the original tree, and a relative
    link that walks out of source (even if it resolves back in) depends on it.
    """
    root = os.path.abspath(source)
    real_root = os.path.realpath(source)

    def _stays_inside(dirpath, text):
        """True if the symlink text stays inside source by path arithmetic alone."""
        if os.path.isabs(text):
            return False
        # Resolution can leave through a nested symlink even when the text alone does not.
        resolved = os.path.realpath(os.path.join(dirpath, text))
        if os.path.commonpath([real_root, resolved]) != real_root:
            return False
        rel = os.path.relpath(os.path.abspath(dirpath), root)
        depth = 0 if rel == os.curdir else len(rel.split(os.sep))
        for part in text.split("/"):
            if part == "..":
                depth -= 1
                if depth < 0:
                    return False
            elif part not in ("", "."):
                depth += 1
        return True

    escaping = []
    for dirpath, dirnames, filenames in os.walk(source):
        for name in dirnames + filenames:
            link = os.path.join(dirpath, name)
            if os.path.islink(link) and not _stays_inside(dirpath, os.readlink(link)):
                escaping.append(link)
    return escaping


def _positive(value: object) -> bool:
    return type(value) in (int, float) and 0 < value <= sys.float_info.max


def _validate_state(state: dict[str, Any], kernel_name: str) -> None:
    """Rebuild derived fields from the same validated measurements on read and write."""
    trials = state["trials"]
    best = state.get("best_trial")
    if best is not None and (not isinstance(best, str) or best not in trials):
        raise ValueError(f"Unknown best trial {best!r} for {kernel_name}")
    cache = state.get("baseline_us")
    if cache is not None and (
        not isinstance(cache, list) or not cache or not all(map(_positive, cache))
    ):
        raise ValueError("Cached baseline timings must be finite and positive")

    winner = None
    for tid, trial in trials.items():
        if not re.fullmatch(r"t[0-9]+", tid) or trial.get("dir") != tid:
            raise ValueError(f"Invalid trial id or directory for {tid!r}")
        for key in ("speedup", "baseline_us", "kernel_us"):
            if trial.get(key) is not None and not _positive(trial[key]):
                raise ValueError(f"{tid} {key} must be finite and positive")
        correctness = trial.get("correctness")
        if correctness not in (None, "pass", "fail"):
            raise ValueError(f"{tid} has invalid correctness")
        measured = trial.get("baseline_us") is not None and trial.get("kernel_us") is not None
        if measured:
            ratio = trial["baseline_us"] / trial["kernel_us"]
            if not _positive(ratio):
                raise ValueError(f"{tid} has an invalid timing ratio")
            supplied = trial.get("speedup")
            if supplied is not None and not math.isclose(supplied, ratio, rel_tol=0, abs_tol=0.005 + math.ulp(ratio)):
                raise ValueError(f"{tid} speedup conflicts with the measured timings")
            trial["speedup"] = ratio
        if correctness == "fail":
            trial["status"] = "failed"
        elif correctness == "pass" and measured:
            trial["status"] = "completed"
            if winner is None or trial["speedup"] > trials[winner]["speedup"]:
                winner = tid
        elif correctness is not None or any(trial.get(k) is not None for k in ("speedup", "baseline_us", "kernel_us")):
            trial["status"] = "partial"
        else:
            trial["status"] = "saved"
    state["best_trial"] = winner


def _load_state(kernel_name):
    path = _state_path(kernel_name)
    if not os.path.exists(path):
        print(f"Error: No trial tree found for '{kernel_name}'. Run 'init' first.", file=sys.stderr)
        sys.exit(1)
    with open(path) as f:
        state = json.load(f)
    _validate_state(state, kernel_name)
    return state


def _save_state(kernel_name: str, state: dict[str, Any]) -> None:
    _validate_state(state, kernel_name)
    path = Path(_state_path(kernel_name))
    stream = tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            json.dump(state, stream, indent=2, allow_nan=False)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


# ============================================================================
# Commands
# ============================================================================


def cmd_init(args: argparse.Namespace) -> None:
    """Initialize a new trial tree for a kernel."""
    kernel_name = args.kernel_name
    baseline_file = args.baseline_file

    trial_dir = _trial_dir(kernel_name)
    if os.path.exists(_state_path(kernel_name)):
        print(
            f"Warning: Trial tree for '{kernel_name}' already exists. "
            f"Use a different name or delete trials/{kernel_name}/."
        )
    else:
        os.makedirs(trial_dir, exist_ok=True)

        state = {
            "kernel_name": kernel_name,
            "baseline_file": baseline_file,
            "trials": {},
            "best_trial": None,
            "next_id": 0,
            "baseline_us": None,
        }
        _save_state(kernel_name, state)
        print(f"Initialized trial tree for '{kernel_name}' in trials/{kernel_name}/")
        print(f"  Baseline: {baseline_file}")


def cmd_save(args: argparse.Namespace) -> None:
    """Save a trial by copying kernel files into the trial directory."""
    kernel_name = args.kernel_name
    trial_source = args.trial_source
    parent = args.parent
    strategy = args.strategy or ""

    if not os.path.exists(trial_source):
        print(f"Error: Trial source '{trial_source}' not found.", file=sys.stderr)
        sys.exit(1)
    if _overlaps_trial_store(trial_source):
        print(
            f"Error: Trial source '{trial_source}' overlaps 'trials/'."
            " Save a source outside the trial store.",
            file=sys.stderr,
        )
        sys.exit(1)

    if os.path.isdir(trial_source):
        escaping = _escaping_symlinks(trial_source)
        if escaping:
            print(
                f"Error: Trial source '{trial_source}' has symlinks that point outside it,"
                " so they would dangle once copied: " + ", ".join(escaping),
                file=sys.stderr,
            )
            sys.exit(1)

    state = _load_state(kernel_name)

    if parent is not None and parent not in state["trials"]:
        if state["next_id"] == 0:
            print(
                f"Warning: Ignoring --parent '{parent}' for first trial.",
                file=sys.stderr,
            )
            parent = None
        else:
            print(
                f"Error: Parent trial '{parent}' not found. Available: {list(state['trials'].keys())}",
                file=sys.stderr,
            )
            sys.exit(1)

    trial_id = f"t{state['next_id']}"
    state["next_id"] += 1

    dest = os.path.join(_trial_dir(kernel_name), trial_id)
    if os.path.lexists(dest):
        print(
            f"Error: Trial directory '{dest}' already exists but is not in state.json."
            " Remove it or repair the trial store before saving.",
            file=sys.stderr,
        )
        sys.exit(1)
    # Copy into a fresh staging directory and rename it into place, so a failed
    # copy never leaves a partial trial and cleanup only removes what this save
    # created. symlinks=True copies links as links, so a nested symlink back into
    # the trial store can never make the copy recurse into itself.
    staging = None
    try:
        staging = tempfile.mkdtemp(prefix=f".{trial_id}-", dir=_trial_dir(kernel_name))
        staged = os.path.join(staging, trial_id)
        if os.path.isdir(trial_source):
            shutil.copytree(trial_source, staged, symlinks=True)
        else:
            os.makedirs(staged)
            shutil.copy2(trial_source, staged)
        os.rename(staged, dest)
    except (OSError, RecursionError) as e:
        if staging is not None:
            shutil.rmtree(staging, ignore_errors=True)
        print(f"Error: Failed to copy trial source into '{dest}': {e}", file=sys.stderr)
        sys.exit(1)
    shutil.rmtree(staging, ignore_errors=True)

    state["trials"][trial_id] = {
        "parent": parent,
        "dir": trial_id,
        "strategy": strategy,
        "correctness": None,
        "speedup": None,
        "baseline_us": None,
        "kernel_us": None,
        "status": "saved",
    }
    _save_state(kernel_name, state)
    print(f"Saved trial {trial_id}: {strategy}")
    print(f"  Parent: {parent or 'root'}")
    print(f"  Dir: trials/{kernel_name}/{trial_id}/")


def cmd_result(args: argparse.Namespace) -> None:
    """Record results for a trial."""
    kernel_name = args.kernel_name
    trial_id = args.trial_id

    state = _load_state(kernel_name)

    if trial_id not in state["trials"]:
        print(f"Error: Trial '{trial_id}' not found. Available: {list(state['trials'].keys())}", file=sys.stderr)
        sys.exit(1)

    trial = state["trials"][trial_id]

    if args.correctness:
        trial["correctness"] = args.correctness
    if args.baseline_us is not None or args.kernel_us is not None:
        trial["speedup"] = None
    for field in ("baseline_us", "kernel_us", "speedup"):
        value = getattr(args, field)
        if value is not None:
            trial[field] = value

    if (state.get("baseline_us") is None and trial["correctness"] == "pass"
            and trial["baseline_us"] is not None and trial["kernel_us"] is not None):
        state["baseline_us"] = [trial["baseline_us"]]
    _save_state(kernel_name, state)

    status_icon = {"completed": "+", "failed": "X", "partial": "~", "saved": "?"}
    icon = status_icon.get(trial["status"], "?")
    runtime_str = ""
    if trial.get("baseline_us") is not None and trial.get("kernel_us") is not None:
        runtime_str = f", baseline={trial['baseline_us']:.2f}us, kernel={trial['kernel_us']:.2f}us"
    print(
        f"[{icon}] {trial_id}: correctness={trial['correctness']}, speedup={trial['speedup']}{runtime_str}"
    )
    if state["best_trial"]:
        best = state["trials"][state["best_trial"]]
        best_runtime = ""
        if best.get("baseline_us") is not None and best.get("kernel_us") is not None:
            best_runtime = (
                f", baseline={best['baseline_us']:.2f}us, kernel={best['kernel_us']:.2f}us"
            )
        print(f"  Best trial: {state['best_trial']} ({best['speedup']}x{best_runtime})")


def cmd_status(args: argparse.Namespace) -> None:
    """Show trial tree status as ASCII tree."""
    kernel_name = args.kernel_name
    state = _load_state(kernel_name)

    print(f"Trial tree: {state['kernel_name']}")
    print(f"  Baseline: {state['baseline_file']}")
    print(f"  Best: {state['best_trial'] or 'none'}")
    print(f"  Trials: {len(state['trials'])}")
    print()

    if not state["trials"]:
        print("  (no trials yet)")
        return

    children = {}
    roots = []
    for tid, t in state["trials"].items():
        parent = t["parent"]
        if parent is None:
            roots.append(tid)
        else:
            children.setdefault(parent, []).append(tid)

    def sort_key(tid):
        return int(tid[1:])

    roots.sort(key=sort_key)
    for kids in children.values():
        kids.sort(key=sort_key)

    def print_node(tid, prefix="", is_last=True):
        trial = state["trials"][tid]
        connector = "└── " if is_last else "├── "

        is_best = tid == state["best_trial"]
        status_icon = {"completed": "+", "failed": "X", "partial": "~", "saved": "?"}
        icon = status_icon.get(trial["status"], "?")

        speedup_str = f"{trial['speedup']:.2f}x" if trial["speedup"] is not None else "---"
        runtime_str = ""
        if trial.get("baseline_us") is not None and trial.get("kernel_us") is not None:
            runtime_str = f" (bl={trial['baseline_us']:.0f}us, kr={trial['kernel_us']:.0f}us)"
        best_marker = " <<<< BEST" if is_best else ""
        strategy_short = trial["strategy"][:60] if trial["strategy"] else ""

        print(
            f"{prefix}{connector}[{icon}] {tid}: {speedup_str}{runtime_str} | {strategy_short}{best_marker}"
        )

        child_prefix = prefix + ("    " if is_last else "│   ")
        kids = children.get(tid, [])
        for i, child in enumerate(kids):
            print_node(child, child_prefix, i == len(kids) - 1)

    for i, root in enumerate(roots):
        print_node(root, "  ", i == len(roots) - 1)


def cmd_best(args: argparse.Namespace) -> None:
    """Get the best trial info."""
    kernel_name = args.kernel_name
    state = _load_state(kernel_name)

    if state["best_trial"] is None:
        print("No correct trials yet.")
        sys.exit(1)

    best_id = state["best_trial"]
    best = state["trials"][best_id]
    best_dir = os.path.join(_trial_dir(kernel_name), best["dir"])

    print(f"best_trial: {best_id}")
    print(f"speedup: {best['speedup']}")
    if best.get("baseline_us") is not None:
        print(f"baseline_us: {best['baseline_us']}")
    if best.get("kernel_us") is not None:
        print(f"kernel_us: {best['kernel_us']}")
    print(f"strategy: {best['strategy']}")
    print(f"dir: {best_dir}")
    print(f"parent: {best['parent'] or 'root'}")


def cmd_baseline_us(args: argparse.Namespace) -> None:
    """Print cached baseline time(s)."""
    kernel_name = args.kernel_name
    state = _load_state(kernel_name)

    baseline_us = state.get("baseline_us")
    if baseline_us is None:
        print(
            "No baseline_us cached yet. Run benchmark and record result for t0 first.",
            file=sys.stderr,
        )
        sys.exit(1)

    print(",".join(map(str, baseline_us)))


def _measure(args: argparse.Namespace, dest: Path, trial: str, baseline: Path, strategy: str) -> None:
    """Build a clean export, then measure its wheel in an isolated import directory."""
    from config import load_config

    overrides = []
    for key in ("atol", "rtol"):
        value = getattr(args, key)
        if value is not None:
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"--{key} must be finite and nonnegative")
            overrides.extend((f"--{key}", str(value)))
    if overrides and not strategy.strip():
        raise ValueError("A tolerance override needs the reason recorded in the winning trial's --strategy")

    config = load_config()
    build = shlex.split(str(config["build_command"]))
    install = shlex.split(str(config["install_command"]))
    if not build or not install or install.count("dist/*.whl") != 1:
        raise ValueError("Expected build_command and install_command with one dist/*.whl argument")
    subprocess.run(build, cwd=dest, check=True)
    wheels = list((dest / "dist").glob("*.whl"))
    if len(wheels) != 1 or wheels[0].is_symlink() or not wheels[0].is_file():
        raise ValueError("Build must produce one new wheel in dist/")
    wheel = wheels[0]
    install[install.index("dist/*.whl")] = str(wheel)
    pin = ["numactl", "--cpunodebind=0", "--membind=0"]
    benchmark = Path(__file__).resolve().with_name("benchmark_cpu.py")
    with tempfile.TemporaryDirectory(dir=dest) as workspace:
        root = Path(workspace) / "installed"
        result = Path(workspace) / "result.json"
        subprocess.run([*install, "--target", root], cwd=dest, check=True)
        subprocess.run([
            *pin, sys.executable, benchmark, baseline, "--kernel-package", args.kernel_package,
            "--op", args.op, "--wheel", wheel, "--artifact-root", root, "--report", result, *overrides,
        ], check=True)
        report = json.loads(result.read_text())
        report.update(
            trial_id=trial, wheel=wheel.name, wheel_sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
            pinning=pin, tolerance_reason=strategy if overrides else None,
        )
        result.write_text(json.dumps(report, indent=2, allow_nan=False))
        result.replace(dest / "measurement.json")


def _discard_staging(staging: Path) -> None:
    """Remove staged files; a leftover directory never changes the outcome of the export."""
    try:
        for parent, directories, _ in os.walk(staging):
            for name in directories:
                directory = Path(parent, name)
                if directory.is_symlink():
                    continue
                if os.access in os.supports_effective_ids:
                    accessible = os.access(directory, os.R_OK | os.W_OK | os.X_OK, effective_ids=True)
                else:
                    accessible = os.access(directory, os.R_OK | os.W_OK | os.X_OK)
                if not accessible:
                    directory.chmod(directory.stat().st_mode | 0o700)
        shutil.rmtree(staging)
    except OSError as error:
        print(f"Warning: Could not remove staging directory '{staging}': {error}", file=sys.stderr)


def cmd_finalize(args: argparse.Namespace) -> None:
    """Copy the best correct trial to the output path."""
    kernel_name = args.kernel_name
    output_path = args.output_path

    state = _load_state(kernel_name)

    if state["best_trial"] is None:
        print("Error: No correct trials to finalize.", file=sys.stderr)
        sys.exit(1)

    best_id = state["best_trial"]
    best = state["trials"][best_id]
    src = os.path.join(_trial_dir(kernel_name), best["dir"])
    if os.path.islink(src):
        print(
            f"Error: Trial directory '{src}' is a symlink; a trial must be a real directory"
            " inside the trial store.",
            file=sys.stderr,
        )
        sys.exit(1)

    # A bare name is a label, not a path; keep every finalized kernel under one output root.
    if os.path.dirname(output_path) == "":
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_path = os.path.join(OUTPUT_DIR, output_path)

    if _overlaps_trial_store(output_path):
        raise ValueError("Output must not overlap the trial store")
    if _escaping_symlinks(src):
        raise ValueError("Trial has symlinks outside its source directory")

    dest = Path(output_path).resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".finalize-", dir=dest.parent))
    staged = staging / dest.name
    backup = staging / f"{dest.name}.old"
    try:
        ignore = shutil.ignore_patterns("measurement.json")
        if args.command == "measure":
            ignore = shutil.ignore_patterns(
                "dist", "build", "target", "__pycache__", "*.whl", "measurement.json",
            )
        shutil.copytree(src, staged, symlinks=True, ignore=ignore)
        if args.command == "measure":
            baseline = Path(state["baseline_file"]).resolve(strict=True)
            _measure(args, staged, best_id, baseline, best["strategy"])
        if dest.exists():
            dest.rename(backup)
        staged.rename(dest)
    finally:
        if backup.exists() and not dest.exists():
            backup.rename(dest)
        _discard_staging(staging)

    print(f"Exported sources from {best_id} -> {output_path}")
    print(f"  Strategy: {best['strategy']}")
    if args.command == "measure":
        print(f"Measured {best_id} -> {dest / 'measurement.json'}")


# ============================================================================
# CLI
# ============================================================================


def main():
    parser = argparse.ArgumentParser(description="Trial Tree State Manager (CPU Kernels)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_init = subparsers.add_parser("init", help="Initialize trial tree")
    p_init.add_argument("kernel_name", help="Kernel identifier (e.g., rmsnorm)")
    p_init.add_argument("baseline_file", help="Path to PyTorch baseline file")

    p_save = subparsers.add_parser("save", help="Save a trial")
    p_save.add_argument("kernel_name", help="Kernel identifier")
    p_save.add_argument("trial_source", help="Path to the trial kernel dir or file")
    p_save.add_argument("--parent", default=None, help="Parent trial ID (e.g., t0)")
    p_save.add_argument("--strategy", default="", help="Description of optimization strategy")

    p_result = subparsers.add_parser("result", help="Record trial results")
    p_result.add_argument("kernel_name", help="Kernel identifier")
    p_result.add_argument("trial_id", help="Trial ID (e.g., t0)")
    p_result.add_argument("--correctness", choices=["pass", "fail"], help="Correctness result")
    p_result.add_argument("--speedup", type=float, help="Speedup over baseline")
    p_result.add_argument("--baseline_us", type=float, help="Baseline runtime in microseconds")
    p_result.add_argument("--kernel_us", type=float, help="Kernel runtime in microseconds")

    p_status = subparsers.add_parser("status", help="Show trial tree status")
    p_status.add_argument("kernel_name", help="Kernel identifier")

    p_best = subparsers.add_parser("best", help="Get best trial info")
    p_best.add_argument("kernel_name", help="Kernel identifier")

    p_baseline_us = subparsers.add_parser("baseline-us", help="Print cached baseline time(s)")
    p_baseline_us.add_argument("kernel_name", help="Kernel identifier")

    p_finalize = subparsers.add_parser("finalize", help="Copy best trial to output")
    p_finalize.add_argument("kernel_name", help="Kernel identifier")
    p_finalize.add_argument("output_path", help="Output path (bare name defaults to output/)")

    p_measure = subparsers.add_parser("measure", help="Export, rebuild and measure the best trial")
    p_measure.add_argument("kernel_name")
    p_measure.add_argument("output_path")
    p_measure.add_argument("--kernel-package", required=True)
    p_measure.add_argument("--op", required=True)
    p_measure.add_argument("--atol", type=float, help="Approved absolute tolerance for the winning trial")
    p_measure.add_argument("--rtol", type=float, help="Approved relative tolerance for the winning trial")

    args = parser.parse_args()

    commands = {
        "init": cmd_init,
        "save": cmd_save,
        "result": cmd_result,
        "status": cmd_status,
        "best": cmd_best,
        "baseline-us": cmd_baseline_us,
        "finalize": cmd_finalize,
        "measure": cmd_finalize,
    }
    try:
        commands[args.command](args)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
