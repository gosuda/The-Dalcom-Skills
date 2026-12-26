from pathlib import Path
from typing import Any


def _scalar(raw):
    value = raw.strip()
    if value.startswith("'"):
        result = []
        i = 1
        while i < len(value):
            ch = value[i]
            if ch == "'":
                if i + 1 < len(value) and value[i + 1] == "'":
                    result.append("'")
                    i += 2
                    continue
                if i != len(value) - 1:
                    raise ValueError("trailing content after single-quoted scalar")
                return "".join(result)
            result.append(ch)
            i += 1
        raise ValueError("unterminated single-quoted scalar")
    if value.startswith('"'):
        result = []
        i = 1
        escapes = {
            '"': '"',
            "\\": "\\",
            "/": "/",
            "b": "\b",
            "f": "\f",
            "n": "\n",
            "r": "\r",
            "t": "\t",
        }
        while i < len(value):
            ch = value[i]
            if ch == '"':
                if i != len(value) - 1:
                    raise ValueError("trailing content after double-quoted scalar")
                return "".join(result)
            if ch == "\\":
                if i + 1 >= len(value):
                    raise ValueError("unterminated double-quoted scalar")
                esc = value[i + 1]
                if esc == "u":
                    hex_digits = value[i + 2 : i + 6]
                    if len(hex_digits) != 4 or any(
                        c not in "0123456789abcdefABCDEF" for c in hex_digits
                    ):
                        raise ValueError(
                            "invalid unicode escape in double-quoted scalar"
                        )
                    code = int(hex_digits, 16)
                    if 0xD800 <= code <= 0xDFFF:
                        raise ValueError(
                            "surrogate unicode escape in double-quoted scalar"
                        )
                    result.append(chr(code))
                    i += 6
                    continue
                if esc not in escapes:
                    raise ValueError("invalid escape in double-quoted scalar")
                result.append(escapes[esc])
                i += 2
                continue
            if ord(ch) < 0x20:
                raise ValueError(
                    "unescaped control character in double-quoted scalar"
                )
            result.append(ch)
            i += 1
        raise ValueError("unterminated double-quoted scalar")
    return value


def _description(skill_md):
    text = skill_md.read_text(encoding="utf-8")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    if not lines or lines[0] != "---":
        return ""
    for line in lines[1:]:
        if line.rstrip(" \t") == "---":
            break
        key, separator, raw = line.partition(":")
        if separator and key == "description":
            return _scalar(raw)
    return ""


def register(ctx: Any) -> None:
    skills = Path(__file__).parent / "skills"
    for child in sorted(skills.iterdir()):
        skill_md = child / "SKILL.md"
        if child.is_dir() and skill_md.is_file():
            try:
                description = _description(skill_md)
            except Exception:
                continue
            ctx.register_skill(child.name, skill_md, description)
