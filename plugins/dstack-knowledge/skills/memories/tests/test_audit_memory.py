#!/usr/bin/env python3
"""Focused tests for audit-memory.py frontmatter YAML subset parsing."""
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT_PATH = SKILL_DIR / "scripts" / "audit-memory.py"
COMPOUND_SKILL_DIR = (
    SKILL_DIR.parent.parent.parent / "dstack-core" / "skills" / "compound"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("audit_memory", str(SCRIPT_PATH))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_memory_doc(
    type_line: str,
    name_line: str = "name: Avoid foo",
    desc_line: str = "description: Never emit forbidden literal foo",
    extra_fm: str = "originSessionId: sess-1\n",
) -> str:
    return (
        "---\n"
        f"{name_line}\n"
        f"{desc_line}\n"
        f"{type_line}\n"
        f"{extra_fm}"
        "---\n"
        "Never emit `bad_literal_xyz` in generated output.\n\n"
        "**Why:** Regression caused build failures.\n"
        "**How to apply:** Check every generated snippet.\n"
    )


def _make_session_jsonl(path: Path, text: str) -> None:
    entries = [
        {"type": "user", "message": {"content": "Please generate a sample."}},
        {
            "type": "assistant",
            "message": {"content": f"```text\n{text}\n```"},
        },
    ]
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")


class AuditMemoryFrontmatterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_module()

    def _run_audit(self, script_path: Path, mem_dir: Path, session_glob: str = "") -> dict:
        cmd = [sys.executable, str(script_path), str(mem_dir)]
        if session_glob:
            cmd.append(session_glob)
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        return json.loads(res.stdout)

    def test_quoted_and_commented_feedback_match_plain(self) -> None:
        variants = {
            "plain": "type: feedback",
            "single_quoted": "type: 'feedback'",
            "double_quoted": 'type: "feedback"',
            "commented": "type: feedback  # confirmed rule",
            "quoted_commented": 'type: "feedback"  # confirmed rule',
        }
        reports = {}
        with tempfile.TemporaryDirectory() as td:
            sessions = Path(td) / "sessions"
            sessions.mkdir()
            for idx in range(5):
                _make_session_jsonl(sessions / f"s{idx}.jsonl", "bad_literal_xyz")
            glob_pat = str(sessions / "*.jsonl")

            for label, type_line in variants.items():
                mem_dir = Path(td) / label
                mem_dir.mkdir()
                fname = "feedback_no-bad-literal.md"
                (mem_dir / fname).write_text(_make_memory_doc(type_line), encoding="utf-8")
                (mem_dir / "MEMORY.md").write_text(
                    f"- [Avoid foo]({fname}): never emit bad literal\n",
                    encoding="utf-8",
                )
                reports[label] = self._run_audit(SCRIPT_PATH, mem_dir, glob_pat)

        baseline = reports["plain"]
        self.assertEqual(baseline["structural"], [])
        self.assertEqual(len(baseline["staleness"]), 1)
        self.assertEqual(baseline["staleness"][0]["contradiction_count"], 5)
        self.assertEqual(baseline["staleness"][0]["severity"], "critical")
        for label, report in reports.items():
            self.assertEqual(report, baseline, msg=f"variant {label} differed")

    def test_apostrophes_and_hash_in_quoted_values(self) -> None:
        doc = _make_memory_doc(
            type_line="type: 'feedback'  # trailing comment",
            name_line="name: 'don''t break #1 rule'  # note",
            desc_line='description: "it\'s a # literal hash"  # note',
        )
        fm, body, errors = self.mod.parse_frontmatter_with_errors(doc)
        self.assertEqual(errors, [])
        assert fm is not None
        self.assertEqual(fm["name"], "don't break #1 rule")
        self.assertEqual(fm["description"], "it's a # literal hash")
        self.assertEqual(fm["type"], "feedback")
        self.assertIn("bad_literal_xyz", body)

    def test_empty_required_fields_produce_structural_errors(self) -> None:
        cases = [
            ("empty_name_plain", "name: ", "description: ok", "type: feedback"),
            ("empty_name_quoted", 'name: ""', "description: ok", "type: feedback"),
            ("empty_desc_spaces", "name: ok", 'description: "   "', "type: feedback"),
            ("empty_type_plain", "name: ok", "description: ok", "type:"),
            ("empty_type_quoted", "name: ok", "description: ok", "type: ''"),
        ]
        with tempfile.TemporaryDirectory() as td:
            for label, name_l, desc_l, type_l in cases:
                mem_dir = Path(td) / label
                mem_dir.mkdir()
                fname = "feedback_test.md"
                (mem_dir / fname).write_text(
                    _make_memory_doc(type_l, name_l, desc_l), encoding="utf-8"
                )
                (mem_dir / "MEMORY.md").write_text(
                    f"- [Test]({fname}): test\n", encoding="utf-8"
                )
                report = self._run_audit(SCRIPT_PATH, mem_dir)
                issues = [e["issue"] for e in report["structural"] if e["severity"] == "critical"]
                self.assertTrue(
                    any("empty required frontmatter keys" in msg for msg in issues),
                    msg=f"{label}: expected empty required key error, got {report['structural']}",
                )

    def test_duplicate_keys_and_unclosed_or_indented_fences(self) -> None:
        fixtures = {
            "duplicate_key": _make_memory_doc(
                "type: feedback\ntype: user"
            ),
            "missing_closing_fence": (
                "---\n"
                "name: unclosed\n"
                "description: missing end fence\n"
                "type: feedback\n"
                "Body without closing delimiter.\n"
            ),
            "indented_fences": (
                "  ---\n"
                "name: indented\n"
                "description: indented fence\n"
                "type: feedback\n"
                "  ---\n"
                "Body.\n"
            ),
            "missing_colon_space": _make_memory_doc("type:feedback"),
            "unterminated_quote": _make_memory_doc(
                'type: "feedback'
            ),
        }
        with tempfile.TemporaryDirectory() as td:
            for label, content in fixtures.items():
                mem_dir = Path(td) / label
                mem_dir.mkdir()
                fname = f"feedback_{label.replace('_', '-')}.md"
                (mem_dir / fname).write_text(content, encoding="utf-8")
                (mem_dir / "MEMORY.md").write_text(
                    f"- [{label}]({fname}): fixture\n", encoding="utf-8"
                )
                report = self._run_audit(SCRIPT_PATH, mem_dir)
                critical = [e for e in report["structural"] if e["severity"] == "critical"]
                self.assertTrue(
                    critical,
                    msg=f"{label}: expected critical structural error, got {report['structural']}",
                )

    def test_standalone_skill_directories(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mem_skill = root / "memories"
            shutil.copytree(SKILL_DIR, mem_skill)
            cmp_skill = root / "compound"
            shutil.copytree(COMPOUND_SKILL_DIR, cmp_skill)

            # Audit from standalone memories directory
            mem_dir = root / "memdata"
            mem_dir.mkdir()
            fname = "feedback_standalone.md"
            (mem_dir / fname).write_text(
                _make_memory_doc(
                    "type: 'feedback'  # note",
                    "name: 'don''t forget #1'",
                    'description: "it\'s # fine"  # trailing',
                ),
                encoding="utf-8",
            )
            (mem_dir / "MEMORY.md").write_text(
                f"- [Standalone]({fname}): standalone check\n", encoding="utf-8"
            )
            res_mem = subprocess.run(
                [sys.executable, str(mem_skill / "scripts" / "audit-memory.py"), str(mem_dir)],
                cwd=str(mem_skill),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_mem.returncode, 0, msg=res_mem.stderr)
            report = json.loads(res_mem.stdout)
            self.assertEqual(report["structural"], [])

            # Validate from standalone compound directory
            rec = root / "rationale.md"
            rec.write_text(
                "---\n"
                "schema: odin-learning/v1\n"
                "record_kind: rationale\n"
                "date: 2026-10-01\n"
                "type: caveat\n"
                "confidence: high\n"
                "source: 'don''t drop # literal'  # trailing\n"
                "tags:\n"
                "  - alpha\n"
                "  - beta\n"
                "---\n"
                "Body.\n",
                encoding="utf-8",
            )
            res_cmp = subprocess.run(
                [sys.executable, str(cmp_skill / "scripts" / "validate-record.py"), str(rec)],
                cwd=str(cmp_skill),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_cmp.returncode, 0, msg=res_cmp.stderr)
            self.assertTrue(res_cmp.stdout.startswith("OK:"))


if __name__ == "__main__":
    unittest.main()
