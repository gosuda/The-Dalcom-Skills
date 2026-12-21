from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGINS = Path(__file__).resolve().parents[2] / "plugins"
FEEDBACK = """---
name: Manager's instruction
description: 'The team''s #1 export rule' # keep the literal hash
type: feedback
originSessionId: origin
---
Never use `legacyCSV` for exports.

**Why:** The importer rejects it.
**How to apply:** Export as JSON.
"""
RATIONALE = """---
schema: odin-learning/v1
record_kind: rationale
date: 2025-01-01
type: lesson
confidence: high
source: 'The team''s #1 issue' # note
tags:
  - alpha
  - beta
---
Body.
"""


def turn(role: str, uuid: str, content: str) -> str:
    return json.dumps({"type": role, "uuid": uuid, "message": {"content": content}}) + "\n"


def write_action(uuid: str) -> str:
    return turn("assistant", uuid, "```csv\nlegacyCSV\n```")


class AuditTests(unittest.TestCase):
    def setUp(self) -> None:
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.memory = self.root / "memory"
        self.sessions = self.root / "sessions"
        self.memory.mkdir()
        self.sessions.mkdir()
        self.rule = self.memory / "rule.md"
        self.rule.write_text(FEEDBACK, encoding="utf-8")
        (self.memory / "MEMORY.md").write_text("- [Export](rule.md)\n", encoding="utf-8")
        for plugin, skill in (("knowledge", "memories"), ("core", "compound")):
            shutil.copytree(PLUGINS / f"dstack-{plugin}" / "skills" / skill, self.root / skill)

    def run_script(self, command: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", "-S", command, *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            timeout=15,
        )

    def audit(self, blocked: bool = False) -> dict:
        files = {p: p.read_bytes() for p in self.root.glob("*/*") if p.is_file()}
        result = self.run_script("memories/scripts/audit-memory.py", "memory", "sessions/*.jsonl")
        self.assertEqual(result.returncode, 2 if blocked else 0, result.stderr or result.stdout)
        self.assertEqual(files, {p: p.read_bytes() for p in self.root.glob("*/*") if p.is_file()})
        return json.loads(result.stdout)

    def session(self, n: int, contents: str) -> Path:
        path = self.sessions / f"{n:03}.jsonl"
        path.write_text(contents, encoding="utf-8")
        return path

    def test_all_files_and_distinct_sessions(self) -> None:
        for n in range(50):
            self.session(n, turn("user", f"hello-{n}", "Hello"))
        files = []
        for n in range(5):
            files.append(self.session(n + 50, write_action(f"write-{n}") * 2 + turn("user", f"ok-{n}", "Perfect.")))
            if n == 1:
                self.assertEqual(self.audit()["staleness"], [])
            if n == 2:
                result, = self.audit()["staleness"]
                self.assertEqual((result["severity"], result["contradiction_count"]), ("warn", 3))
        for sequence in ("last", "first"):
            with self.subTest(sequence=sequence):
                if sequence == "first":
                    for path in files:
                        path.rename(path.with_name("-" + path.name))
                report = self.audit()
                self.assertEqual(report["coverage"]["matched"], 55)
                result, = report["staleness"]
                self.assertEqual((result["severity"], result["contradiction_count"]), ("critical", 5))
                self.assertEqual({e["turn"] for e in result["evidence"]}, {f"write-{n}" for n in range(5)})

    def test_partial_scan_preserves_observations(self) -> None:
        self.assertEqual(self.audit(blocked=True)["coverage"]["matched"], 0)
        self.session(1, turn("user", "hello", "Hello"))
        self.assertEqual(self.audit()["coverage"]["status"], "complete")
        self.session(2, '{"type":')
        self.assertEqual(self.audit(blocked=True)["coverage"]["incomplete"], 1)
        (self.sessions / "unreadable.jsonl").mkdir()
        for n in range(3, 8):
            self.session(n, write_action(f"w{n}") + turn("user", f"u{n}", "Good"))
        report = self.audit(blocked=True)
        coverage = report["coverage"]
        self.assertEqual(coverage["status"], "blocked")
        self.assertEqual((coverage["matched"], coverage["readable"], coverage["unreadable"]), (8, 7, 1))
        self.assertEqual(report["staleness"][0]["contradiction_count"], 5)

    def test_incomplete_session_keeps_accepted_actions_per_rule(self) -> None:
        second = self.memory / "second.md"
        second.write_text(FEEDBACK.replace("legacyCSV", "legacyXML"), encoding="utf-8")
        action = json.dumps({
            "type": "assistant",
            "uuid": "edit",
            "message": {"content": [{"type": "tool_use", "input": {"new_string": "legacyCSV legacyXML"}}]},
        })
        self.session(1, action + "\n" + turn("user", "ok", "Perfect.") + "null\n")
        report = self.audit(blocked=True)
        self.assertEqual(report["coverage"]["incomplete"], 1)
        self.assertEqual({(row["file"], row["contradiction_count"]) for row in report["staleness"]},
                         {(self.rule.name, 1), (second.name, 1)})
        self.assertTrue(any(row["file"] == second.name for row in report["orphans"]))

    def test_replies_apply_to_their_action(self) -> None:
        for rejection in ("Never use legacyCSV.", "Stop using legacyCSV."):
            for n in range(5):
                self.session(n, write_action("rejected") + turn("user", "reply", rejection))
            self.assertEqual(self.audit()["staleness"], [])
        for n in range(5):
            self.session(n, write_action("unclear") + turn("user", "reply", "Stop the timer."))
        candidate, = self.audit()["staleness"]
        self.assertEqual(candidate["status"], "unverified_candidate")
        self.assertEqual(candidate["contradiction_count"], 0)
        for n in range(5):
            self.session(n, turn("user", "initial", "Stop the timer.") +
                         write_action("rejected") + turn("user", "reject", "Never use legacyCSV.") +
                         write_action(f"accepted-{n}") + turn("user", "ok", "Perfect."))
        finding, = self.audit()["staleness"]
        self.assertEqual(finding["contradiction_count"], 5)
        self.assertEqual({row["turn"] for row in finding["evidence"]}, {f"accepted-{n}" for n in range(5)})

    def test_dates_have_local_word_windows(self) -> None:
        self.session(0, turn("user", "hello", "Hello"))
        body = (
            "We started 2020-01-01. We must ship the next build by 2020-01-31.\n"
            "Started an extraordinarily comprehensive investigation 2020-02-01.\n"
            "Started a b c d e 2020-03-01. Freeze on 2020-04-01.\n"
            "As of 2020-05-01. Ship by 2020-06-01."
        )
        self.rule.write_text(FEEDBACK.replace("type: feedback", "type: project").replace(
            "Never use `legacyCSV` for exports.", body), encoding="utf-8")
        findings = self.audit()["staleness"]
        self.assertEqual(len(findings), 4)
        for date in ("2020-01-31", "2020-03-01", "2020-04-01", "2020-06-01"):
            self.assertTrue(any(date in finding["issue"] for finding in findings))

    def test_memory_scalar_forms(self) -> None:
        for n in range(5):
            self.session(n, write_action(str(n)))
        for value in ("feedback", "'feedback'", '"feedback"', "feedback # note", "'feedback' # note"):
            with self.subTest(value=value):
                self.rule.write_text(FEEDBACK.replace("type: feedback", f"type: {value}"), encoding="utf-8")
                report = self.audit()
                self.assertEqual(report["structural"], [])
                self.assertEqual(report["staleness"][0]["contradiction_count"], 5)

    def test_bad_headers_are_structural_errors(self) -> None:
        self.session(0, turn("user", "hello", "Hello"))
        for old, new in (("Manager's instruction", "  "), ("feedback", "''"),
                         ("description:", "description: #"), ("type: feedback", "type:feedback"),
                         ("type: feedback", "type: feedback\ntype: project"),
                         ("\n---\n", "\n"), ("\n---\n", "\n  ---\n")):
            with self.subTest(change=new):
                self.rule.write_text(FEEDBACK.replace(old, new), encoding="utf-8")
                self.assertTrue(any(f["severity"] == "critical" for f in self.audit()["structural"]))

    def test_compound_subset(self) -> None:
        record = self.root / "record.md"
        record.write_text(RATIONALE, encoding="utf-8")
        valid = self.run_script("compound/scripts/validate-record.py", record.name)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        for old, new in (("confidence: high", "confidence:high"), ("  - ", "  -"),
                         ("  - beta", "    - beta"), ("---", "  ---"), ("\n---\n", "\n--- \n")):
            with self.subTest(change=new):
                record.write_text(RATIONALE.replace(old, new), encoding="utf-8")
                result = self.run_script("compound/scripts/validate-record.py", record.name)
                self.assertEqual(result.returncode, 1)
                self.assertIn("line", result.stderr)


if __name__ == "__main__":
    unittest.main()
