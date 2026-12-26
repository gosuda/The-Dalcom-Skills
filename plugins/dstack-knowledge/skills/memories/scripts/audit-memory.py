#!/usr/bin/env python3
"""
audit-memory.py <memory_dir> [session_history_glob]
Walks the memory directory and session history, emits a JSON audit report to stdout.
Diagnostics go to stderr. Exit 1 on fatal error.

Report shape:
{
  "orphans":          [{"file": "...", "severity": "warn"}],
  "dangling":         [{"entry": "...", "file": "...", "severity": "critical"}],
  "near_duplicates":  [{"a": "...", "b": "...", "similarity": 0.82, "severity": "warn"}],
  "structural":       [{"file": "...", "issue": "...", "severity": "warn|critical|info"}],
  "staleness":        [{"file": "...", "evidence": [...], "severity": "warn|critical"}],
  "session_coverage": {
    "status":              "complete|partial|no_matches|unavailable|not_provided",
    "session_glob":        "...",
    "matched":             0,
    "readable":            0,
    "incomplete":          0,
    "unreadable":          0,
    "incomplete_sessions": [{"session": "...", "invalid_lines": 1}],
    "unreadable_sessions": [{"session": "...", "error": "..."}]
  }
}
"""
from __future__ import annotations

import datetime
import glob as glob_module
import json
import os
import re
import sys
from pathlib import Path

# --- Module-level compiled regexes (fail at import if broken) ---

RE_INDEX_LINK     = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
RE_SECRETS        = re.compile(
    r'sk-[A-Za-z0-9]{20,}'
    r'|ghp_[A-Za-z0-9]{36,}'
    r'|AKIA[A-Z0-9]{16}'
    r'|xoxb-[A-Za-z0-9-]+'
    r'|Bearer [A-Za-z0-9._-]{20,}'
)
RE_FIX_RECIPE     = re.compile(
    r'\bthe fix is\b|\bto resolve this\b|\bthe bug was\b|\bthe error occurred because\b',
    re.IGNORECASE,
)
RE_PATH_PINNED    = re.compile(
    r'[a-zA-Z0-9_]+\.[a-z]{1,4}:[0-9]+|`[A-Z][a-zA-Z]+\(\)`|/[a-zA-Z0-9_/.-]{8,}'
)
RE_RELATIVE_DATE  = re.compile(
    r'\blast week\b|\byesterday\b'
    r'|\bnext (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|week|month|sprint)\b'
    r'|\bthis sprint\b',
    re.IGNORECASE,
)
RE_DATE           = re.compile(r'\b(\d{4}-\d{2}-\d{2})\b')
RE_ANCHOR_PHRASE  = re.compile(
    r'\b(as of|since|starting|started|decided on|decided|created|effective|from|began)\b',
    re.IGNORECASE,
)
RE_CORRECTION     = re.compile(
    r"\b(?:stop|don'?t|do\s+not|never|wrong|not\s+that)\b",
    re.IGNORECASE,
)

_HISTORICAL_ANCHOR_WINDOW = 5
_SENTENCE_SPLIT = re.compile(r"[.!?]+(?:\s+|$)|\n+")
_ANCHOR_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'-]*")

VALID_TYPES  = {"user", "feedback", "project", "reference"}
TODAY        = datetime.date.today()

_TOPIC_STOPWORDS = frozenset({
    "always", "never", "should", "must", "avoid", "when", "that", "with", "from",
    "this", "into", "have", "your", "make", "only", "using", "dont", "please",
    "every", "after", "before", "about", "there", "their", "where", "which", "while",
    "being", "could", "would",
})
_PROHIBITION_BACKTICK = re.compile(
    r"(?:\b(?:never|avoid|forbid|prohibit|don't|do\s+not|must\s+not|should\s+not|not)\b[^`\n]{0,40})`([^`\n]{2,})`",
    re.IGNORECASE,
)
_FENCED_BLOCK = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
_WRITE_INPUT_KEYS = frozenset({"content", "Content", "new_string", "Replacement", "command", "CommandLine"})

_DOUBLE_ESCAPES = frozenset("0abtnvfre \"\\/N_LP")
_HEX_LEN = {"x": 2, "u": 4, "U": 8}


def _strip_yaml_comment(line: str) -> str:
    if line.lstrip(" ").startswith("#"):
        return ""
    out: list[str] = []
    in_single = False
    in_double = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_single:
            out.append(ch)
            if ch == "'":
                if i + 1 < n and line[i + 1] == "'":
                    out.append("'")
                    i += 2
                    continue
                in_single = False
            i += 1
            continue
        if in_double:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(line[i + 1])
                i += 2
                continue
            if ch == '"':
                in_double = False
            i += 1
            continue
        if ch == "'":
            if not out or out[-1] in (" ", "\t", ":"):
                in_single = True
            out.append(ch)
            i += 1
            continue
        if ch == '"':
            if not out or out[-1] in (" ", "\t", ":"):
                in_double = True
            out.append(ch)
            i += 1
            continue
        if ch == "#" and out and out[-1] in (" ", "\t"):
            break
        out.append(ch)
        i += 1
    return "".join(out).rstrip()


def _parse_double_quoted(text: str) -> tuple[str | None, str | None]:
    if len(text) < 2 or not text.endswith('"'):
        return None, "double-quoted scalar never closes"
    buf: list[str] = []
    i = 1
    n = len(text) - 1
    while i < n:
        ch = text[i]
        if ch == "\\":
            if i + 1 >= n:
                return None, "trailing backslash in double-quoted scalar"
            nxt = text[i + 1]
            if nxt in _HEX_LEN:
                need = _HEX_LEN[nxt]
                hexpart = text[i + 2:i + 2 + need]
                if len(hexpart) != need or not all(
                    c in "0123456789abcdefABCDEF" for c in hexpart
                ):
                    return None, "bad hex escape in double-quoted scalar"
                buf.append(chr(int(hexpart, 16)))
                i += 2 + need
                continue
            if nxt not in _DOUBLE_ESCAPES:
                return None, "unknown escape in double-quoted scalar"
            conv = {
                "0": "\0", "a": "\a", "b": "\b", "t": "\t",
                "n": "\n", "v": "\v", "f": "\f", "r": "\r",
                "e": "\x1b",
            }.get(nxt, nxt)
            buf.append(conv)
            i += 2
            continue
        if ch == '"':
            return None, "unescaped quote in double-quoted scalar"
        buf.append(ch)
        i += 1
    return "".join(buf), None


def _parse_yaml_scalar(token: str, field: str) -> tuple[str | None, str | None]:
    t = token.strip()
    if t == "":
        return "", None
    if t.startswith("'"):
        if len(t) < 2 or not t.endswith("'"):
            return None, f"single-quoted scalar never closes for '{field}'"
        inner = t[1:-1].replace("''", "\x00")
        if "'" in inner:
            return None, f"bare single quote must be doubled for '{field}'"
        return inner.replace("\x00", "'"), None
    if t.startswith('"'):
        val, err = _parse_double_quoted(t)
        if err is not None:
            return None, f"{err} for '{field}'"
        return val, None
    return t, None


def parse_frontmatter_with_errors(text: str) -> tuple[dict[str, str] | None, str, list[str]]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None, text, ["missing frontmatter"]
    end_idx: int | None = None
    for i, line in enumerate(lines[1:], 1):
        if line == "---":
            end_idx = i
            break
    if end_idx is None:
        return None, text, ["unclosed frontmatter (missing closing '---' delimiter)"]

    fm: dict[str, str] = {}
    errors: list[str] = []
    for lineno, raw in enumerate(lines[1:end_idx], 2):
        if "\t" in raw:
            errors.append(f"line {lineno}: tab indentation is not allowed in frontmatter")
            continue
        code = _strip_yaml_comment(raw)
        if code.strip() == "":
            continue
        if raw.startswith(" "):
            errors.append(f"line {lineno}: unexpected leading indentation in frontmatter")
            continue
        if ":" not in code:
            errors.append(f"line {lineno}: expected 'key: value' mapping entry")
            continue
        k, _, rest = code.partition(":")
        key = k.strip()
        if not key:
            errors.append(f"line {lineno}: empty frontmatter key")
            continue
        if rest != "" and not rest.startswith(" "):
            errors.append(f"line {lineno}: mapping separator ':' for '{key}' must be followed by a space or end of line")
            continue
        if key in fm:
            errors.append(f"line {lineno}: duplicate frontmatter key '{key}'")
            continue
        val, err = _parse_yaml_scalar(rest, key)
        if err is not None:
            errors.append(f"line {lineno}: {err}")
            continue
        fm[key] = val if val is not None else ""
    return fm, "\n".join(lines[end_idx + 1:]), errors


def parse_frontmatter(text: str) -> tuple[dict | None, str]:
    fm, body, _ = parse_frontmatter_with_errors(text)
    return fm, body


def body_line_set(mf: Path) -> set[str]:
    _, body = parse_frontmatter(mf.read_text(encoding="utf-8", errors="replace"))
    return {l.strip() for l in body.splitlines() if l.strip()}


def check_index_integrity(index_path: Path, mem_files: list[Path]) -> dict[str, list]:
    """Orphans + dangling refs + MEMORY.md structural checks."""
    issues = {"orphans": [], "dangling": [], "structural": []}
    if not index_path.exists():
        issues["structural"].append({
            "file": "MEMORY.md",
            "issue": "missing MEMORY.md index",
            "severity": "critical" if mem_files else "warn",
        })
        for mf in mem_files:
            issues["orphans"].append({"file": mf.name, "severity": "warn"})
        return issues

    raw = index_path.read_text(encoding="utf-8")
    index_entries = {}
    for line in raw.splitlines():
        m = RE_INDEX_LINK.search(line)
        if m:
            fname = m.group(2)
            index_entries[fname] = line
            if len(line) > 150:
                issues["structural"].append({
                    "file": "MEMORY.md",
                    "issue": f"index line > 150 chars: {line[:80]}…",
                    "severity": "info",
                })

    total_non_empty = sum(1 for l in raw.splitlines() if l.strip())
    if total_non_empty > 200:
        issues["structural"].append({
            "file": "MEMORY.md",
            "issue": f"MEMORY.md has {total_non_empty} lines (limit 200)",
            "severity": "warn",
        })

    mem_names = {mf.name for mf in mem_files}
    for fname, line in index_entries.items():
        if fname not in mem_names:
            issues["dangling"].append({"entry": line.strip(), "file": fname, "severity": "critical"})

    for mf in mem_files:
        if mf.name not in index_entries:
            issues["orphans"].append({"file": mf.name, "severity": "warn"})

    return issues


def check_file_schema(mem_files: list[Path]) -> list[dict]:
    """Frontmatter completeness, type validity, required sections, fix-recipe/path-pinned/relative-date checks."""
    entries = []
    for mf in mem_files:
        text = mf.read_text(encoding="utf-8", errors="replace")
        fm, body, fm_errors = parse_frontmatter_with_errors(text)

        if fm is None:
            for err in fm_errors:
                entries.append({"file": mf.name, "issue": err, "severity": "critical"})
            continue

        for err in fm_errors:
            entries.append({"file": mf.name, "issue": err, "severity": "critical"})

        missing_keys = [k for k in ("name", "description", "type") if k not in fm]
        if missing_keys:
            entries.append({"file": mf.name, "issue": f"missing frontmatter keys: {missing_keys}", "severity": "critical"})

        empty_keys = [k for k in ("name", "description", "type") if k in fm and not fm[k].strip()]
        if empty_keys:
            entries.append({"file": mf.name, "issue": f"empty required frontmatter keys: {empty_keys}", "severity": "critical"})

        ftype = fm.get("type", "")
        if ftype and ftype not in VALID_TYPES:
            entries.append({"file": mf.name, "issue": f"unknown type: {ftype!r}", "severity": "warn"})

        if "originSessionId" not in fm:
            entries.append({"file": mf.name, "issue": "missing originSessionId", "severity": "info"})

        if ftype in ("feedback", "project"):
            if "**Why:**" not in body:
                entries.append({"file": mf.name, "issue": "missing **Why:** section", "severity": "warn"})
            if "**How to apply:**" not in body:
                entries.append({"file": mf.name, "issue": "missing **How to apply:** section", "severity": "warn"})

        if RE_FIX_RECIPE.search(body):
            entries.append({"file": mf.name, "issue": "fix-recipe content detected", "severity": "warn"})

        if RE_PATH_PINNED.search(body):
            entries.append({"file": mf.name, "issue": "possible path-pinned rule (file path or function name in body)", "severity": "warn"})

        if RE_RELATIVE_DATE.search(body):
            entries.append({"file": mf.name, "issue": "relative date in body — convert to absolute (YYYY-MM-DD)", "severity": "warn"})

    return entries


def scan_credentials(mem_files: list[Path]) -> list[dict]:
    """Credential pattern scan across all memory files."""
    entries = []
    for mf in mem_files:
        text = mf.read_text(encoding="utf-8", errors="replace")
        if RE_SECRETS.search(text):
            entries.append({"file": mf.name, "issue": "suspected credential — report it; make no redaction", "severity": "critical"})
    return entries


def check_near_duplicates(mem_files: list[Path]) -> list[dict]:
    """Jaccard similarity on body lines; flag pairs > 0.70."""
    entries = []
    files_list = list(mem_files)
    sets = {mf: body_line_set(mf) for mf in files_list}
    for i in range(len(files_list)):
        for j in range(i + 1, len(files_list)):
            a, b = files_list[i], files_list[j]
            sa, sb = sets[a], sets[b]
            union = sa | sb
            if not union:
                continue
            sim = len(sa & sb) / len(union)
            if sim > 0.70:
                entries.append({"a": a.name, "b": b.name, "similarity": round(sim, 2), "severity": "warn"})
    return entries


def _scan_rule_events(session_name: str, events: list[dict], rule: dict) -> tuple[dict | None, dict | None]:
    accepted_contradiction = None
    session_unverified = None
    idx = 0
    while idx < len(events):
        if events[idx]["role"] != "assistant":
            idx += 1
            continue
        asst_start = idx
        while idx < len(events) and events[idx]["role"] == "assistant":
            idx += 1
        asst_events = events[asst_start:idx]

        fb_start = idx
        while idx < len(events) and events[idx]["role"] == "user":
            idx += 1
        fb_text = " ".join(ev["text"] for ev in events[fb_start:idx] if ev["text"]).strip()
        has_correction = bool(fb_text and RE_CORRECTION.search(fb_text))

        for offset, ev in enumerate(asst_events):
            turn_index = asst_start + offset
            artifact_text = "\n".join(ev["artifacts"])
            forbidden = rule["forbidden_literals"]
            matched_literals = [lit for lit in forbidden if lit in artifact_text] if forbidden else []
            evidence: dict[str, object] | None = None
            if matched_literals:
                directly_rejected = has_correction and any(
                    _mentions_term(fb_text, lit) for lit in matched_literals
                )
                if directly_rejected:
                    continue
                evidence = {
                    "session": session_name,
                    "turn_index": turn_index,
                    "matched": matched_literals,
                }
            elif rule["kw_patterns"]:
                matched_kws = [
                    kw for kw, pat in zip(rule["topic_keywords"], rule["kw_patterns"])
                    if pat.search(ev["text"])
                ]
                if len(matched_kws) < min(2, len(rule["kw_patterns"])):
                    continue
                directly_rejected = has_correction and any(
                    _mentions_term(fb_text, kw) for kw in matched_kws
                )
                if directly_rejected:
                    continue
                evidence = {
                    "session": session_name,
                    "turn_index": turn_index,
                    "matched": matched_kws,
                }
            if evidence is None:
                continue
            if ev.get("uuid"):
                evidence["uuid"] = ev["uuid"]
            if ev.get("timestamp"):
                evidence["timestamp"] = ev["timestamp"]
            if fb_text:
                evidence["feedback"] = fb_text[:120]
            if has_correction:
                evidence["ambiguous_correction"] = True
                if session_unverified is None:
                    session_unverified = evidence
            elif matched_literals and accepted_contradiction is None:
                accepted_contradiction = evidence
            elif not matched_literals and session_unverified is None:
                session_unverified = evidence
    return accepted_contradiction, session_unverified


def _scan_sessions(
    session_glob: str,
    rules: list[dict],
) -> dict:
    """Enumerate session_glob once, stream each readable session into all feedback rules."""
    if not session_glob:
        return {
            "status": "not_provided",
            "session_glob": "",
            "matched": 0,
            "readable": 0,
            "incomplete": 0,
            "unreadable": 0,
            "incomplete_sessions": [],
            "unreadable_sessions": [],
        }

    session_files = sorted(set(glob_module.glob(session_glob)))
    if not session_files:
        return {
            "status": "no_matches",
            "session_glob": session_glob,
            "matched": 0,
            "readable": 0,
            "incomplete": 0,
            "unreadable": 0,
            "incomplete_sessions": [],
            "unreadable_sessions": [],
        }

    readable = 0
    incomplete_sessions: list[dict] = []
    unreadable_sessions: list[dict] = []

    for sf in session_files:
        session_name = os.path.basename(sf)
        try:
            events: list[dict] = []
            invalid_lines = 0
            with open(sf, "rb") as fh:
                for raw_bytes in fh:
                    try:
                        raw = raw_bytes.decode("utf-8")
                    except UnicodeDecodeError:
                        invalid_lines += 1
                        raw = raw_bytes.decode("utf-8", errors="replace")
                    raw = raw.strip()
                    if not raw:
                        continue
                    try:
                        obj = json.loads(raw)
                    except json.JSONDecodeError:
                        invalid_lines += 1
                        continue
                    if not isinstance(obj, dict):
                        invalid_lines += 1
                        continue
                    role = obj.get("type")
                    if role in ("user", "assistant"):
                        content = obj.get("message", {}).get("content", "")
                        text = (
                            content if isinstance(content, str)
                            else " ".join(
                                c.get("text", "") for c in content
                                if isinstance(c, dict) and c.get("type") == "text"
                            )
                        )
                        events.append({
                            "role": role,
                            "text": text,
                            "artifacts": _extract_written_artifacts(content) if role == "assistant" else [],
                            "uuid": obj.get("uuid"),
                            "timestamp": obj.get("timestamp"),
                        })
        except Exception as e:
            unreadable_sessions.append({
                "session": session_name,
                "error": str(e),
            })
            continue

        readable += 1
        if invalid_lines or not events:
            detail = {
                "session": session_name,
                "invalid_lines": invalid_lines,
            }
            if not events:
                detail["error"] = "no user or assistant events"
            incomplete_sessions.append(detail)

        if not rules:
            continue

        for rule in rules:
            contradiction, unverified = _scan_rule_events(session_name, events, rule)
            if contradiction is not None:
                rule["contradictions"].append(contradiction)
            elif unverified is not None:
                rule["unverified_candidates"].append(unverified)

    if readable == 0 and unreadable_sessions:
        status = "unavailable"
    elif unreadable_sessions or incomplete_sessions:
        status = "partial"
    else:
        status = "complete"

    return {
        "status": status,
        "session_glob": session_glob,
        "matched": len(session_files),
        "readable": readable,
        "incomplete": len(incomplete_sessions),
        "unreadable": len(unreadable_sessions),
        "incomplete_sessions": incomplete_sessions,
        "unreadable_sessions": unreadable_sessions,
    }


def _build_feedback_rule(mf: Path, body: str) -> dict | None:
    rule_section = body.split("**Why:**", 1)[0]
    first_line = next(
        (l.strip() for l in rule_section.splitlines() if l.strip() and not l.startswith("#") and not l.startswith("**")),
        "",
    )
    if not first_line:
        return None
    forbidden_literals = _extract_forbidden_literals(rule_section)
    topic_keywords = _extract_topic_keywords(first_line)
    if not forbidden_literals and not topic_keywords:
        return None
    return {
        "file": mf.name,
        "forbidden_literals": forbidden_literals,
        "topic_keywords": topic_keywords,
        "kw_patterns": [re.compile(rf"\b{re.escape(k)}\b", re.IGNORECASE) for k in topic_keywords],
        "contradictions": [],
        "unverified_candidates": [],
    }


def _format_feedback_findings(rule: dict, coverage: dict) -> list[dict]:
    findings: list[dict] = []
    contradictions = rule["contradictions"]
    unverified_candidates = rule["unverified_candidates"]
    unreadable_sessions = coverage["unreadable_sessions"]
    incomplete_sessions = coverage["incomplete_sessions"]

    if len(contradictions) >= 3:
        severity = "critical" if len(contradictions) >= 5 else "warn"
        entry = {
            "file": rule["file"],
            "issue": f"rule may be stale - forbidden pattern emitted without user correction in {len(contradictions)} sessions",
            "contradiction_count": len(contradictions),
            "sessions": [c["session"] for c in contradictions[:5]],
            "evidence": contradictions[:5],
            "severity": severity,
        }
        if coverage["status"] != "complete":
            entry["evidence_complete"] = False
        findings.append(entry)
    elif len(unverified_candidates) >= 3:
        entry = {
            "file": rule["file"],
            "issue": f"topic matched in {len(unverified_candidates)} sessions without user correction - unverified candidate; verify manually against STALENESS-RULES.md Step 2",
            "status": "unverified_candidate",
            "contradiction_count": 0,
            "candidate_sessions": [c["session"] for c in unverified_candidates[:5]],
            "evidence": unverified_candidates[:5],
            "severity": "info",
        }
        if coverage["status"] != "complete":
            entry["evidence_complete"] = False
        findings.append(entry)

    if coverage["status"] == "no_matches":
        findings.append({
            "file": rule["file"],
            "issue": f"staleness evidence unavailable — no session files matched glob: {coverage['session_glob']}",
            "severity": "warning",
            "coverage_status": "no_matches",
        })
    if unreadable_sessions:
        findings.append({
            "file": rule["file"],
            "issue": f"staleness evidence unavailable — {len(unreadable_sessions)} session(s) could not be read",
            "sessions": [s["session"] for s in unreadable_sessions[:5]],
            "severity": "warning",
            "unavailable_sessions": unreadable_sessions,
        })
    if incomplete_sessions:
        findings.append({
            "file": rule["file"],
            "issue": f"staleness evidence incomplete — {len(incomplete_sessions)} session(s) contained malformed or truncated JSONL record(s)",
            "sessions": [s["session"] for s in incomplete_sessions[:5]],
            "severity": "warning",
            "incomplete_sessions": incomplete_sessions,
        })
    return findings


def _has_historical_anchor(body: str, date_start: int) -> bool:
    """Return True if a historical-anchor phrase appears within 5 tokens before date_start."""
    prefix = body[:date_start]
    segment = _SENTENCE_SPLIT.split(prefix)[-1]
    tokens = _ANCHOR_TOKEN.findall(segment)
    window = " ".join(tokens[-_HISTORICAL_ANCHOR_WINDOW:])
    return RE_ANCHOR_PHRASE.search(window) is not None


def _mentions_term(text: str, term: str) -> bool:
    if not text or not term:
        return False
    low_term = term.lower()
    if re.match(r"^[a-z0-9_]+$", low_term):
        return re.search(rf"\b{re.escape(low_term)}\b", text, re.IGNORECASE) is not None
    return low_term in text.lower()


def check_staleness(mem_files: list[Path], session_glob: str) -> tuple[list[dict], dict]:
    """Past-date flags for project; dead-path flags for reference; session contradiction for feedback."""
    entries: list[dict] = []
    feedback_rules: list[dict] = []

    for mf in mem_files:
        text = mf.read_text(encoding="utf-8", errors="replace")
        fm, body = parse_frontmatter(text)
        if not fm:
            continue
        ftype = fm.get("type", "")

        if ftype == "project":
            for m in RE_DATE.finditer(body):
                try:
                    d = datetime.date.fromisoformat(m.group(1))
                except ValueError:
                    continue
                if d >= TODAY:
                    continue
                if _has_historical_anchor(body, m.start()):
                    continue
                entries.append({
                    "file": mf.name,
                    "issue": f"past date {m.group(1)} may be expired commitment",
                    "context": body[max(0, m.start() - 80):m.end() + 40].strip(),
                    "severity": "warn",
                })

        if ftype == "reference":
            for line in body.splitlines():
                stripped = line.strip()
                if stripped.startswith("path:"):
                    target = stripped.split(":", 1)[1].strip()
                    if target and not os.path.exists(target):
                        entries.append({"file": mf.name, "issue": f"reference target missing: {target}", "severity": "warn"})
                elif stripped.startswith("url:"):
                    entries.append({"file": mf.name, "issue": "url target not verified (HTTP checks out of scope)", "severity": "info"})

        if ftype == "feedback" and session_glob:
            rule = _build_feedback_rule(mf, body)
            if rule is not None:
                feedback_rules.append(rule)

    coverage = _scan_sessions(session_glob, feedback_rules)
    for rule in feedback_rules:
        entries.extend(_format_feedback_findings(rule, coverage))

    return entries, coverage


def _extract_forbidden_literals(text: str) -> list[str]:
    literals: list[str] = []
    for m in _PROHIBITION_BACKTICK.finditer(text):
        lit = m.group(1).strip()
        if lit and lit not in literals:
            literals.append(lit)
    return literals


def _extract_topic_keywords(first_line: str) -> list[str]:
    keywords: list[str] = []
    for word in re.findall(r"\b[a-zA-Z]{4,}\b", first_line):
        low = word.lower()
        if low in _TOPIC_STOPWORDS or low in keywords:
            continue
        keywords.append(low)
        if len(keywords) >= 5:
            break
    return keywords


def _extract_written_artifacts(content: object) -> list[str]:
    artifacts: list[str] = []
    if isinstance(content, str):
        artifacts.extend(_FENCED_BLOCK.findall(content))
        return artifacts
    if not isinstance(content, list):
        return artifacts
    for block in content:
        if not isinstance(block, dict):
            continue
        btype = block.get("type")
        if btype == "text":
            text = block.get("text", "")
            if isinstance(text, str):
                artifacts.extend(_FENCED_BLOCK.findall(text))
        elif btype == "tool_use":
            inp = block.get("input")
            if not isinstance(inp, dict):
                continue
            for key in _WRITE_INPUT_KEYS:
                val = inp.get(key)
                if isinstance(val, str) and val:
                    artifacts.append(val)
            for edits_key in ("Edits", "edits"):
                edits = inp.get(edits_key)
                if isinstance(edits, list):
                    for edit in edits:
                        if isinstance(edit, dict):
                            for k in ("new_string", "Replacement"):
                                v = edit.get(k)
                                if isinstance(v, str) and v:
                                    artifacts.append(v)
    return artifacts


def main():
    """Walk memory directory and session history, emit JSON audit report to stdout."""
    if len(sys.argv) < 2:
        print("Usage: audit-memory.py <memory_dir> [session_history_glob]", file=sys.stderr)
        sys.exit(1)

    memory_dir   = Path(sys.argv[1])
    session_glob = sys.argv[2] if len(sys.argv) > 2 else ""

    if not memory_dir.is_dir():
        print(f"ERROR: memory dir not found: {memory_dir}", file=sys.stderr)
        sys.exit(1)

    mem_files  = sorted(f for f in memory_dir.glob("*.md") if f.name != "MEMORY.md")
    index_path = memory_dir / "MEMORY.md"

    idx       = check_index_integrity(index_path, mem_files)
    schema    = check_file_schema(mem_files)
    creds     = scan_credentials(mem_files)
    near_dups = check_near_duplicates(mem_files)
    staleness, session_coverage = check_staleness(mem_files, session_glob)

    report = {
        "orphans":          idx["orphans"],
        "dangling":         idx["dangling"],
        "near_duplicates":  near_dups,
        "structural":       idx["structural"] + schema + creds,
        "staleness":        staleness,
        "session_coverage": session_coverage,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
