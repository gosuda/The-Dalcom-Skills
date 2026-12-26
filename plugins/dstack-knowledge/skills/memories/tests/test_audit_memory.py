#!/usr/bin/env python3
"""Unit tests for audit-memory.py coverage, scanning, and frontmatter parsing."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT_PATH = SKILL_DIR / "scripts" / "audit-memory.py"
COMPOUND_SKILL_DIR = (
    SKILL_DIR.parent.parent.parent / "dstack-core" / "skills" / "compound"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("audit_memory", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _write_memory_store(mem_dir: Path, rules: dict[str, str] | None = None) -> None:
    rules = rules or {
        "feedback_no_legacy_csv.md": (
            "---\n"
            "name: no-legacy-csv\n"
            "description: Avoid legacyCSV exports\n"
            "type: feedback\n"
            "originSessionId: sess-000\n"
            "---\n"
            "Never use `legacyCSV` for exports.\n\n"
            "**Why:** Downstream parsers reject the old format.\n\n"
            "**How to apply:** Use modern CSV output instead.\n"
        ),
    }
    index_lines = []
    for fname, content in rules.items():
        (mem_dir / fname).write_text(content, encoding="utf-8")
        index_lines.append(f"- [{fname}]({fname}): rule")
    (mem_dir / "MEMORY.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")


def _write_session(path: Path, lines: list[dict | str]) -> None:
    with path.open("w", encoding="utf-8") as fh:
        for item in lines:
            if isinstance(item, str):
                fh.write(item + "\n")
            else:
                fh.write(json.dumps(item) + "\n")


def _neutral_session(uuid: str) -> list[dict]:
    return [
        {"type": "assistant", "uuid": uuid, "message": {"role": "assistant", "content": "All done."}},
        {"type": "user", "uuid": f"{uuid}-u", "message": {"role": "user", "content": "Thanks."}},
    ]


def _violation_session(uuid: str, literal: str = "legacyCSV", repeat: int = 1) -> list[dict]:
    turns: list[dict] = []
    for i in range(repeat):
        turns.append({
            "type": "assistant",
            "uuid": f"{uuid}-a{i}",
            "message": {
                "role": "assistant",
                "content": f"Here is the export:\n```text\nformat={literal}\n```\n",
            },
        })
    turns.append({
        "type": "user",
        "uuid": f"{uuid}-u",
        "message": {"role": "user", "content": "Perfect."},
    })
    return turns


def _run_audit(mem_dir: Path, session_glob: str) -> dict:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), str(mem_dir), session_glob],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def _snapshot_tree(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


class TestAuditMemoryCoverage(unittest.TestCase):
    def test_55_sessions_rename_and_thresholds(self):
        for count, expected_severity in ((2, None), (3, "warn"), (5, "critical")):
            with self.subTest(contradictions=count), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                mem_dir = root / "mem"
                mem_dir.mkdir()
                _write_memory_store(mem_dir)

                late_dir = root / "late"
                early_dir = root / "early"
                late_dir.mkdir()
                early_dir.mkdir()

                for i in range(55):
                    is_viol = i >= (55 - count)
                    lines = _violation_session(f"u-{i:02d}") if is_viol else _neutral_session(f"u-{i:02d}")
                    _write_session(late_dir / f"s_{i:02d}.jsonl", lines)

                    if is_viol:
                        early_name = f"00_v_{i:02d}.jsonl"
                    else:
                        early_name = f"zz_n_{i:02d}.jsonl"
                    _write_session(early_dir / early_name, lines)

                before = _snapshot_tree(root)
                late_report = _run_audit(mem_dir, str(late_dir / "*.jsonl"))
                early_report = _run_audit(mem_dir, str(early_dir / "*.jsonl"))
                after = _snapshot_tree(root)

                self.assertEqual(before, after, "audit must not modify memory or session files")

                for report in (late_report, early_report):
                    cov = report["session_coverage"]
                    self.assertEqual(cov["status"], "complete")
                    self.assertEqual(cov["matched"], 55)
                    self.assertEqual(cov["readable"], 55)
                    self.assertEqual(cov["incomplete"], 0)
                    self.assertEqual(cov["unreadable"], 0)

                if expected_severity is None:
                    self.assertEqual(late_report["staleness"], [])
                    self.assertEqual(early_report["staleness"], [])
                else:
                    self.assertEqual(len(late_report["staleness"]), 1)
                    self.assertEqual(len(early_report["staleness"]), 1)
                    late_item = late_report["staleness"][0]
                    early_item = early_report["staleness"][0]
                    self.assertEqual(late_item["severity"], expected_severity)
                    self.assertEqual(early_item["severity"], expected_severity)
                    self.assertEqual(late_item["contradiction_count"], count)
                    self.assertEqual(early_item["contradiction_count"], count)
                    self.assertEqual(late_item["file"], early_item["file"])
                    self.assertEqual(len(late_item["sessions"]), count)
                    self.assertEqual(len(early_item["sessions"]), count)

    def test_no_matches_truncated_and_read_error_differ_from_clean(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mem_dir = root / "mem"
            mem_dir.mkdir()
            _write_memory_store(mem_dir)

            clean_dir = root / "clean"
            clean_dir.mkdir()
            _write_session(clean_dir / "s0.jsonl", _neutral_session("c0"))

            empty_dir = root / "empty"
            empty_dir.mkdir()

            trunc_dir = root / "trunc"
            trunc_dir.mkdir()
            _write_session(trunc_dir / "bad.jsonl", ['{"type": "assistant", "message":'])

            unreadable_dir = root / "unreadable"
            unreadable_dir.mkdir()
            (unreadable_dir / "dir_entry.jsonl").mkdir()

            clean_report = _run_audit(mem_dir, str(clean_dir / "*.jsonl"))
            empty_report = _run_audit(mem_dir, str(empty_dir / "*.jsonl"))
            trunc_report = _run_audit(mem_dir, str(trunc_dir / "*.jsonl"))
            unreadable_report = _run_audit(mem_dir, str(unreadable_dir / "*.jsonl"))

            self.assertEqual(clean_report["session_coverage"]["status"], "complete")
            self.assertEqual(clean_report["session_coverage"]["matched"], 1)
            self.assertEqual(clean_report["session_coverage"]["readable"], 1)
            self.assertEqual(clean_report["session_coverage"]["incomplete"], 0)
            self.assertEqual(clean_report["session_coverage"]["unreadable"], 0)
            self.assertEqual(clean_report["staleness"], [])

            self.assertEqual(empty_report["session_coverage"]["status"], "no_matches")
            self.assertEqual(empty_report["session_coverage"]["matched"], 0)
            self.assertTrue(any(f.get("coverage_status") == "no_matches" for f in empty_report["staleness"]))

            self.assertEqual(trunc_report["session_coverage"]["status"], "partial")
            self.assertEqual(trunc_report["session_coverage"]["matched"], 1)
            self.assertEqual(trunc_report["session_coverage"]["readable"], 1)
            self.assertEqual(trunc_report["session_coverage"]["incomplete"], 1)
            self.assertEqual(trunc_report["session_coverage"]["incomplete_sessions"][0]["invalid_lines"], 1)
            self.assertTrue(any("incomplete_sessions" in f for f in trunc_report["staleness"]))

            self.assertEqual(unreadable_report["session_coverage"]["status"], "unavailable")
            self.assertEqual(unreadable_report["session_coverage"]["matched"], 1)
            self.assertEqual(unreadable_report["session_coverage"]["readable"], 0)
            self.assertEqual(unreadable_report["session_coverage"]["unreadable"], 1)
            self.assertTrue(any("unavailable_sessions" in f for f in unreadable_report["staleness"]))

    def test_partial_scan_preserves_observed_findings_alongside_errors(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mem_dir = root / "mem"
            mem_dir.mkdir()
            _write_memory_store(mem_dir)

            sess_dir = root / "sessions"
            sess_dir.mkdir()
            for i in range(5):
                _write_session(sess_dir / f"v_{i}.jsonl", _violation_session(f"v-{i}"))
            (sess_dir / "z_unreadable.jsonl").mkdir()
            _write_session(
                sess_dir / "z_truncated.jsonl",
                _neutral_session("t-0") + ['{"type": "assistant"'],
            )

            report = _run_audit(mem_dir, str(sess_dir / "*.jsonl"))
            cov = report["session_coverage"]
            self.assertEqual(cov["status"], "partial")
            self.assertEqual(cov["matched"], 7)
            self.assertEqual(cov["readable"], 6)
            self.assertEqual(cov["incomplete"], 1)
            self.assertEqual(cov["unreadable"], 1)

            contradictions = [f for f in report["staleness"] if f.get("contradiction_count") == 5]
            self.assertEqual(len(contradictions), 1)
            self.assertEqual(contradictions[0]["severity"], "critical")
            self.assertFalse(contradictions[0]["evidence_complete"])

            unavail = [f for f in report["staleness"] if "unavailable_sessions" in f]
            self.assertEqual(len(unavail), 1)
            self.assertEqual(unavail[0]["unavailable_sessions"][0]["session"], "z_unreadable.jsonl")

            incomp = [f for f in report["staleness"] if "incomplete_sessions" in f]
            self.assertEqual(len(incomp), 1)
            self.assertEqual(incomp[0]["incomplete_sessions"][0]["session"], "z_truncated.jsonl")

    def test_repeated_violation_in_one_session_counts_once(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mem_dir = root / "mem"
            mem_dir.mkdir()
            _write_memory_store(mem_dir)

            sess_dir = root / "sessions"
            sess_dir.mkdir()
            _write_session(sess_dir / "s0.jsonl", _violation_session("u0", repeat=6))
            _write_session(sess_dir / "s1.jsonl", _violation_session("u1", repeat=4))

            report = _run_audit(mem_dir, str(sess_dir / "*.jsonl"))
            self.assertEqual(report["session_coverage"]["status"], "complete")
            self.assertEqual(report["staleness"], [])

    def test_empty_transcript_is_incomplete_evidence(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mem_dir = root / "mem"
            mem_dir.mkdir()
            _write_memory_store(mem_dir)
            sess_dir = root / "sessions"
            sess_dir.mkdir()
            (sess_dir / "empty.jsonl").write_text("", encoding="utf-8")

            report = _run_audit(mem_dir, str(sess_dir / "*.jsonl"))
            self.assertEqual(report["session_coverage"]["status"], "partial")
            self.assertEqual(report["session_coverage"]["incomplete"], 1)
            self.assertEqual(
                report["session_coverage"]["incomplete_sessions"][0].get("error"),
                "no user or assistant events",
            )

    def test_invalid_utf8_transcript_is_incomplete_evidence(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mem_dir = root / "mem"
            mem_dir.mkdir()
            _write_memory_store(mem_dir)
            sess_dir = root / "sessions"
            sess_dir.mkdir()
            damaged = b'{"type":"assistant","message":{"content":"legacy\xffCSV"}}\n'
            (sess_dir / "damaged.jsonl").write_bytes(damaged)

            report = _run_audit(mem_dir, str(sess_dir / "*.jsonl"))
            self.assertEqual(report["session_coverage"]["status"], "partial")
            self.assertEqual(report["session_coverage"]["incomplete"], 1)
            self.assertEqual(report["session_coverage"]["incomplete_sessions"][0]["invalid_lines"], 1)

    def test_enumerates_glob_once_across_multiple_rules(self):
        mod = _load_module()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mem_dir = root / "mem"
            mem_dir.mkdir()
            _write_memory_store(
                mem_dir,
                {
                    "feedback_a.md": (
                        "---\nname: a\ndescription: a\ntype: feedback\noriginSessionId: s\n---\n"
                        "Never use `legacyCSV` for exports.\n\n**Why:** x\n\n**How to apply:** y\n"
                    ),
                    "feedback_b.md": (
                        "---\nname: b\ndescription: b\ntype: feedback\noriginSessionId: s\n---\n"
                        "Never use `oldXML` for imports.\n\n**Why:** x\n\n**How to apply:** y\n"
                    ),
                },
            )
            sess_dir = root / "sessions"
            sess_dir.mkdir()
            for i in range(3):
                _write_session(
                    sess_dir / f"s_{i}.jsonl",
                    _violation_session(f"a-{i}", "legacyCSV") + _violation_session(f"b-{i}", "oldXML"),
                )

            mem_files = sorted(f for f in mem_dir.glob("*.md") if f.name != "MEMORY.md")
            glob_pat = str(sess_dir / "*.jsonl")
            with mock.patch.object(mod.glob_module, "glob", wraps=mod.glob_module.glob) as mock_glob:
                findings, coverage = mod.check_staleness(mem_files, glob_pat)

            self.assertEqual(mock_glob.call_count, 1)
            self.assertEqual(coverage["status"], "complete")
            self.assertEqual(coverage["matched"], 3)
            self.assertEqual(len(findings), 2)
            self.assertEqual({f["file"] for f in findings}, {"feedback_a.md", "feedback_b.md"})
            self.assertTrue(all(f["contradiction_count"] == 3 and f["severity"] == "warn" for f in findings))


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
