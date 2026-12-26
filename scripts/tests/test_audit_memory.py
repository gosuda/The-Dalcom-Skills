from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT_SCRIPT = ROOT / "plugins/dstack-knowledge/skills/memories/scripts/audit-memory.py"


def _load_audit_memory():
    spec = importlib.util.spec_from_file_location("audit_memory_module", AUDIT_SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


audit_memory = _load_audit_memory()


def _write_memory(directory: Path, name: str, fm_type: str, body: str) -> Path:
    path = directory / name
    path.write_text(
        f"---\nname: {name}\ndescription: test\ntype: {fm_type}\n---\n{body}\n",
        encoding="utf-8",
    )
    return path


def _write_session(directory: Path, name: str, events: list[dict]) -> Path:
    path = directory / name
    path.write_text(
        "\n".join(json.dumps(event) for event in events) + "\n",
        encoding="utf-8",
    )
    return path


def _assistant_code(text: str, uuid: str = "a1", timestamp: str = "2026-01-01T00:00:00Z") -> dict:
    return {
        "type": "assistant",
        "uuid": uuid,
        "timestamp": timestamp,
        "message": {"role": "assistant", "content": f"```text\n{text}\n```"},
    }


def _user_text(text: str, uuid: str = "u1", timestamp: str = "2026-01-01T00:01:00Z") -> dict:
    return {
        "type": "user",
        "uuid": uuid,
        "timestamp": timestamp,
        "message": {"role": "user", "content": text},
    }


class TestFeedbackCorrectionMatching(unittest.TestCase):
    def _run_feedback(self, session_events_list: list[list[dict]]) -> list[dict]:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mem_dir = tmp_path / "mem"
            sess_dir = tmp_path / "sessions"
            mem_dir.mkdir()
            sess_dir.mkdir()
            mf = _write_memory(
                mem_dir,
                "feedback_export.md",
                "feedback",
                "Never use `legacyCSV` for exports.\n\n**Why:** JSON is required.\n\n**How to apply:** Use JSON.",
            )
            for i, events in enumerate(session_events_list):
                _write_session(sess_dir, f"session-{i}.jsonl", events)
            findings, _coverage = audit_memory.check_staleness([mf], str(sess_dir / "*.jsonl"))
            return findings

    def test_direct_rejection_with_never_excludes_action(self) -> None:
        sessions = [
            [
                _assistant_code("export(legacyCSV)"),
                _user_text("Never use legacyCSV for exports. Use JSON instead."),
            ]
            for _ in range(5)
        ]
        self.assertEqual(self._run_feedback(sessions), [])

    def test_direct_rejection_with_stop_excludes_action(self) -> None:
        sessions = [
            [
                _assistant_code("export(legacyCSV)"),
                _user_text("Stop using legacyCSV for exports. Use JSON instead."),
            ]
            for _ in range(5)
        ]
        self.assertEqual(self._run_feedback(sessions), [])

    def test_unrelated_earlier_stop_does_not_erase_later_accepted_violation(self) -> None:
        sessions = [
            [
                _user_text("Please stop the timer.", uuid=f"u-early-{i}"),
                _assistant_code("export(legacyCSV)", uuid=f"a-{i}"),
                _user_text("Looks good, thanks.", uuid=f"u-late-{i}"),
            ]
            for i in range(5)
        ]
        findings = self._run_feedback(sessions)
        self.assertEqual(len(findings), 1)
        finding = findings[0]
        self.assertEqual(finding["severity"], "critical")
        self.assertEqual(finding["contradiction_count"], 5)
        self.assertEqual(len(finding["evidence"]), 5)
        self.assertEqual(finding["evidence"][0]["uuid"], "a-0")
        self.assertEqual(finding["evidence"][0]["feedback"], "Looks good, thanks.")

    def test_correction_and_accepted_occurrence_in_same_session_count_once(self) -> None:
        sessions = [
            [
                _assistant_code("export(legacyCSV)", uuid=f"a-rej-{i}"),
                _user_text("Stop using legacyCSV for exports. Use JSON instead.", uuid=f"u-rej-{i}"),
                _assistant_code("export(legacyCSV)", uuid=f"a-acc-{i}"),
                _user_text("Keep that one for compatibility.", uuid=f"u-acc-{i}"),
            ]
            for i in range(3)
        ]
        findings = self._run_feedback(sessions)
        self.assertEqual(len(findings), 1)
        finding = findings[0]
        self.assertEqual(finding["severity"], "warn")
        self.assertEqual(finding["contradiction_count"], 3)
        for item in finding["evidence"]:
            self.assertTrue(item["uuid"].startswith("a-acc-"))
            self.assertEqual(item["turn_index"], 2)
            self.assertEqual(item["feedback"], "Keep that one for compatibility.")

    def test_ambiguous_correction_remains_visible_for_review(self) -> None:
        sessions = [
            [
                _assistant_code("export(legacyCSV)", uuid=f"a-{i}"),
                _user_text("Wrong, please redo this.", uuid=f"u-{i}"),
            ]
            for i in range(3)
        ]
        findings = self._run_feedback(sessions)
        self.assertEqual(len(findings), 1)
        finding = findings[0]
        self.assertEqual(finding["severity"], "info")
        self.assertEqual(finding["status"], "unverified_candidate")
        self.assertEqual(finding["contradiction_count"], 0)
        self.assertTrue(all(ev.get("ambiguous_correction") for ev in finding["evidence"]))


class TestProjectDateAnchorScope(unittest.TestCase):
    def _run_project(self, body: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mf = _write_memory(
                tmp_path,
                "project_dates.md",
                "project",
                f"{body}\n\n**Why:** track deadlines.\n\n**How to apply:** check dates.",
            )
            findings, _coverage = audit_memory.check_staleness([mf], "")
            return findings

    def test_flags_only_deadline_in_issue_fixture(self) -> None:
        findings = self._run_project(
            "We started 2020-01-01. We must ship the next build by 2020-01-31."
        )
        self.assertEqual(len(findings), 1)
        self.assertIn("2020-01-31", findings[0]["issue"])

    def test_historical_anchor_within_five_tokens_suppresses(self) -> None:
        findings = self._run_project("started the big migration project 2020-01-01")
        self.assertEqual(findings, [])

    def test_historical_anchor_outside_five_tokens_flags(self) -> None:
        findings = self._run_project("started the very big migration project 2020-01-01")
        self.assertEqual(len(findings), 1)
        self.assertIn("2020-01-01", findings[0]["issue"])

    def test_bare_on_does_not_suppress_commitment(self) -> None:
        findings = self._run_project("freeze on 2020-11-15")
        self.assertEqual(len(findings), 1)
        self.assertIn("2020-11-15", findings[0]["issue"])

    def test_decided_on_suppresses_historical_date(self) -> None:
        findings = self._run_project("we decided on 2020-09-20 to adopt JSON")
        self.assertEqual(findings, [])

    def test_sentence_boundary_prevents_anchor_leakage(self) -> None:
        findings = self._run_project("We started 2020-01-01. Ship by 2020-01-31.")
        self.assertEqual(len(findings), 1)
        self.assertIn("2020-01-31", findings[0]["issue"])


if __name__ == "__main__":
    unittest.main()
