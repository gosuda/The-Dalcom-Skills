#!/usr/bin/env python3
from __future__ import annotations
import ast
import json
import re
import string
import sys
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_KEYS = {"name", "description", "disable-model-invocation", "argument-hint", "allowed-tools"}
BOOLEAN_VALUES = {"true", "True", "TRUE", "false", "False", "FALSE"}
REQUIRED_KEYS = ("name", "description")
PLAIN_INDICATORS = "[]{}&*!|>%@`\"'#,"
PLAIN_INDICATORS_BEFORE_SPACE = "-?:"
DOUBLE_QUOTED_ESCAPES = set('"/\\bfnrtu')
UNICODE_ESCAPE_DIGITS = 4


def scan_single_quoted(value: str) -> str | None:
    i = 1
    while i < len(value):
        c = value[i]
        if c != "'":
            i += 1
            continue
        if value[i + 1 : i + 2] == "'":
            i += 2
            continue
        rest = value[i + 1 :].strip()
        if rest:
            return f"content after the closing quote: {rest[:40]!r}"
        return None
    return "single-quoted scalar never closes"


def scan_double_quoted(value: str) -> str | None:
    i = 1
    while i < len(value):
        c = value[i]
        if c == "\\":
            nxt = value[i + 1 : i + 2]
            if not nxt:
                return "double-quoted scalar ends on a backslash"
            shown = "\\" + nxt
            if nxt not in DOUBLE_QUOTED_ESCAPES:
                return f"unsupported escape {shown!r} in a double-quoted scalar: only the portable subset is supported"
            if nxt == "u":
                digits = value[i + 2 : i + 2 + UNICODE_ESCAPE_DIGITS]
                if len(digits) < UNICODE_ESCAPE_DIGITS or any(d not in string.hexdigits for d in digits):
                    return f"escape {shown!r} needs {UNICODE_ESCAPE_DIGITS} hex digits, got {digits!r}"
                codepoint = int(digits, 16)
                if 0xD800 <= codepoint <= 0xDFFF:
                    return f"escape '\\u{digits}' is a surrogate escape (U+{codepoint:04X})"
                i += 2 + UNICODE_ESCAPE_DIGITS
                continue
            i += 2
            continue
        if ord(c) < 0x20:
            return f"unescaped control character U+{ord(c):04X} in a double-quoted scalar"
        if c == '"':
            rest = value[i + 1 :].strip()
            if rest:
                return f"content after the closing quote: {rest[:40]!r}"
            return None
        i += 1
    return "double-quoted scalar never closes"


def scan_plain(value: str) -> str | None:
    if value[0] in PLAIN_INDICATORS:
        return f"plain scalar starts with the indicator character {value[0]!r}"
    if value[0] in PLAIN_INDICATORS_BEFORE_SPACE and (len(value) == 1 or value[1].isspace()):
        return f"plain scalar starts with the indicator character {value[0]!r} followed by a space"
    if ": " in value or value.endswith(":"):
        return "plain scalar contains ': ', which a parser reads as a nested mapping"
    if " #" in value:
        return "plain scalar contains ' #', which a parser reads as a comment"
    return None


def check_frontmatter(text: str) -> list[str]:
    reasons = []
    seen = []
    closing = False
    opened = False

    def iter_lines() -> Iterator[str]:
        pos = 0
        for match in re.finditer(r"\r\n|\r|\n", text):
            yield text[pos:match.start()]
            pos = match.end()
        if pos < len(text):
            yield text[pos:]

    for lineno, line in enumerate(iter_lines(), 1):
        if lineno == 1:
            if line != "---":
                return ["missing opening frontmatter fence"]
            opened = True
            continue
        if line.rstrip(" \t") == "---":
            closing = True
            break
        if not line.strip():
            continue
        if line[0].isspace():
            reasons.append(f"line {lineno}: indented continuation line is outside the supported shape")
            continue
        key, sep, raw = line.partition(":")
        if not sep or not key or not all(c.isalnum() or c in "_-" for c in key):
            reasons.append(f"line {lineno}: not a 'key: value' pair")
            continue
        if raw and raw[0] not in " \t":
            reasons.append(f"line {lineno}: key {key!r} has no space after its colon")
            continue
        seen.append(key)
        if key not in ALLOWED_KEYS:
            reasons.append(f"line {lineno}: unknown key {key!r}")
        value = raw.strip()
        if not value:
            reasons.append(f"line {lineno}: key {key!r} has an empty value")
            continue
        if key == "disable-model-invocation":
            token = raw.strip(" \t")
            if token not in BOOLEAN_VALUES:
                reasons.append(f"line {lineno}: key {key!r} must be an unquoted boolean (true, True, TRUE, false, False, FALSE), got {token!r}")
                continue
        why = (
            scan_single_quoted(value) if value[0] == "'"
            else scan_double_quoted(value) if value[0] == '"'
            else scan_plain(value)
        )
        if why:
            reasons.append(f"line {lineno}: key {key!r}: {why}")

    if not opened:
        return ["missing opening frontmatter fence"]
    if not closing:
        return ["missing closing frontmatter fence"]
    for key in REQUIRED_KEYS:
        if key not in seen:
            reasons.append(f"missing required key {key!r}")
    for key in sorted({k for k in seen if seen.count(k) > 1}):
        reasons.append(f"duplicate key {key!r}")
    return reasons


def catalog_skills() -> Iterator[tuple[str, str, Path]]:
    catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text("utf-8"))
    if catalog.get("schema") != "odin-plugin-catalog/v1":
        raise SystemExit(f"unexpected catalog schema: {catalog.get('schema')}")
    for entry in catalog["entries"]:
        skills_dir = ROOT / entry["directory"] / "skills"
        if not skills_dir.is_dir():
            continue
        for slug in sorted(d.name for d in skills_dir.iterdir() if d.is_dir()):
            yield entry["id"], slug, skills_dir / slug / "SKILL.md"


CASES = [
    ("a properly escaped apostrophe is clean",
     "---\nname: x\ndescription: 'Use when it''s needed. Not for other things.'\n---\n", True),
    ("an unescaped apostrophe mid-scalar is caught",
     "---\nname: x\ndescription: 'Use when it's needed. Not for other things.'\n---\n", False),
    ("a scalar that never closes is caught",
     "---\nname: x\ndescription: 'Use when needed.\n---\n", False),
    ("trailing content after the closing quote is caught",
     "---\nname: x\ndescription: 'Use when needed.' stray\n---\n", False),
    ("a plain scalar is clean",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: true\n---\n", True),
    ("a plain scalar carrying ': ' is caught",
     "---\nname: a: b\ndescription: 'y'\n---\n", False),
    ("a plain scalar opening a flow sequence is caught",
     "---\nname: x\ndescription: 'y'\nallowed-tools: [Read, Bash]\n---\n", False),
    ("a missing required key is caught",
     "---\nname: x\n---\n", False),
    ("an unknown key is caught",
     "---\nname: x\ndescription: 'y'\nlicense: MIT\n---\n", False),
    ("a duplicate key is caught",
     "---\nname: x\ndescription: 'y'\ndescription: 'z'\n---\n", False),
    ("an indented continuation line is caught",
     "---\nname: x\ndescription: 'y'\n  continued: here\n---\n", False),
    ("a missing closing fence is caught",
     "---\nname: x\ndescription: 'y'\n", False),
    ("a double-quoted scalar with an escaped quote is clean",
     '---\nname: x\ndescription: "Use when \\"quoted\\" text appears."\n---\n', True),
    ("an empty value is caught",
     "---\nname: x\ndescription:\n---\n", False),
    ("a backslash before a literal tab is caught",
     '---\nname: x\ndescription: "a \\\tb"\n---\n', False),
    ("a non-breaking space after the colon is caught",
     "---\nname:\u00a0x\ndescription: 'y'\n---\n", False),
    ("a colon with no space after it is caught",
     "---\nname:x\ndescription: 'y'\n---\n", False),
    ("a plain scalar opening a sequence entry is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: - true\n---\n", False),
    ("a negative number is still a clean plain scalar",
     "---\nname: -1\ndescription: 'y'\n---\n", True),
    ("a short hex escape is caught",
     '---\nname: x\ndescription: "Use when \\x2 appears."\n---\n', False),
    ("a non-hex digit in a hex escape is caught",
     '---\nname: x\ndescription: "Use when \\xZZ appears."\n---\n', False),
    ("a \\x escape is outside the portable subset",
     '---\nname: x\ndescription: "Use when \\x41 appears."\n---\n', False),
    ("an unknown double-quoted escape is caught",
     '---\nname: x\ndescription: "Use when \\q appears."\n---\n', False),
    ("a double-quoted scalar ending on a backslash is caught",
     '---\nname: x\ndescription: "Use when needed.\\\n---\n', False),
    ("a short \\x hex escape is caught",
     '---\nname: x\ndescription: "Use when \\x4 appears."\n---\n', False),
    ("a short \\u hex escape is caught",
     '---\nname: x\ndescription: "Use when \\u041 appears."\n---\n', False),
    ("a four-digit \\u hex escape is clean",
     '---\nname: x\ndescription: "Use when \\u0041 appears."\n---\n', True),
    ("portable \\/ \\b \\f \\r \\t \\\\ escapes in a double-quoted description are clean",
     '---\nname: x\ndescription: "Use when \\/ \\b \\f \\r \\t \\\\ appears."\n---\n', True),
    ("a \\a escape is caught",
     '---\nname: x\ndescription: "Use when \\a appears."\n---\n', False),
    ("a \\0 escape is caught",
     '---\nname: x\ndescription: "Use when \\0 appears."\n---\n', False),
    ("an \\e escape is caught",
     '---\nname: x\ndescription: "Use when \\e appears."\n---\n', False),
    ("a \\ud800 surrogate escape is caught",
     '---\nname: x\ndescription: "Use when \\ud800 appears."\n---\n', False),
    ("a \\uD83D\\uDE00 surrogate pair escape is caught",
     '---\nname: x\ndescription: "Use when \\uD83D\\uDE00 appears."\n---\n', False),
    ("a literal tab inside a double-quoted scalar is caught",
     '---\nname: x\ndescription: "Use when\tneeded."\n---\n', False),
    ("an eight-digit \\U escape is outside the portable subset",
     '---\nname: x\ndescription: "Use when \\U00000041 appears."\n---\n', False),
    ("a True disable flag is clean",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: True\n---\n", True),
    ("a TRUE disable flag is clean",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: TRUE\n---\n", True),
    ("a False disable flag is clean",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: False\n---\n", True),
    ("a FALSE disable flag is clean",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: FALSE\n---\n", True),
    ("a CRLF header with a TRUE disable flag is clean",
     "---\r\nname: x\r\ndescription: 'y'\r\ndisable-model-invocation: TRUE\r\n---\r\n", True),
    ("a spaces/tabs-padded true disable flag is clean",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: \t true \t\n---\n", True),
    ("a disable flag surrounded by \\u0085 characters is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: \u0085true\u0085\n---\n", False),
    ("a disable flag in the body after the closing fence is ignored",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: true\n---\ndisable-model-invocation: false\n", True),
    ("a double-quoted disable flag is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: \"true\"\n---\n", False),
    ("a single-quoted disable flag is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: 'true'\n---\n", False),
    ("a yes disable flag is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: yes\n---\n", False),
    ("a mixed-case tRue disable flag is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: tRue\n---\n", False),
    ("an empty disable flag value is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation:\n---\n", False),
    ("a disable flag with trailing words is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: true later\n---\n", False),
    ("a disable flag with a trailing comment is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: true # later\n---\n", False),
    ("a duplicate disable flag is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: true\ndisable-model-invocation: false\n---\n", False),
    ("an indented disable flag is caught",
     "---\nname: x\ndescription: 'y'\n  disable-model-invocation: true\n---\n", False),
    ("a disable flag with no space after the colon is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation:true\n---\n", False),
    ("a polluted closing fence is caught",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: true\n--- # end\n", False),
    ("a closing fence with a trailing space is clean",
     "---\nname: x\ndescription: 'y'\ndisable-model-invocation: true\n--- \n", True),
    ("an empty header stops at the first closing fence",
     "---\n---\nname: x\ndescription: 'y'\n---\n", False),
]


MIN_PYTHON = (3, 9)


def source_backslash_in_fstring(text: str | None = None) -> list[int]:
    text = Path(__file__).read_text("utf-8") if text is None else text
    try:
        tree = ast.parse(text, feature_version=MIN_PYTHON)
    except SyntaxError as e:
        return [e.lineno or 0]
    if sys.version_info < (3, 12):
        return []
    return sorted(
        {
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.FormattedValue)
            and "\\" in (ast.get_source_segment(text, node) or "")
        }
    )


def _has_bit_or(node: ast.AST) -> bool:
    return any(isinstance(n, ast.BitOr) for n in ast.walk(node))


def source_runtime_union_without_future(text: str | None = None) -> list[int]:
    text = Path(__file__).read_text("utf-8") if text is None else text
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "__future__":
            if any(a.name == "annotations" for a in node.names):
                return []
    if MIN_PYTHON >= (3, 10):
        return []
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            annotations = [a.annotation for a in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs) if a.annotation is not None]
            if node.args.vararg and node.args.vararg.annotation is not None:
                annotations.append(node.args.vararg.annotation)
            if node.args.kwarg and node.args.kwarg.annotation is not None:
                annotations.append(node.args.kwarg.annotation)
            if node.returns is not None:
                annotations.append(node.returns)
            if any(_has_bit_or(a) for a in annotations):
                bad.append(node.lineno)
        elif isinstance(node, ast.AnnAssign):
            if _has_bit_or(node.annotation):
                bad.append(node.lineno)
    return sorted(set(bad))


BS = chr(92)
NL = chr(10)
Q = chr(39)
T3 = Q * 3

COMPAT_CASES = [
    ("legal escape in literal part", 'x = f"a' + BS + 'nb{value}"', False),
    ("legal tab literal, two fields", 'x = f"' + BS + 't{a}-{b}"', False),
    ("legal escape, no f-string", 'x = "a' + BS + 'nb"', False),
    ("legal plain field", 'x = f"{value}"', False),
    ("legal nested quotes, no backslash", 'x = f"{d[' + Q + "k" + Q + ']}"', False),
    ("backslash inside field", 'x = f"{ ' + Q + BS + 'n' + Q + '.join(v) }"', True),
    ("mixed-case Rf prefix", 'x = Rf"{ ' + Q + BS + 't' + Q + '.join(v) }"', True),
    ("triple-quoted f-string", 'x = f' + T3 + '{ ' + Q + BS + 'n' + Q + '.join(v) }' + T3, True),
    ("line continuation in field", 'x = f"{x ' + BS + NL + ' + y}"', True),
    ("string constant escape in field", 'x = f"{' + Q + 'x' + BS + 'n' + Q + '}"', True),
    ("match statement (3.10 grammar)", "match x:" + NL + "    case 1: pass" + NL, True),
    ("type param list (3.12 grammar)", "def f[T](x: T) -> T: return x" + NL, True),
    ("walrus (3.8, legal)", "if (n := 1): pass" + NL, False),
]


RUNTIME_UNION_CASES = [
    ("positional-only argument", "def f(x: int | None, /): pass", True),
    ("positional argument", "def f(x: int | None): pass", True),
    ("keyword-only argument", "def f(*, x: int | None): pass", True),
    ("variadic positional argument", "def f(*args: int | None): pass", True),
    ("variadic keyword argument", "def f(**kwargs: int | None): pass", True),
    ("return annotation", "def f() -> int | None: pass", True),
    ("async function annotation", "async def f() -> int | None: pass", True),
    ("module annotation", "value: int | None = None", True),
    ("class annotation", "class C:\n    value: int | None = None", True),
    ("postponed annotations", "from __future__ import annotations\ndef f(x: int | None) -> int | None: pass", False),
    ("quoted annotations", 'def f(x: "int | None") -> "int | None": pass', False),
    ("value bitwise operation", "mask = 1 | 2", False),
]

DIAGNOSTIC_CASES = [
    ("short \\x escape is diagnosed at line 3 key description while adjacent \\u0041 is accepted",
     '---\nname: x\ndescription: "Use when \\x4 appears."\nargument-hint: "Use when \\u0041 appears."\n---\n',
     "line 3", "key 'description'"),
    ("invalid \\xZZ escape is diagnosed at line 3 key description while adjacent \\u0041 is accepted",
     '---\nname: x\ndescription: "Use when \\xZZ appears."\nargument-hint: "Use when \\u0041 appears."\n---\n',
     "line 3", "key 'description'"),
    ("a \\x escape is diagnosed at line 3 key description",
     '---\nname: x\ndescription: "Use when \\x41 appears."\n---\n',
     "line 3", "key 'description'"),
    ("short \\u041 escape is diagnosed at line 3 key description while adjacent \\u0041 is accepted",
     '---\nname: x\ndescription: "Use when \\u041 appears."\nargument-hint: "Use when \\u0041 appears."\n---\n',
     "line 3", "key 'description'"),
    ("valid \\u0041 escape has no diagnostic",
     '---\nname: x\ndescription: "Use when \\u0041 appears."\n---\n',
     None, None),
    ("an eight-digit \\U escape is diagnosed at line 3 key description",
     '---\nname: x\ndescription: "Use when \\U00000041 appears."\n---\n',
     "line 3", "key 'description'"),
]


def self_test() -> None:
    passed = 0
    total = len(CASES) + len(COMPAT_CASES) + len(RUNTIME_UNION_CASES) + len(DIAGNOSTIC_CASES) + 5
    bad = source_backslash_in_fstring()
    label = f"this gate parses on python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}"
    if bad:
        print(f"FAIL: {label} (line(s) {bad})", file=sys.stderr)
    else:
        passed += 1
        print(f"PASS: {label}")
    bad = source_runtime_union_without_future()
    label = f"no runtime-evaluated X | Y annotations under python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} without a future import"
    if bad:
        print(f"FAIL: {label} (line(s) {bad})", file=sys.stderr)
    else:
        passed += 1
    for label, snippet, want_detected in COMPAT_CASES:
        got_detected = bool(source_backslash_in_fstring(snippet))
        if got_detected == want_detected:
            passed += 1
            print(f"PASS: compat case, {label}")
        else:
            print(f"FAIL: compat case, {label}", file=sys.stderr)
    for label, snippet, want_detected in RUNTIME_UNION_CASES:
        got_detected = bool(source_runtime_union_without_future(snippet))
        if got_detected == want_detected:
            passed += 1
            print(f"PASS: runtime union case, {label}")
        else:
            print(f"FAIL: runtime union case, {label}", file=sys.stderr)
    first_name, class_name, field_name, last_name = "first", "C", "value", "last"
    layouts = [
        ("single-line declarations", [
            f"def {first_name}(x: int | None) -> int | None: pass",
            f"\nclass {class_name}:\n    {field_name}: str | None = None",
            f"\n\nasync def {last_name}(*args: bytes | None): pass",
        ]),
        ("wrapped declarations", [
            f"def {first_name}(\n    x: int | None,\n) -> int | None: pass",
            f"\nclass {class_name}:\n    {field_name}: (\n        str | None\n    ) = None",
            f"\n\nasync def {last_name}(\n    *args: bytes | None,\n): pass",
        ]),
        ("harmless declarations around wrapped inputs", [
            f"unused: int\n\ndef {first_name}(\n    x: int | None,\n) -> int | None:\n    unused: int\n    pass",
            f"\nclass {class_name}:\n    unused: int\n    {field_name}: (\n        str | None\n    ) = None",
            f"\n\nasync def {last_name}(\n    *args: bytes | None,\n):\n    unused: int\n    pass",
        ]),
    ]
    for label, fragments in layouts:
        compound = "\n".join(fragments)
        declarations = ast.parse(compound).body
        functions = {
            node.name: node
            for node in declarations
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        owner = next(
            node for node in declarations
            if isinstance(node, ast.ClassDef) and node.name == class_name
        )
        field = next(
            node for node in owner.body
            if isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == field_name
        )
        expected = sorted([
            functions[first_name].lineno,
            field.lineno,
            functions[last_name].lineno,
        ])
        diagnostics = source_runtime_union_without_future(compound)
        if diagnostics == expected:
            passed += 1
            print(f"PASS: every runtime union violation has one ordered diagnostic, {label}")
        else:
            print(f"FAIL: runtime union diagnostics, {label}: {diagnostics}", file=sys.stderr)
    for label, text, want_line, want_key in DIAGNOSTIC_CASES:
        reasons = check_frontmatter(text)
        if want_line is None:
            ok = not reasons
        else:
            ok = (
                len(reasons) == 1
                and reasons[0].startswith(want_line + ":")
                and want_key in reasons[0]
                and "line 4" not in reasons[0]
            )
        passed += ok
        if not ok:
            print(f"FAIL: diagnostic case, {label}: got {reasons or 'clean'}", file=sys.stderr)
        else:
            print(f"PASS: diagnostic case, {label}")
    for label, text, want_clean in CASES:
        reasons = check_frontmatter(text)
        got_clean = not reasons
        ok = got_clean == want_clean
        passed += ok
        if not ok:
            print(f"FAIL: {label} (expected {'clean' if want_clean else 'caught'}, "
                  f"got {reasons or 'clean'})", file=sys.stderr)
        else:
            print(f"PASS: {label}")
    print(f"check-skill-frontmatter self-test: {passed}/{total} passed")
    sys.exit(0 if passed == total else 1)


def main():
    if "--self-test" in sys.argv:
        self_test()
    failures = []
    total = 0
    for _plugin_id, _slug, path in catalog_skills():
        total += 1
        rel = path.relative_to(ROOT)
        if not path.is_file():
            failures.append(f"{rel}: missing SKILL.md")
            continue
        for reason in check_frontmatter(path.read_text("utf-8")):
            failures.append(f"{rel}: {reason}")

    if failures:
        for f in failures:
            print(f"check-skill-frontmatter: {f}", file=sys.stderr)
        print(f"check-skill-frontmatter: {len(failures)} failure(s) across {total} skill(s)",
              file=sys.stderr)
        sys.exit(1)
    print(f"check-skill-frontmatter: {total} skill(s) ok")


if __name__ == "__main__":
    main()
