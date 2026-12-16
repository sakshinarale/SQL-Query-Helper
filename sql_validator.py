"""Safety check: only a single read-only SELECT query is allowed."""
import re

FORBIDDEN = (
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "grant", "revoke", "rename", "call", "load_file", "outfile",
    "dumpfile", "sleep", "benchmark", "lock",
)

# Strings, quoted names and comments, matched in one left-to-right pass
TOKENS = re.compile(
    r"""'(?:\\.|''|[^'\\])*'"""
    r'''|"(?:\\.|""|[^"\\])*"'''
    r"|`[^`]*`"
    r"|/\*.*?\*/"
    r"|--(?=\s|$)[^\n]*"
    r"|#[^\n]*",
    re.DOTALL,
)


def _blank(match):
    text = match.group(0)
    if text.startswith(("/*!", "/*+")):
        # MySQL can execute these comments, so keep them and reject later
        return text
    if text[0] in "'\"`":
        return " x "
    return " "


def validate_sql(sql):
    """Return (True, "") if safe, otherwise (False, reason)."""
    if not sql or not sql.strip():
        return False, "Query is empty."

    code = TOKENS.sub(_blank, sql).strip().rstrip(";").strip().lower()

    if "/*" in code:
        return False, "Special comments are not allowed."
    if any(quote in code for quote in "'\"`"):
        return False, "Query has an unclosed quote."
    if ";" in code:
        return False, "Only one query is allowed at a time."
    if not re.match(r"^\(*\s*(select|with)\b", code):
        return False, "Only SELECT queries are allowed."

    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", code):
            return False, f"'{word.upper()}' is not allowed."
    if re.search(r"\binto\b", code):
        return False, "'INTO' is not allowed."
    return True, ""


ROUTINE = re.compile(
    r"\bcreate\s+(?:or\s+replace\s+)?(?:definer\s*=\s*\S+\s+)?(procedure|function|trigger|event)\b",
    re.IGNORECASE,
)


def _mask(sql):
    """Same length as sql, with strings and comments hidden."""
    return TOKENS.sub(lambda m: "_" * len(m.group(0)), sql)


def _has_code(text):
    return bool(TOKENS.sub(lambda m: " " if m.group(0)[0] in "-#/" else "x", text).strip())


def split_statements(sql):
    """Split a script into statements.

    A procedure, function, trigger or event contains its own semicolons, so
    everything from its CREATE to the end is kept as one statement.
    """
    sql = re.sub(r"(?im)^\s*delimiter\b.*$", "", sql)
    sql = re.sub(r"(?m)(\$\$|//)\s*$", ";", sql)
    masked = _mask(sql)
    parts, start = [], 0
    ends = [i for i, char in enumerate(masked) if char == ";"] + [len(sql)]
    for end in ends:
        if end < start:
            continue
        if ROUTINE.search(masked[start:end]):
            parts.append(sql[start:].strip().rstrip("; \n\t"))
            break
        parts.append(sql[start:end].strip())
        start = end + 1
    return [part for part in parts if _has_code(part)]


def is_read_only(sql):
    """True if every statement only reads data, so no confirmation is needed."""
    statements = split_statements(sql)
    if not statements:
        return False
    for statement in statements:
        if validate_sql(statement)[0]:
            continue
        code = TOKENS.sub(_blank, statement).strip().lower()
        if "/*" in code or not re.match(r"^(show|describe|desc)\b|^explain\s+select\b", code):
            return False
    return True
