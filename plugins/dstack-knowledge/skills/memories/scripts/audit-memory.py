#!/usr/bin/env python3
"""
audit-memory.py <memory_dir> [session_history_glob]
Walks the memory directory and session history, emits a JSON audit report to stdout.
Diagnostics go to stderr. Exit 1 on fatal error, 2 for blocked session coverage.

Report shape:
{
  "coverage":        {"status": "complete|blocked", "matched": 0, "readable": 0, "incomplete": 0, "unreadable": 0, "errors": []},
  "orphans":         [{"file": "...", "severity": "warn"}],
  "dangling":        [{"entry": "...", "file": "...", "severity": "critical"}],
  "near_duplicates": [{"a": "...", "b": "...", "similarity": 0.82, "severity": "warn"}],
  "structural":      [{"file": "...", "issue": "...", "severity": "warn|critical|info"}],
  "staleness":       [{"file": "...", "evidence": [...], "severity": "warn|critical"}]
}
"""
from __future__ import annotations

import datetime
import glob as glob_module
import json
import os
import re
import sys
from dataclasses import dataclass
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
RE_CORRECTION = re.compile(
    r"\b(?:never|stop|avoid|don'?t|do not|wrong|not that|instead|must not|should not)\b",
    re.IGNORECASE,
)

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

def scalar(raw: str) -> str:
    if "\t" in raw:
        raise ValueError("tab in scalar")
    value = raw.strip()
    if value.startswith("'"):
        match = re.fullmatch(r"'((?:[^']|'')*)'(?: +#.*)?", value)
        if not match:
            raise ValueError("invalid single-quoted value")
        return match[1].replace("''", "'")
    if value.startswith('"'):
        decoded, end = json.JSONDecoder().raw_decode(value)
        if not re.fullmatch(r"(?: +#.*)?", value[end:]):
            raise ValueError("unexpected text after quoted value")
        return decoded
    value = re.split(r"(?:^| +)#", value, maxsplit=1)[0]
    if not value or value.lower() in {"null", "~"}:
        return ""
    if value.lower() in {"true", "false"} or re.fullmatch(r"[-+]?\d+(?:\.\d+)?", value):
        raise ValueError("quote a boolean or number to use it as text")
    if value[0] in "[]{}&*!|>%@#," or re.search(r"^[-?:](?: |$)|:(?: |$)", value):
        raise ValueError("quote this value")
    return value


@dataclass(frozen=True)
class Memory:
    name: str
    text: str
    fields: dict[str, str]
    body: str
    error: str = ""


def read_memory(path: Path) -> Memory:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return Memory(path.name, text, {}, text, "line 1: missing exact opening delimiter")
    try:
        end = lines.index("---", 1)
    except ValueError:
        return Memory(path.name, text, {}, text, "missing exact closing delimiter")
    fields: dict[str, str] = {}
    body = "\n".join(lines[end + 1:])
    for number, line in enumerate(lines[1:end], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, separator, raw = line.partition(":")
        try:
            if not separator or (raw and not raw.startswith(" ")) or not re.fullmatch(r"[A-Za-z_][\w-]*", key):
                raise ValueError("expected an unindented key and a space after ':'")
            if key in fields:
                raise ValueError(f"duplicate key {key}")
            fields[key] = scalar(raw)
        except ValueError as error:
            return Memory(path.name, text, {}, body, f"line {number}: {error}")
    missing = [key for key in ("name", "description", "type") if not fields.get(key, "").strip()]
    if missing:
        return Memory(path.name, text, {}, body, f"missing or empty fields: {', '.join(missing)}")
    return Memory(path.name, text, fields, body)


def check_index_integrity(index_path: Path, mem_files: list[Memory]) -> dict[str, list]:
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


def check_file_schema(mem_files: list[Memory]) -> list[dict]:
    """Frontmatter completeness, type validity, required sections, fix-recipe/path-pinned/relative-date checks."""
    entries = []
    for mf in mem_files:
        if mf.error:
            entries.append({"file": mf.name, "issue": mf.error, "severity": "critical"})
            continue
        fm, body = mf.fields, mf.body
        ftype = fm["type"]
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


def scan_credentials(mem_files: list[Memory]) -> list[dict]:
    """Credential pattern scan across all memory files."""
    entries = []
    for mf in mem_files:
        if RE_SECRETS.search(mf.text):
            entries.append({"file": mf.name, "issue": "suspected credential — run memory-sanitize", "severity": "critical"})
    return entries


def check_near_duplicates(mem_files: list[Memory]) -> list[dict]:
    """Jaccard similarity on body lines; flag pairs > 0.70."""
    entries = []
    files_list = [mf.name for mf in mem_files]
    sets = {mf.name: {line.strip() for line in mf.body.splitlines() if line.strip()} for mf in mem_files}
    for i in range(len(files_list)):
        for j in range(i + 1, len(files_list)):
            a, b = files_list[i], files_list[j]
            sa, sb = sets[a], sets[b]
            union = sa | sb
            if not union:
                continue
            sim = len(sa & sb) / len(union)
            if sim > 0.70:
                entries.append({"a": a, "b": b, "similarity": round(sim, 2), "severity": "warn"})
    return entries


def check_staleness(mem_files: list[Memory], session_glob: str) -> tuple[list[dict], dict]:
    entries = []
    rules = []
    for mf in mem_files:
        body = mf.body
        ftype = mf.fields.get("type")
        if ftype == "project":
            previous_date = 0
            for m in RE_DATE.finditer(body):
                clause = re.split(r"[.!?;\n]", body[previous_date:m.start()])[-1]
                previous_date = m.end()
                try:
                    d = datetime.date.fromisoformat(m.group(1))
                except ValueError:
                    continue
                if d >= TODAY:
                    continue
                prefix = " ".join(re.findall(r"\w+", clause)[-5:])
                if RE_ANCHOR_PHRASE.search(prefix):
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

        if ftype == "feedback":
            claim = body.split("**Why:**", 1)[0]
            lead = next((line for line in claim.splitlines() if line.strip() and not line.startswith(("#", "**"))), "")
            terms = _extract_topic_keywords(lead)
            patterns = tuple(re.compile(rf"\b{re.escape(term)}\b", re.I) for term in terms)
            rules.append(Rule(mf.name, tuple(_extract_forbidden_literals(claim)), patterns))

    findings, coverage = scan_sessions(rules, session_glob)
    return entries + findings, coverage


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


@dataclass(frozen=True)
class Rule:
    file: str
    forbidden: tuple[str, ...]
    topics: tuple[re.Pattern[str], ...]


@dataclass(frozen=True)
class Action:
    turn: str
    literals: tuple[str, ...]


def turn_content(message: object) -> tuple[str, str]:
    if not isinstance(message, dict):
        raise ValueError("missing message")
    content = message.get("content")
    if isinstance(content, str):
        return content, "\n".join(_extract_written_artifacts(content))
    if not isinstance(content, list) or not content:
        raise ValueError("invalid message content")
    parts = []
    for block in content:
        if not isinstance(block, dict) or not isinstance(block.get("type"), str):
            raise ValueError("invalid message block")
        if block["type"] == "text":
            if not isinstance(block.get("text"), str):
                raise ValueError("invalid text block")
            parts.append(block["text"])
        elif block["type"] == "tool_use" and not isinstance(block.get("input"), dict):
            raise ValueError("invalid tool input")
    return " ".join(parts), "\n".join(_extract_written_artifacts(content))


def scan_session(path: Path, rules: list[Rule]) -> tuple[dict[str, dict], dict[str, dict], bool, str]:
    pending: dict[str, Action] = {}
    accepted: dict[str, dict] = {}
    uncertain: dict[str, dict] = {}
    seen_turn = False
    problem = ""

    def resolve(reply: str, reply_id: str, missing: bool = False) -> None:
        correction = RE_CORRECTION.search(reply)
        for file, action in pending.items():
            evidence = {"session": path.name, "turn": action.turn, "reply": reply_id}
            if missing:
                uncertain[file] = {**evidence, "reason": "incomplete transcript"}
            elif correction:
                if not any(lit.casefold() in reply.casefold() for lit in action.literals):
                    uncertain[file] = {**evidence, "reason": "ambiguous correction"}
            elif action.literals:
                accepted[file] = evidence
            else:
                uncertain[file] = {**evidence, "reason": "topic only"}
        pending.clear()

    try:
        with path.open("rb") as stream:
            for number, raw in enumerate(stream, 1):
                if not raw.strip():
                    continue
                try:
                    event = json.loads(raw.decode("utf-8"))
                    if not isinstance(event, dict) or not isinstance(event.get("type"), str):
                        raise ValueError("expected a typed session event")
                    if event["type"] not in ("assistant", "user"):
                        continue
                    turn = event.get("uuid", f"line {number}")
                    if not isinstance(turn, str) or not turn.strip():
                        raise ValueError("invalid turn ID")
                    text, artifacts = turn_content(event.get("message"))
                except ValueError as error:
                    problem = problem or f"line {number}: {error}"
                    resolve("", "", missing=True)
                    continue
                seen_turn = True
                if event["type"] == "user":
                    if text.strip():
                        resolve(text, turn)
                    continue
                for rule in rules:
                    literals = tuple(lit for lit in rule.forbidden if lit in artifacts)
                    if literals:
                        pending[rule.file] = Action(turn, literals)
                    elif rule.file not in pending and rule.topics:
                        matches = sum(1 for term in rule.topics if term.search(text))
                        if matches >= min(2, len(rule.topics)):
                            pending[rule.file] = Action(turn, ())
        if not seen_turn:
            problem = problem or "no conversation turns"
        resolve("", "", missing=bool(problem))
    except OSError as error:
        resolve("", "", missing=True)
        return accepted, uncertain, False, str(error)
    return accepted, uncertain, True, problem


def scan_sessions(rules: list[Rule], pattern: str) -> tuple[list[dict], dict]:
    paths = sorted(glob_module.glob(pattern))
    errors = []
    incomplete = unreadable = 0
    confirmed: dict[str, list[dict]] = {rule.file: [] for rule in rules}
    candidates: dict[str, list[dict]] = {rule.file: [] for rule in rules}
    for filename in paths:
        path = Path(filename)
        accepted, uncertain, readable, problem = scan_session(path, rules)
        if problem:
            if readable:
                incomplete += 1
            else:
                unreadable += 1
            errors.append({"session": path.name, "error": problem})
        for file, evidence in accepted.items():
            confirmed[file].append(evidence)
        for file, evidence in uncertain.items():
            if file not in accepted:
                candidates[file].append(evidence)

    coverage = {
        "status": "complete" if paths and not errors else "blocked",
        "matched": len(paths),
        "readable": len(paths) - unreadable,
        "incomplete": incomplete,
        "unreadable": unreadable,
        "errors": errors,
    }
    entries = []
    for file, evidence_rows in confirmed.items():
        count = len(evidence_rows)
        if count >= 3 or (count and coverage["status"] == "blocked"):
            sample = sorted(evidence_rows, key=lambda row: row["turn"])[:5]
            entries.append({
                "file": file,
                "issue": f"forbidden pattern emitted without user correction in {count} sessions",
                "contradiction_count": count,
                "sessions": [row["session"] for row in sample],
                "evidence": sample,
                "severity": "critical" if count >= 5 else "warn" if count >= 3 else "info",
            })
        reviews = candidates[file]
        if len(reviews) >= 3 or any(row["reason"] != "topic only" for row in reviews):
            sample = sorted(reviews, key=lambda row: row["turn"])[:5]
            entries.append({
                "file": file,
                "issue": f"verify possible violations in {len(reviews)} sessions manually",
                "status": "unverified_candidate",
                "contradiction_count": 0,
                "candidate_sessions": [row["session"] for row in sample],
                "evidence": sample,
                "severity": "info",
            })
    return entries, coverage


def main() -> None:
    """Walk memory directory and session history, emit JSON audit report to stdout."""
    if len(sys.argv) < 2:
        print("Usage: audit-memory.py <memory_dir> [session_history_glob]", file=sys.stderr)
        sys.exit(1)

    memory_dir   = Path(sys.argv[1])
    session_glob = sys.argv[2] if len(sys.argv) > 2 else ""

    if not memory_dir.is_dir():
        print(f"ERROR: memory dir not found: {memory_dir}", file=sys.stderr)
        sys.exit(1)

    mem_files  = [read_memory(f) for f in sorted(memory_dir.glob("*.md")) if f.name != "MEMORY.md"]
    index_path = memory_dir / "MEMORY.md"

    idx       = check_index_integrity(index_path, mem_files)
    schema    = check_file_schema(mem_files)
    creds     = scan_credentials(mem_files)
    near_dups = check_near_duplicates(mem_files)
    staleness, coverage = check_staleness(mem_files, session_glob)

    report = {
        "coverage":        coverage,
        "orphans":         idx["orphans"],
        "dangling":        idx["dangling"],
        "near_duplicates": near_dups,
        "structural":      idx["structural"] + schema + creds,
        "staleness":       staleness,
    }
    print(json.dumps(report, indent=2))
    if coverage["status"] == "blocked":
        sys.exit(2)


if __name__ == "__main__":
    main()
