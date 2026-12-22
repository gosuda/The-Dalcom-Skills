"""Start bundled helpers and exercise provider verdicts with the hook interpreter."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSPECTORS = ROOT / "plugins/dstack-core/skills/ci-fix/scripts"
AST_GREP = ROOT / "plugins/dstack-code/skills/ast-grep/scripts/ast_grep_helper.py"


def main() -> int:
    for script in (*sorted(INSPECTORS.glob("inspect_*.py")), AST_GREP):
        try:
            subprocess.run(
                [sys.executable, "-B", str(script), "--help"], cwd=ROOT,
                stdout=subprocess.DEVNULL, timeout=30, check=True,
            )
        except (subprocess.SubprocessError, OSError) as error:
            print(f"{script.relative_to(ROOT)}: {error}", file=sys.stderr)
            return 1
    if "--inspect" in sys.argv:
        tests = ROOT / "scripts/tests/test_ci_inspection.py"
        try:
            subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(tests.parent),
                 "-p", tests.name, "-v"], cwd=ROOT, timeout=240, check=True,
            )
        except (subprocess.SubprocessError, OSError) as error:
            print(f"{tests.name}: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
